"""E11: contrastive fine-tuning (InfoNCE + in-batch negatives) of a bi-encoder.

학습: holdout을 뺀 train 쌍 (리뷰 5개 concat ↔ 정답 상품 메타데이터)
검증: epoch마다 holdout으로 catalog 50,000개 전체 검색 → R@10이 가장 좋은 epoch 저장
사용법:
  python scripts/e11_finetune.py --exp_id E11a_ft_contriever                 # 학습 + holdout 평가
  python scripts/e11_finetune.py --exp_id E11a_ft_contriever --submit_only   # 저장된 best로 test 제출 파일
  python scripts/e11_finetune.py --exp_id E12a_hn_bm25 --hard_neg bm25_e06 --grad_ckpt   # E12: hard negative 추가
  --submit_only는 experiments/<exp_id>/history.json의 model/q_len/d_len을 자동으로 따른다.
"""
import argparse
import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import torch
from transformers import AutoTokenizer, get_linear_schedule_with_warmup

from src.analyze import analyze
from src.biencoder import BiEncoder, encode, info_nce, pick_device
from src.config import DATA_ROOT, EXP_DIR, PROJECT_DIR, SEED, set_seed
from src.data import load_all, load_splits
from src.dense import doc_texts, norm_space, search
from src.evaluate import recall_table, save_run
from src.submission import submission_path, validate_submission, write_submission


def args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp_id", required=True)
    ap.add_argument("--model", default="facebook/contriever-msmarco")
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--batch_size", type=int, default=64)
    ap.add_argument("--lr", type=float, default=2e-5)
    ap.add_argument("--warmup", type=float, default=0.1)
    ap.add_argument("--tau", type=float, default=0.05)
    ap.add_argument("--symmetric", action="store_true", help="상품→리뷰 방향 loss도 더함")
    ap.add_argument("--seed", type=int, default=SEED, help="seed 앙상블(E13d)용. 기본 42")
    ap.add_argument("--copy_config_from", default="", help="이 실험의 학습 설정을 그대로 복사 (seed만 바꿀 때)")
    ap.add_argument("--q_len", type=int, default=256)
    ap.add_argument("--d_len", type=int, default=256)
    ap.add_argument("--no_shuffle_reviews", action="store_true")
    ap.add_argument("--review_drop", type=float, default=0.0,
                    help="E16: 학습 query마다 이 확률로 리뷰 5개 대신 무작위 1~4개만 사용")
    ap.add_argument("--grad_ckpt", action="store_true", help="큰 배치용 gradient checkpointing")
    ap.add_argument("--eval_bs", type=int, default=256)
    ap.add_argument("--ckpt_dir", default=os.environ.get("CKPT_DIR", str(PROJECT_DIR / "checkpoints")))
    ap.add_argument("--submit_only", action="store_true")
    # E12: hard negative (scripts/mine_hard_negatives.py로 만든 data/cache/hardneg/<이름>.npz)
    ap.add_argument("--hard_neg", default="", help="hard negative 파일 이름 (예: bm25_e06)")
    ap.add_argument("--n_hard", type=int, default=1, help="query마다 추가할 hard negative 수")
    ap.add_argument("--hn_lo", type=int, default=0, help="정답 제외 순위 window 시작 (0 = 1위 오답)")
    ap.add_argument("--hn_hi", type=int, default=30, help="window 끝 (이 안에서 무작위로 고름)")
    ap.add_argument("--init_ckpt", default="", help="이 checkpoint에서 이어서 학습 (기본: 원래 모델)")
    # 코드 점검용 (작은 데이터로 빠르게 끝까지 돌려보기)
    ap.add_argument("--debug_n_train", type=int, default=0)
    ap.add_argument("--debug_n_docs", type=int, default=0)
    a = ap.parse_args()
    if a.copy_config_from:
        cfg = json.load(open(EXP_DIR / a.copy_config_from / "history.json"))["config"]
        keep = {"exp_id", "seed", "copy_config_from", "ckpt_dir", "submit_only", "debug_n_train", "debug_n_docs", "eval_bs"}
        # 명령줄에 직접 적은 옵션은 복사한 값보다 우선한다 (예: --d_len 512, --hard_neg ...)
        keep |= {t[2:].split("=")[0].replace("-", "_") for t in sys.argv[1:] if t.startswith("--")}
        for key, val in cfg.items():
            if key not in keep and hasattr(a, key):
                setattr(a, key, val)
        print(f"config copied from {a.copy_config_from} (seed={a.seed})", flush=True)
    return a


def query_text(inst, rng=None, drop=0.0):
    """학습 때(rng 있음)는 리뷰 순서를 섞는다. drop > 0이면 그 확률로 리뷰 1~4개만 남긴다 (E16).

    E16 배경: E15에서 리뷰 1개짜리 입력을 학습한 적이 없는 모델에 리뷰를 하나씩 넣었더니
    리뷰별 점수가 약했다. 학습 때 리뷰 일부만 보여 주면 적은 리뷰로도 판단하는 법을 배운다.
    drop=0이면 rng 사용 순서가 이전과 같아 E13b 등 기존 실험이 그대로 재현된다.
    """
    revs = [norm_space(r["text"]) for r in inst["reviews"]]
    if rng is not None:
        revs = [revs[i] for i in rng.permutation(len(revs))]
        if drop > 0 and rng.random() < drop:
            revs = revs[:int(rng.integers(1, len(revs)))]
    return " ".join(revs)


def evaluate_holdout(model, tok, D_texts, hold, g_hold, a, device, amp):
    D = encode(model, tok, D_texts, a.d_len, a.eval_bs, device, amp)
    Q = encode(model, tok, [query_text(t) for t in hold], a.q_len, a.eval_bs, device, amp)
    run = search(Q, D, g_hold)
    return run, D


def main():
    a = args()
    if a.submit_only:   # 학습 때 설정(입력 길이, 모델)을 그대로 써서 예측한다
        hist = EXP_DIR / a.exp_id / "history.json"
        if hist.exists():
            cfg = json.load(open(hist))["config"]
            for key in ["model", "q_len", "d_len"]:
                setattr(a, key, cfg[key])
            print(f"submit_only: config from history.json -> model={a.model} q_len={a.q_len} d_len={a.d_len}", flush=True)
    set_seed(a.seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
    device = pick_device()
    amp = torch.bfloat16 if device == "cuda" and torch.cuda.is_bf16_supported() else None
    print(f"device={device} amp={amp}", flush=True)

    catalog, train, test, _ = load_all()
    cat_ids = [c["item_id"] for c in catalog]
    id2row = {c: i for i, c in enumerate(cat_ids)}
    D_texts = doc_texts(catalog)
    D_full = D_texts                      # hard negative 문서는 항상 전체 catalog 기준 row로 찾는다
    sp = load_splits().set_index("query_id")
    hold = [t for t in train if sp.at[t["query_id"], "holdout"]]
    tr = [t for t in train if not sp.at[t["query_id"], "holdout"]]
    if a.debug_n_docs:      # 점검용: 정답 상품이 포함되도록 catalog 일부만 사용
        keep = sorted({id2row[t["item_id"]] for t in tr[:a.debug_n_train or 64] + hold[:64]}
                      | set(range(a.debug_n_docs)))
        catalog = [catalog[i] for i in keep]; D_texts = [D_texts[i] for i in keep]
        cat_ids = [c["item_id"] for c in catalog]; id2row = {c: i for i, c in enumerate(cat_ids)}
        hold = hold[:64]
    if a.debug_n_train:
        tr = tr[:a.debug_n_train]
    g_hold = [id2row[t["item_id"]] for t in hold]
    neg_of = None
    if a.hard_neg:
        # 주의: npz는 z["키"]를 쓸 때마다 파일 전체를 다시 읽는다. 배열은 한 번만 꺼내고,
        # fancy indexing으로 복사본을 만든다 (행 view를 모으면 원본 배열이 행마다 메모리에 남음).
        z = np.load(DATA_ROOT / "cache" / "hardneg" / f"{a.hard_neg}.npz")
        qids_hn, neg_all = z["qids"], z["neg_rows"]
        row_of = {q: i for i, q in enumerate(qids_hn)}
        neg_of = neg_all[np.array([row_of[t["query_id"]] for t in tr])]
        del neg_all
        assert not set(t["query_id"] for t in hold) & set(row_of), "hard negative 파일에 holdout query가 있음"
        print(f"hard negatives: {a.hard_neg} | {a.n_hard}/query from ranks [{a.hn_lo}, {a.hn_hi})", flush=True)
    print(f"train pairs {len(tr):,} | holdout {len(hold):,} | catalog {len(catalog):,}", flush=True)

    ckpt = Path(a.ckpt_dir) / a.exp_id
    ckpt.mkdir(parents=True, exist_ok=True)
    tok = AutoTokenizer.from_pretrained(a.model)
    out_dir = EXP_DIR / a.exp_id
    out_dir.mkdir(parents=True, exist_ok=True)

    if not a.submit_only:
        model = BiEncoder(a.model, grad_ckpt=a.grad_ckpt).to(device)
        if a.init_ckpt:
            model.load_state_dict(torch.load(a.init_ckpt, map_location=device))
            print(f"init from {a.init_ckpt}", flush=True)
        opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=0.01)
        steps_per_epoch = len(tr) // a.batch_size           # 마지막 작은 배치는 버림 (negative 수 일정)
        total = steps_per_epoch * a.epochs
        sched = get_linear_schedule_with_warmup(opt, int(total * a.warmup), total)
        rng = np.random.default_rng(a.seed)
        doc_of = [D_texts[id2row[t["item_id"]]] for t in tr]
        history, best = [], {"R@10": -1}

        for ep in range(1, a.epochs + 1):
            model.train()
            perm = rng.permutation(len(tr))
            t0, losses = time.time(), []
            for s in range(steps_per_epoch):
                idx = perm[s * a.batch_size:(s + 1) * a.batch_size]
                qs = [query_text(tr[i], None if a.no_shuffle_reviews else rng, a.review_drop) for i in idx]
                ds = [doc_of[i] for i in idx]
                if neg_of is not None:   # 정답들 뒤에 hard negative를 붙인다 (모든 query에게 오답)
                    for i in idx:
                        ds += [D_full[r] for r in rng.choice(neg_of[i][a.hn_lo:a.hn_hi], a.n_hard, replace=False)]
                qt = tok(qs, max_length=a.q_len, truncation=True, padding=True, return_tensors="pt").to(device)
                dt = tok(ds, max_length=a.d_len, truncation=True, padding=True, return_tensors="pt").to(device)
                with torch.autocast(device_type="cuda", dtype=amp, enabled=amp is not None):
                    q = model(qt["input_ids"], qt["attention_mask"])
                    d = model(dt["input_ids"], dt["attention_mask"])
                    loss = info_nce(q, d, a.tau, a.symmetric)
                opt.zero_grad(set_to_none=True)
                loss.backward()
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                opt.step(); sched.step()
                losses.append(loss.item())
                if (s + 1) % 50 == 0 or s + 1 == steps_per_epoch:
                    print(f"  ep{ep} step {s + 1}/{steps_per_epoch} loss {np.mean(losses[-50:]):.4f} "
                          f"({time.time() - t0:.0f}s)", flush=True)
            run, _ = evaluate_holdout(model, tok, D_texts, hold, g_hold, a, device, amp)
            m = recall_table(run["gold_rank"])
            history.append({"epoch": ep, "train_loss": float(np.mean(losses)), **m,
                            "epoch_sec": round(time.time() - t0)})
            print(f"[ep{ep}] loss {np.mean(losses):.4f} | holdout R@10 {m['R@10']:.4f} "
                  f"R@200 {m['R@200']:.4f} ({time.time() - t0:.0f}s)", flush=True)
            torch.save(model.state_dict(), ckpt / "last.pt")
            if m["R@10"] > best["R@10"]:
                best = {"epoch": ep, **m}
                torch.save(model.state_dict(), ckpt / "best.pt")
                save_run(a.exp_id, "holdout", [t["query_id"] for t in hold], run,
                         extra={"best_epoch": ep, "config": vars(a)})
            with open(out_dir / "history.json", "w", encoding="utf-8") as f:
                json.dump({"config": vars(a), "history": history, "best": best}, f, ensure_ascii=False, indent=2)
        print("best:", best, flush=True)
        if not (a.debug_n_train or a.debug_n_docs):
            analyze(a.exp_id, base_id="E06_k1_b_ext", split="holdout")
        return

    # --submit_only: best checkpoint로 test 예측
    model = BiEncoder(a.model).to(device)
    model.load_state_dict(torch.load(ckpt / "best.pt", map_location=device))
    D = encode(model, tok, D_texts, a.d_len, a.eval_bs, device, amp)
    Qt = encode(model, tok, [query_text(t) for t in test], a.q_len, a.eval_bs, device, amp)
    run_t = search(Qt, D)
    save_run(a.exp_id, "test", [t["query_id"] for t in test], run_t)
    np.save(Path(a.ckpt_dir) / a.exp_id / "catalog_emb.npy", D.astype(np.float16))
    sub = submission_path(a.exp_id)
    write_submission(sub, [t["query_id"] for t in test], run_t["top_idx"], cat_ids)
    n = validate_submission(sub, [t["query_id"] for t in test], set(cat_ids))
    print(f"submission OK: {n:,} rows -> {sub}", flush=True)


if __name__ == "__main__":
    main()
