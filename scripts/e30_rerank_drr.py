"""Development-only adaptation of e30_rerank.py."""

"""E30: cross-encoder reranker (강의 Search 3의 multi-stage pipeline 마지막 단계).

후보   : E14_fusion의 query별 상위 K개 (holdout/test)
학습   : holdout을 뺀 train query마다 [정답 1개 + 오답 n_neg개]를 한 묶음으로 list-wise softmax 손실
         (강의 Search 2의 list-wise learning). 오답은 dense(E13a)와 BM25가 헷갈린 상품의 합집합에서 고른다.
최종   : reranker 점수와 E14 합치기 점수를 섞는다 (비율 lam은 holdout 2-fold 교차 평가로 선택).

사용법
  python scripts/e30_rerank.py --exp_id E30a_ce_e13b --init_biencoder <ckpt>/E13b_hn_e13a/best.pt
  python scripts/e30_rerank.py --exp_id E30b_ce_bert --model bert-base-uncased
  python scripts/e30_rerank.py --exp_id E30a_ce_e13b --predict_test            # 저장된 best로 test 예측 + 제출 파일
  점검용: --debug_n_train 64 --debug_n_eval 32 --epochs 1

R1 (ranking CE, 12/7): --arch seqcls --model cross-encoder/ms-marco-MiniLM-L6-v2 --cand E16_fusion
  --epochs 0 이면 학습 없이 평가만 (R1-ZS). --neg_n1 <이름> 이면 build_n1.py의 CE-hard/fusion-hard/기타 pool에서 오답을 뽑는다.

E31 (리뷰별): --per_review. 리뷰 5개를 하나씩 [리뷰 + 상품]으로 점수 매겨 평균한다 (잘림 없음).
  학습 때는 리뷰 5개 중 --train_reviews개를 무작위로 골라 평균 (시간 절약 + 증강), 평가·예측은 5개 모두 사용.
  --init_crossencoder <ckpt>/E30a_ce_e13b/best.pt 로 E30a에서 이어서 학습할 수 있다 (E30c도 같은 방식).
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import torch
from transformers import AutoTokenizer, get_linear_schedule_with_warmup

from scripts.evaluate_validation import load_protocol
from src.config import EXP_DIR, PROJECT_DIR, SEED, set_seed
from src.crossencoder import CrossEncoder, field_doc_texts, make_ce, pick_amp, score_candidates, score_candidates_per_review, tokenize_pairs
from src.data import load_all, load_splits
from src.dense import doc_texts, norm_space
from src.evaluate import load_run, recall_table, save_run
from src.rerank_utils import N1Sampler, cv_lambda, load_n1, load_neg_pool, rerank_run
from src.stats import paired_bootstrap
from src.drr_loss import drr_loss
import hashlib
from src.submission import submission_path, validate_submission, write_submission



def args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp_id", required=True)
    ap.add_argument("--revision", required=True)
    ap.add_argument("--model", default="facebook/contriever-msmarco", help="인코더 구조/토크나이저")
    ap.add_argument("--init_biencoder", default="", help="이 bi-encoder checkpoint의 인코더 가중치로 시작")
    ap.add_argument("--init_crossencoder", default="", help="이 cross-encoder checkpoint(E30a 등) 전체에서 이어서 학습")
    ap.add_argument("--arch", default="clshead", choices=["clshead", "seqcls"],
                    help="clshead: AutoModel + 새 head (E30/E31) | seqcls: ranking CE의 학습된 head 유지 (R1)")
    ap.add_argument("--cand", default="E14_fusion", help="holdout/test 후보 run (R1: E16_fusion)")
    ap.add_argument("--neg_n1", default="", help="build_n1.py 오답 pool 이름. 주면 --neg_files 대신 사용")
    ap.add_argument("--n1_mix", default="3,3,1", help="N1 오답 구성: CE-hard,fusion-hard,기타")
    ap.add_argument("--doc_mode", default="words", choices=["words", "fields"],
                    help="words: 상품 앞 d_words단어 (E30/E31/R1) | fields: 필드별 토큰 예산 (P-A0/P-A)")
    ap.add_argument("--field_budgets", default="48,12,160,96", help="fields 모드의 title,store,features,description 토큰 예산")
    ap.add_argument("--amp", default="auto", choices=["auto", "bf16", "fp16", "fp32"], help="auto: bf16 가능하면 bf16, 아니면 fp16 (Kaggle T4)")
    ap.add_argument("--per_review", action="store_true", help="E31: 리뷰별로 점수를 매겨 평균")
    ap.add_argument("--train_reviews", type=int, default=3, help="per_review 학습 때 query마다 쓰는 리뷰 수")
    ap.add_argument("--neg_files", default="dense_E13a_qlen512,bm25_e06")
    ap.add_argument("--hn_hi", type=int, default=30)
    ap.add_argument("--n_neg", type=int, default=7, help="query마다 오답 수 (묶음 크기 = 1 + n_neg)")
    ap.add_argument("--q_per_step", type=int, default=8, help="한 step에 들어가는 query 수")
    ap.add_argument("--epochs", type=int, default=2)
    ap.add_argument("--lr", type=float, default=2e-5)
    ap.add_argument("--warmup", type=float, default=0.1)
    ap.add_argument("--max_len", type=int, default=0, help="0이면 기본값: 묶음 512, 리뷰별 320")
    ap.add_argument("--d_words", type=int, default=120, help="상품 설명 앞 몇 단어를 쓸지")
    ap.add_argument("--K", type=int, default=50, help="다시 정렬할 후보 수")
    ap.add_argument("--eval_bs", type=int, default=128)
    ap.add_argument("--no_grad_ckpt", action="store_true")
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--ckpt_dir", default=os.environ.get("CKPT_DIR", str(PROJECT_DIR / "checkpoints")))
    ap.add_argument("--predict_test", action="store_true")
    ap.add_argument("--debug_n_train", type=int, default=0)
    ap.add_argument("--debug_n_eval", type=int, default=0)
    ap.add_argument(
        "--drr_mode",
        choices=["control", "uniform", "information"],
        required=True,
    )
    ap.add_argument("--drr_alpha", type=float, default=0.5)
    ap.add_argument("--drr_rho", type=float, default=0.5)
    ap.add_argument("--drr_tau", type=float, default=0.1)
    ap.add_argument(
        "--supervision_cache",
        default="data/cache/supervision/drr_v1.npz",
    )
    a = ap.parse_args()
    if a.predict_test:   # 학습 때 설정을 그대로 사용
        cfg = json.load(open(EXP_DIR / a.exp_id / "history.json"))["config"]
        dflt = {"per_review": False, "arch": "clshead", "cand": "E14_fusion", "doc_mode": "words", "field_budgets": "48,12,160,96"}
        for k in ["model", "max_len", "d_words", "K", "per_review", "arch", "cand", "doc_mode", "field_budgets"]:
            setattr(a, k, cfg.get(k, dflt.get(k, getattr(a, k))))
    if not a.max_len:
        a.max_len = 320 if a.per_review else 512
    return a


def review_list(inst):
    return [norm_space(r["text"]) for r in inst["reviews"]]


def query_text(inst, rng=None):
    revs = [norm_space(r["text"]) for r in inst["reviews"]]
    if rng is not None:
        revs = [revs[i] for i in rng.permutation(len(revs))]
    return " ".join(revs)


def main():
    a = args()

    assert a.seed == 42
    assert a.exp_id.startswith(("DRR_", "DEVDEBUG_"))
    assert not a.predict_test, "Use a separate frozen inference script"

    # 검증되지 않은 기존 PA 모델의 재사용 방지
    allowed_models = {
        "cross-encoder/ms-marco-MiniLM-L6-v2",
        "google/electra-base-discriminator",
        "google-bert/bert-base-uncased",
    }

    assert a.model in allowed_models

    assert a.model == "cross-encoder/ms-marco-MiniLM-L6-v2"
    assert a.revision == "233902d25c440f23af6f7d6e94d2946bac0bee0a"
    assert a.arch == "seqcls"
    assert a.doc_mode == "words"
    assert a.max_len == 320
    assert a.d_words == 120
    assert a.per_review
    assert a.train_reviews == 3
    assert a.neg_n1 == "n1_e16_e31"
    assert a.n1_mix == "3,3,1"
    assert a.cand == "E16_fusion"
    assert a.n_neg == 7
    assert a.q_per_step == 8
    assert a.K == 50
    assert a.amp == "fp16"
    assert a.epochs > 0
    assert a.drr_alpha >= 0
    assert 0 <= a.drr_rho <= 1
    assert a.drr_tau > 0
    assert not a.init_biencoder
    assert not a.init_crossencoder

    # 기존 실험 결과 덮어쓰기 방지
    assert not (EXP_DIR / a.exp_id).exists()
    assert not (Path(a.ckpt_dir) / a.exp_id).exists()

    assert a.debug_n_train >= 0
    assert a.debug_n_eval >= 0
    assert a.epochs >= 0
    assert a.q_per_step > 0

    set_seed(a.seed)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    amp = pick_amp(a.amp, device)
    print(f"device={device} amp={amp}", flush=True)

    catalog, train, test, _ = load_all()
    cat_ids = [c["item_id"] for c in catalog]
    id2row = {c: i for i, c in enumerate(cat_ids)}
    from huggingface_hub import snapshot_download

    model_path = snapshot_download(
        repo_id=a.model,
        revision=a.revision,
        allow_patterns=[
            "*.json", "*.txt", "*.model",
            "model.safetensors", "pytorch_model.bin",
        ],
    )

    assert Path(model_path).name == a.revision

    print("Model revision:", a.revision, flush=True)

    tok = AutoTokenizer.from_pretrained(model_path)
    if a.doc_mode == "fields":
        D = field_doc_texts(catalog, tok, tuple(int(x) for x in a.field_budgets.split(",")))
        a.d_words = 0   # 이미 필드별로 잘랐으므로 단어 컷 없음
        print(f"doc_mode=fields budgets {a.field_budgets} | 빈 상품 문서 {sum(1 for d in D if not d)}", flush=True)
    else:
        D = doc_texts(catalog)
    ckpt = Path(a.ckpt_dir) / a.exp_id
    ckpt.mkdir(parents=True, exist_ok=True)
    out = EXP_DIR / a.exp_id
    out.mkdir(parents=True, exist_ok=True)

    sp = load_splits().set_index("query_id")
    by = {t["query_id"]: t for t in train}
    F = load_run(a.cand, "holdout")

    protocol, meta = load_protocol()

    a.validation_protocol = meta["protocol"]
    a.validation_split_sha256 = meta["split_sha256"]
    a.validation_subset = "development"

    dev_ids = set(
        protocol.loc[
            protocol["subset"] == "development",
            "query_id"
        ]
    )

    original_ids = set(
        protocol.loc[
            protocol["subset"] != "train",
            "query_id"
        ]
    )

    all_qids = [str(q) for q in F["qids"]]

    assert len(all_qids) == len(set(all_qids))
    assert set(all_qids) == original_ids

    sel = np.array([
        i for i, q in enumerate(all_qids)
        if q in dev_ids
    ])

    assert len(sel) == 1197

    F = {
        k: v[sel].copy()
        for k, v in F.items()
        if v.ndim > 0 and len(v) == len(all_qids)
    }

    assert set(map(str, F["qids"])) == dev_ids

    hold = [by[str(q)] for q in F["qids"]]
    g_hold = np.array([id2row[t["item_id"]] for t in hold])
    if a.debug_n_eval:
        F = {k: (v[: a.debug_n_eval] if len(v) == len(hold) else v) for k, v in F.items()}
        hold, g_hold = hold[: a.debug_n_eval], g_hold[: a.debug_n_eval]
    np.savez_compressed(
        out / "development_alignment.npz",
        qids=F["qids"],
        candidates=F["top_idx"][:, :a.K],
    )

    print("Validation subset: development", flush=True)
    print(f"Evaluation queries: {len(hold)}", flush=True)
    print("Audit evaluated: False", flush=True)

    q_hold = [query_text(t) for t in hold]
    r_hold = [review_list(t) for t in hold]
    print(f"candidates: {a.cand} top-{a.K} | ceiling R@{a.K} {float((F['gold_rank'] <= a.K).mean()):.4f}", flush=True)

    def eval_development(model):
        if a.per_review:
            per = score_candidates_per_review(model, tok, r_hold, F["top_idx"], D, a.K, a.max_len, a.d_words,
                                              a.eval_bs, device, amp)
            np.save(out / "ce_development_reviews_last.npy", per.astype(np.float32))
            ce = per.mean(axis=2)
        else:
            ce = score_candidates(model, tok, q_hold, F["top_idx"], D, a.K, a.max_len, a.d_words, a.eval_bs, device, amp)
        assert np.isfinite(ce).all()

        pure = rerank_run(F["top_idx"], F["top_scores"], ce, 0.0, g_hold)
        return ce, recall_table(pure["gold_rank"])

    # ---------- 학습 ----------
    tr = [t for t in train if not sp.at[t["query_id"], "holdout"]]

    train_ids = set(
        protocol.loc[
            protocol["subset"] == "train",
            "query_id"
        ]
    )

    assert len(tr) == 18005
    assert set(str(t["query_id"]) for t in tr) == train_ids
    assert train_ids.isdisjoint(dev_ids)
    if a.debug_n_train:
        tr = tr[: a.debug_n_train]
    gold_tr = [id2row[t["item_id"]] for t in tr]

    supervision_path = Path(a.supervision_cache)

    expected_hash = (
        "df5b12b8924fddac0281ddd3ba214b670"
        "ea2b54fdaf84379ee174ba7193d72ba"
    )

    actual_hash = hashlib.sha256(
        supervision_path.read_bytes()
    ).hexdigest()

    assert actual_hash == expected_hash

    with np.load(
        supervision_path,
        allow_pickle=False,
    ) as z:

        sup_ids = z["qids"].astype(str)
        all_margins = z["lexical_margin"].copy()

    assert len(sup_ids) == len(set(sup_ids)) == 18005
    assert set(sup_ids) == train_ids
    assert all_margins.shape == (18005, 5)
    assert np.isfinite(all_margins).all()

    sup_index = {
        q: i for i, q in enumerate(sup_ids)
    }

    train_margins = all_margins[
        np.array([
            sup_index[str(t["query_id"])]
            for t in tr
        ])
    ]

    assert train_margins.shape == (len(tr), 5)

    a.supervision_sha256 = actual_hash

    print("DRR mode:", a.drr_mode, flush=True)
    print("DRR supervision alignment: VERIFIED", flush=True)
    if a.neg_n1:      # R1: build_n1.py가 만든 CE-hard / fusion-hard / 기타 pool에서 매 step 새로 뽑는다
        mix = tuple(int(x) for x in a.n1_mix.split(","))
        assert sum(mix) == a.n_neg, "n1_mix 합 = n_neg"
        sampler = N1Sampler(load_n1(a.neg_n1, [t["query_id"] for t in tr]), mix)
        draw = lambda i, rng: sampler(i, rng)
        src = f"N1 {a.neg_n1} (mix {a.n1_mix})"
    else:             # E30/E31: dense+BM25 상위 hn_hi 합집합에서 무작위
        pool = load_neg_pool(a.neg_files.split(","), [t["query_id"] for t in tr], a.hn_hi)
        draw = lambda i, rng: rng.choice(pool[i], a.n_neg, replace=False)
        src = f"{a.neg_files} (top-{a.hn_hi})"
    print(f"train queries {len(tr):,} | negatives from {src} | group 1+{a.n_neg}", flush=True)

    model = make_ce(a.arch, model_path, a.init_biencoder, grad_ckpt=not a.no_grad_ckpt).to(device)
    if a.init_crossencoder:
        model.load_state_dict(torch.load(a.init_crossencoder, map_location=device))
        print(f"init from cross-encoder {a.init_crossencoder}", flush=True)
    R_TR = a.train_reviews if a.per_review else 1
    print(f"input: {'리뷰별 (학습 ' + str(R_TR) + '개, 평가 5개 평균)' if a.per_review else '리뷰 5개 묶음'} | max_len {a.max_len}", flush=True)
    opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=0.01)
    steps = len(tr) // a.q_per_step
    sched = get_linear_schedule_with_warmup(opt, int(steps * a.epochs * a.warmup), steps * a.epochs)
    rng = np.random.default_rng(a.seed)
    scaler = torch.cuda.amp.GradScaler(enabled=(amp == torch.float16))
    G = 1 + a.n_neg
    history, best = [], {"R@10": -1}
    if a.epochs == 0:   # R1-ZS: 학습 없이 지금 가중치 그대로 평가 (미리 학습된 ranking CE 진단용)
        t0 = time.time()
        ce, m = eval_development(model)
        history, best = [{"epoch": 0, **m, "epoch_sec": round(time.time() - t0)}], {"epoch": 0, **m}
        torch.save(model.state_dict(), ckpt / "best.pt")
        np.save(out / "ce_development.npy", ce)
        if a.per_review:
            os.replace(out / "ce_development_reviews_last.npy", out / "ce_development_reviews.npy")
        print(f"[zero-shot] development R@10 (reranker만) {m['R@10']:.4f} ({time.time() - t0:.0f}s)", flush=True)
        with open(out / "history.json", "w", encoding="utf-8") as f:
            json.dump({"config": vars(a), "history": history, "best": best}, f, ensure_ascii=False, indent=2)
    for ep in range(1, a.epochs + 1):
        model.train()
        perm = rng.permutation(len(tr))
        t0, losses = time.time(), []
        query_losses = []
        review_losses = []
        effective_reviews = []
        skipped_steps = 0
        torch.cuda.reset_peak_memory_stats()
        for s in range(steps):
            idx = perm[s * a.q_per_step:(s + 1) * a.q_per_step]
            qs, ds = [], []
            selected_margins = []
            for i in idx:
                negs = draw(i, rng)
                assert gold_tr[i] not in set(negs.tolist())
                if a.per_review:          # 리뷰 R_TR개를 골라 후보마다 [리뷰 + 상품] R_TR쌍
                    revs = review_list(tr[i])
                    chosen_idx = rng.choice(
                        len(revs), R_TR, replace=False
                    )

                    chosen = [
                        revs[k] for k in chosen_idx
                    ]

                    selected_margins.append(
                        train_margins[i, chosen_idx]
                    )
                else:
                    chosen = [query_text(tr[i], rng)]
                for r in [gold_tr[i], *negs]:     # 묶음의 0번이 정답
                    for q in chosen:
                        qs.append(q); ds.append(D[r])
            enc = tokenize_pairs(tok, qs, ds, a.max_len, a.d_words, device)
            with torch.autocast(device_type="cuda", dtype=amp, enabled=amp is not None):
                logits = model(**enc).view(
                    len(idx), G, R_TR
                )

            margin_tensor = torch.as_tensor(
                np.stack(selected_margins),
                dtype=torch.float32,
                device=device,
            )

            loss, drr_stats = drr_loss(
                logits,
                margins=margin_tensor,
                mode=a.drr_mode,
                alpha=a.drr_alpha,
                rho=a.drr_rho,
                tau=a.drr_tau,
            )

            query_losses.append(
                drr_stats["query_loss"].item()
            )

            review_losses.append(
                drr_stats["review_loss"].item()
            )

            if "effective_reviews" in drr_stats:
                effective_reviews.append(
                    drr_stats["effective_reviews"].item()
                )
            if not torch.isfinite(loss).item():
                raise FloatingPointError("Non-finite training loss")

            opt.zero_grad(set_to_none=True)
            scaler.scale(loss).backward()          # fp16(Kaggle T4)일 때만 실제로 스케일링, bf16/fp32는 그대로
            scaler.unscale_(opt)
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            old_scale = scaler.get_scale()

            scaler.step(opt)
            scaler.update()

            if scaler.get_scale() >= old_scale:
                sched.step()
            else:
                skipped_steps += 1
            losses.append(loss.item())
            if (s + 1) % 100 == 0 or s + 1 == steps:
                print(f"  ep{ep} step {s + 1}/{steps} loss {np.mean(losses[-100:]):.4f} ({time.time() - t0:.0f}s)", flush=True)
        torch.cuda.synchronize()
        train_sec = time.time() - t0

        print(f"Train seconds: {train_sec:.2f}", flush=True)
        print(f"Optimizer steps: {steps - skipped_steps}/{steps}", flush=True)
        print(f"Skipped optimizer steps: {skipped_steps}", flush=True)
        print(
            f"Peak train memory GiB: "
            f"{torch.cuda.max_memory_allocated() / 1024**3:.3f}",
            flush=True,
        )

        eval_start = time.time()
        ce, m = eval_development(model)

        print(
            f"Evaluation seconds: {time.time() - eval_start:.2f}",
            flush=True,
        )

        history.append({
            "epoch": ep,
            "train_loss": float(np.mean(losses)),
            "query_loss": float(np.mean(query_losses)),
            "review_loss": float(np.mean(review_losses)),
            "effective_reviews": (
                float(np.mean(effective_reviews))
                if effective_reviews else None
            ),
            "optimizer_steps": steps - skipped_steps,
            "skipped_steps": skipped_steps,
            "train_sec": train_sec,
            **m,
            "epoch_sec": round(time.time() - t0),
        })

        print(
            "Mean query loss:",
            float(np.mean(query_losses)),
            flush=True,
        )

        print(
            "Mean review loss:",
            float(np.mean(review_losses)),
            flush=True,
        )

        if effective_reviews:
            print(
                "Effective train reviews:",
                float(np.mean(effective_reviews)),
                flush=True,
            )
        print(f"[ep{ep}] loss {np.mean(losses):.4f} | development R@10 (reranker만) {m['R@10']:.4f} ({time.time() - t0:.0f}s)", flush=True)
        torch.save(model.state_dict(), ckpt / "last.pt")
        if m["R@10"] > best["R@10"]:
            best = {"epoch": ep, **m}
            torch.save(model.state_dict(), ckpt / "best.pt")
            np.save(out / "ce_development.npy", ce)
            if a.per_review:
                os.replace(out / "ce_development_reviews_last.npy", out / "ce_development_reviews.npy")
        with open(out / "history.json", "w", encoding="utf-8") as f:
            json.dump({"config": vars(a), "history": history, "best": best}, f, ensure_ascii=False, indent=2)

    # ---------- 합치기 점수와 섞는 비율 (holdout 2-fold) ----------
    ce = np.load(out / "ce_development.npy")
    res = cv_lambda(F["top_idx"], F["top_scores"], ce, g_hold)
    run = rerank_run(F["top_idx"], F["top_scores"], ce, res["lam"], g_hold)
    final = {"lam": res["lam"], "cv_R@10": round(res["cv_R@10"], 4), "picks": res["picks"], "table": res["table"],
             **recall_table(run["gold_rank"])}
    if not a.debug_n_eval:
        final["vs_" + a.cand] = paired_bootstrap(run["gold_rank"], F["gold_rank"])
        save_run(a.exp_id, "development", F["qids"], run, extra={"lam": res["lam"], "cv_R@10": final["cv_R@10"]})
    with open(out / "history.json", "w", encoding="utf-8") as f:
        json.dump({"config": vars(a), "history": history, "best": best, "final": final}, f, ensure_ascii=False, indent=2)
    print(f"best epoch {best['epoch']} | reranker만 R@10 {best['R@10']:.4f} | 섞기 lam={res['lam']} "
          f"R@10 {final['R@10']:.4f} (cv {final['cv_R@10']:.4f})", flush=True)
    if "vs_" + a.cand in final:
        pb = final["vs_" + a.cand]
        print(f"  vs {a.cand}: diff {pb['diff']*100:+.2f}%p, 95% CI [{pb['ci_lo']*100:+.2f}, {pb['ci_hi']*100:+.2f}]")


if __name__ == "__main__":
    main()
