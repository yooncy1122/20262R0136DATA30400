"""N1 오답 pool (R1/R0-HARD 학습용): 최종 1단계 후보(E16_fusion)의 train query 상위 K개를 E31로 채점해 만든다.

query마다 세 pool을 저장하고, 학습 때 매 step 무작위로 섞어 뽑는다 (rerank_utils.N1Sampler, 기본 3/3/1).
  ce_pool    : E31 점수가 높은 오답 상위 --ce_pool개 (정답보다 높게 매긴 오답이 먼저 온다)
  fus_pool   : ce_pool과 겹치지 않는 1단계 순위 상위 오답 --fus_pool개
  other_pool : 1단계 상위 200 안의 나머지 오답 (최대 --other_max개)
가짜 오답 방지: 정답과 상품명(단어 집합) Jaccard >= --dup_jacc 인 후보는 pool에서 뺀다 (상품명만 비교, 리뷰 미사용).
주의: bi-encoder와 E31 모두 이 train query로 학습했으므로 train 후보는 실제 추론보다 쉽다 (통계에 기록).

  python scripts/build_n1.py --cand E16_fusion --rr E31_ce_review --name n1_e16_e31
  출력: data/cache/hardneg/<name>.npz, experiments/<name>/stats.json (집계만). 중간 결과는 data/cache/n1_parts/에 저장돼 이어서 실행된다.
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

from src.config import DATA_ROOT, EXP_DIR, set_seed
from src.crossencoder import make_ce, score_pairs
from src.data import load_all, load_splits
from src.dense import doc_texts, norm_space
from src.evaluate import load_run


def args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cand", default="E16_fusion")
    ap.add_argument("--rr", default="E31_ce_review")
    ap.add_argument("--name", default="n1_e16_e31")
    ap.add_argument("--K", type=int, default=50)
    ap.add_argument("--reviews", type=int, default=3, help="query마다 채점에 쓸 리뷰 수 (고정 seed로 선택)")
    ap.add_argument("--ce_pool", type=int, default=10)
    ap.add_argument("--fus_pool", type=int, default=10)
    ap.add_argument("--other_max", type=int, default=150)
    ap.add_argument("--dup_jacc", type=float, default=0.9)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--bs", type=int, default=256)
    ap.add_argument("--chunk", type=int, default=2000)
    ap.add_argument("--debug_n", type=int, default=0)
    ap.add_argument("--ckpt_dir", default=os.environ.get("CKPT_DIR", "checkpoints"))
    return ap.parse_args()


def jacc(a, b):
    return len(a & b) / max(1, len(a | b))


def main():
    a = args()
    set_seed()   # 명세서의 seed 고정 (random, numpy, torch)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    amp = torch.bfloat16 if device == "cuda" and torch.cuda.is_bf16_supported() else None
    catalog, train, _, _ = load_all()
    id2row = {c["item_id"]: i for i, c in enumerate(catalog)}
    D = doc_texts(catalog)
    title = [set(norm_space(c["title"]).split()) for c in catalog]
    sp = load_splits().set_index("query_id")
    F = load_run(a.cand, "train")
    qids = [str(q) for q in F["qids"]]
    assert not any(bool(sp.at[q, "holdout"]) for q in qids), "train 후보에 holdout query가 있음"
    if a.debug_n:
        qids = qids[: a.debug_n]
    by = {t["query_id"]: t for t in train}
    insts = [by[q] for q in qids]
    n, K = len(qids), a.K
    top = F["top_idx"][:n]
    gold = np.array([id2row[t["item_id"]] for t in insts])

    # 채점 대상: 상위 K개 + (없으면) 정답
    cand = np.full((n, K + 1), -1, dtype=np.int64)
    cand[:, :K] = top[:, :K]
    gin = (top[:, :K] == gold[:, None]).any(1)
    cand[~gin, K] = gold[~gin]
    rng = np.random.default_rng(a.seed)
    pick = [rng.choice(5, a.reviews, replace=False) for _ in range(n)]

    cfg = json.load(open(EXP_DIR / a.rr / "history.json"))["config"]
    parts = DATA_ROOT / "cache" / "n1_parts" / a.name
    parts.mkdir(parents=True, exist_ok=True)
    scores = np.full((n, K + 1), np.nan, dtype=np.float32)
    model = tok = None
    t0 = time.time()
    for c0 in range(0, n, a.chunk):
        f = parts / f"{c0:06d}_{min(n, c0 + a.chunk):06d}.npy"
        if f.exists():
            scores[c0:c0 + a.chunk] = np.load(f)
            print(f"  chunk {c0:,}: cached", flush=True)
            continue
        if model is None:
            tok = AutoTokenizer.from_pretrained(cfg["model"])
            model = make_ce(cfg.get("arch", "clshead"), cfg["model"]).to(device)
            model.load_state_dict(torch.load(Path(a.ckpt_dir) / a.rr / "best.pt", map_location=device))
        idx = [(i, j) for i in range(c0, min(n, c0 + a.chunk)) for j in range(K + 1) if cand[i, j] >= 0]
        pairs = [(norm_space(insts[i]["reviews"][r]["text"]), D[cand[i, j]]) for i, j in idx for r in pick[i]]
        sc = score_pairs(model, tok, pairs, cfg["max_len"], cfg["d_words"], a.bs, device, amp, log_every=2000)
        sc = sc.reshape(-1, a.reviews).mean(1)
        part = np.full((min(n, c0 + a.chunk) - c0, K + 1), np.nan, dtype=np.float32)
        for (i, j), v in zip(idx, sc):
            part[i - c0, j] = v
        np.save(f, part)
        scores[c0:c0 + a.chunk] = part
        print(f"  chunk {c0:,}-{min(n, c0 + a.chunk):,} done ({time.time() - t0:.0f}s total)", flush=True)

    # pool 만들기
    P = {"ce_pool": np.full((n, a.ce_pool), -1, np.int32), "fus_pool": np.full((n, a.fus_pool), -1, np.int32),
         "other_pool": np.full((n, a.other_max), -1, np.int32)}
    st = {"dup_removed": 0, "gold_rank_by_E31": [], "above_gold": []}
    for i in range(n):
        g = gold[i]
        valid = [(j, int(cand[i, j])) for j in range(K + 1) if cand[i, j] >= 0]
        gs = scores[i, [j for j, r in valid if r == g][0]]
        negs = [(j, r) for j, r in valid if r != g]
        keep = [(j, r) for j, r in negs if jacc(title[r], title[g]) < a.dup_jacc]
        st["dup_removed"] += len(negs) - len(keep)
        allsc = np.array([scores[i, j] for j, _ in negs])
        st["gold_rank_by_E31"].append(int((allsc > gs).sum()) + 1)
        by_ce = sorted(keep, key=lambda x: -scores[i, x[0]])
        ce_sel = [r for _, r in by_ce[: a.ce_pool]]
        st["above_gold"].append(int(sum(scores[i, j] > gs for j, _ in keep)))
        fus = [r for _, r in keep if r not in ce_sel][: a.fus_pool]       # keep은 1단계 순위 순서
        used = set(ce_sel) | set(fus) | {g}
        oth = [int(r) for r in F["top_idx"][i] if int(r) not in used and jacc(title[int(r)], title[g]) < a.dup_jacc][: a.other_max]
        P["ce_pool"][i, :len(ce_sel)] = ce_sel
        P["fus_pool"][i, :len(fus)] = fus
        P["other_pool"][i, :len(oth)] = oth
    out = DATA_ROOT / "cache" / "hardneg" / f"{a.name}.npz"
    out.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out, qids=np.array(qids), **P)
    gr = np.array(st["gold_rank_by_E31"])
    stats = {"cand": a.cand, "rr": a.rr, "n_queries": n, "K": K, "reviews_scored": a.reviews,
             "train_cand_R@10": float((F["gold_rank"][:n] <= 10).mean()), "train_cand_R@50": float(gin.mean()),
             "E31_gold_rank1_share": float((gr == 1).mean()), "E31_gold_in_top10_share": float((gr <= 10).mean()),
             "mean_negs_above_gold": float(np.mean(st["above_gold"])), "dup_removed_total": st["dup_removed"],
             "dup_removed_per_query": st["dup_removed"] / n,
             "pool_fill": {k: float((v >= 0).sum(1).mean()) for k, v in P.items()}, "sec": round(time.time() - t0)}
    (EXP_DIR / a.name).mkdir(parents=True, exist_ok=True)
    json.dump(stats, open(EXP_DIR / a.name / "stats.json", "w"), indent=2)
    print(json.dumps(stats, indent=1))


if __name__ == "__main__":
    main()
