"""E15 2단계: 새 1단계 후보(E15_fusion) 상위 K개를 E31 reranker로 다시 정렬.

후보가 E14와 대부분 겹치므로, 이미 E31로 점수 낸 (query, 상품)은 ce_{split}.npy에서 재사용하고
새로 들어온 후보만 E31로 채점한다 (리뷰 5개 각각 채점 후 평균, E31과 동일).
  holdout: python scripts/e15_rerank.py --split holdout  -> 섞는 비율 lam을 2-fold로 고르고 E31과 비교
  test   : python scripts/e15_rerank.py --split test     -> holdout에서 고른 lam으로 제출 파일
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
from transformers import AutoTokenizer

from src.config import EXP_DIR, set_seed
from src.crossencoder import CrossEncoder, field_doc_texts, make_ce, tokenize_pairs
from src.data import load_all
from src.dense import doc_texts, norm_space
from src.evaluate import load_run, recall_table, save_run
from src.rerank_utils import cv_lambda, rerank_run
from src.review_query import merge_ce
from src.stats import paired_bootstrap
from src.submission import submission_path, validate_submission, write_submission



def args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", choices=["holdout", "test"], required=True)
    ap.add_argument("--cand", default="E15_fusion")
    ap.add_argument("--reuse", default="E14_fusion:E31_ce_review",
                    help="이미 채점한 점수 출처 '후보 실험:점수 폴더' 목록 (쉼표 구분). 점수 폴더의 ce_{split}.npy는 그 후보 상위 K개 순서")
    ap.add_argument("--rr", default="E31_ce_review", help="reranker 체크포인트와 설정")
    ap.add_argument("--exp", default="E15_rerank", help="저장할 실험 이름 (E16: E16_rerank)")
    ap.add_argument("--base", default="", help="holdout 비교 대상 (기본: --rr). E16: E15_rerank")
    ap.add_argument("--bs", type=int, default=128)
    ap.add_argument("--ckpt_dir", default=os.environ.get("CKPT_DIR", "checkpoints"))
    return ap.parse_args()


@torch.no_grad()
def score_pairs(model, tok, triples, max_len, d_words, bs, device, amp, log_every=500):
    """triples: [(리뷰 텍스트, 상품 텍스트)] -> 점수 배열."""
    model.eval()
    out = np.zeros(len(triples), dtype=np.float32)
    t0 = time.time()
    for s in range(0, len(triples), bs):
        chunk = triples[s:s + bs]
        enc = tokenize_pairs(tok, [c[0] for c in chunk], [c[1] for c in chunk], max_len, d_words, device)
        with torch.autocast(device_type="cuda", dtype=amp, enabled=amp is not None and device == "cuda"):
            out[s:s + len(chunk)] = model(**enc).float().cpu().numpy()
        if log_every and (s // bs + 1) % log_every == 0:
            done = s + len(chunk)
            print(f"    scored {done:,}/{len(triples):,} pairs ({time.time() - t0:.0f}s, "
                  f"eta {(time.time() - t0) / done * (len(triples) - done):.0f}s)", flush=True)
    return out


def main():
    a = args()
    set_seed()   # 명세서의 seed 고정 (random, numpy, torch)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    amp = torch.bfloat16 if device == "cuda" and torch.cuda.is_bf16_supported() else None
    catalog, train, test, _ = load_all()
    cat_ids = [c["item_id"] for c in catalog]
    id2row = {c: i for i, c in enumerate(cat_ids)}
    D = doc_texts(catalog)
    EXP, base = a.exp, a.base or a.rr
    out = EXP_DIR / EXP
    out.mkdir(parents=True, exist_ok=True)
    cfg = json.load(open(EXP_DIR / a.rr / "history.json"))["config"]
    K = cfg["K"]

    Fn = load_run(a.cand, a.split)
    qids = [str(q) for q in Fn["qids"]]
    by = {t["query_id"]: t for t in (train if a.split == "holdout" else test)}
    insts = [by[q] for q in qids]
    ce = np.full((len(qids), K), np.nan, dtype=np.float32)
    for src in a.reuse.split(","):
        cand_exp, ce_dir = src.split(":")
        Fo = load_run(cand_exp, a.split)
        assert (Fo["qids"] == Fn["qids"]).all(), cand_exp
        ce_old = np.load(EXP_DIR / ce_dir / f"ce_{a.split}.npy").astype(np.float32)
        assert ce_old.shape == (len(qids), K), (ce_dir, ce_old.shape)
        c, _ = merge_ce(Fo["top_idx"][:, :K], ce_old, Fn["top_idx"][:, :K])
        fill = np.isnan(ce) & np.isfinite(c)
        ce[fill] = c[fill]
    missing = [tuple(x) for x in np.argwhere(np.isnan(ce)).tolist()]
    print(f"{a.split}: 새 후보 상위 {K}개 중 E31 점수 재사용 {np.isfinite(ce).mean():.1%}, "
          f"새로 채점 {len(missing):,}칸 (x 리뷰 5 = {len(missing) * 5:,}쌍)", flush=True)

    if missing:
        tok = AutoTokenizer.from_pretrained(cfg["model"])
        if cfg.get("doc_mode", "words") == "fields":
            D = field_doc_texts(catalog, tok, tuple(int(x) for x in cfg["field_budgets"].split(",")))
        model = make_ce(cfg.get("arch", "clshead"), cfg["model"]).to(device)
        model.load_state_dict(torch.load(Path(a.ckpt_dir) / a.rr / "best.pt", map_location=device))
        revs = [[norm_space(r["text"]) for r in t["reviews"]] for t in insts]
        R = len(revs[0])
        triples = [(revs[i][r], D[Fn["top_idx"][i, j]]) for i, j in missing for r in range(R)]
        t0 = time.time()
        sc = score_pairs(model, tok, triples, cfg["max_len"], cfg["d_words"], a.bs, device, amp).reshape(-1, R)
        print(f"채점 완료 ({time.time() - t0:.0f}s)", flush=True)
        for (i, j), v in zip(missing, sc.mean(axis=1)):
            ce[i, j] = v
    assert np.isfinite(ce).all()
    np.save(out / f"ce_{a.split}.npy", ce)

    if a.split == "holdout":
        g = np.array([id2row[t["item_id"]] for t in insts])
        res = cv_lambda(Fn["top_idx"], Fn["top_scores"], ce, g)
        run = rerank_run(Fn["top_idx"], Fn["top_scores"], ce, res["lam"], g)
        e31 = load_run(base, "holdout")
        assert [str(q) for q in e31["qids"]] == qids
        pb = paired_bootstrap(run["gold_rank"], e31["gold_rank"])
        final = {"lam": res["lam"], "cv_R@10": round(res["cv_R@10"], 4), "picks": res["picks"],
                 "table": res["table"], **recall_table(run["gold_rank"]), "base": base, "vs_" + base: pb}
        save_run(EXP, "holdout", qids, run, extra={"lam": res["lam"], "cv_R@10": final["cv_R@10"]})
        json.dump(final, open(out / "final.json", "w"), ensure_ascii=False, indent=2)
        print(f"lam={res['lam']} | R@10 {final['R@10']:.4f} (cv {final['cv_R@10']:.4f}) | {base} {float((e31['gold_rank'] <= 10).mean()):.4f}")
        print(f"  vs {base}: diff {pb['diff']*100:+.2f}%p, 95% CI [{pb['ci_lo']*100:+.2f}, {pb['ci_hi']*100:+.2f}], "
              f"win {pb['win']} / loss {pb['loss']}")
    else:
        lam = json.load(open(out / "final.json"))["lam"]
        run = rerank_run(Fn["top_idx"], Fn["top_scores"], ce, lam)
        save_run(EXP, "test", qids, run)
        sub = submission_path(EXP)
        write_submission(sub, qids, run["top_idx"], cat_ids)
        print(f"submission OK (lam={lam}): {validate_submission(sub, qids, set(cat_ids)):,} rows -> {sub}")


if __name__ == "__main__":
    main()
