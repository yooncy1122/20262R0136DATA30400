"""여러 검색 결과(run)의 상위 200개를 query마다 합쳐 새 순위를 만든다 (E14).

방법
  zscore : 모델마다 query별 상위 200개 점수를 표준화(z-score)한 뒤 가중합.
           그 모델의 후보에 없는 상품은 그 모델의 200위 점수(가장 낮은 z)로 채운다.
  rrf    : 가중 Reciprocal Rank Fusion, sum_m w_m / (60 + rank_m)
"""
import numpy as np

from .evaluate import load_run, topk_from_scores


def load_runs(exp_ids, split):
    runs = [load_run(e, split) for e in exp_ids]
    q0 = runs[0]["qids"]
    for e, r in zip(exp_ids, runs):
        assert (r["qids"] == q0).all(), f"{e}: query 순서가 다름"
    return runs


def fuse(runs, weights, method="zscore", k_out=200, rrf_k=60, gold_rows=None):
    n = len(runs[0]["qids"])
    top_idx = np.zeros((n, k_out), dtype=np.int32)
    top_sc = np.zeros((n, k_out), dtype=np.float32)
    ranks = np.zeros(n, dtype=np.int32) if gold_rows is not None else None
    active = [(r, w) for r, w in zip(runs, weights) if w > 0]
    for i in range(n):
        cand = np.unique(np.concatenate([r["top_idx"][i] for r, _ in active]))
        total = np.zeros(len(cand), dtype=np.float64)
        for r, w in active:
            ids, sc = r["top_idx"][i], r["top_scores"][i].astype(np.float64)
            pos = np.searchsorted(cand, ids)
            if method == "zscore":
                z = (sc - sc.mean()) / (sc.std() + 1e-9)
                col = np.full(len(cand), z.min())
                col[pos] = z
            else:
                col = np.zeros(len(cand))
                col[pos] = 1.0 / (rrf_k + np.arange(1, len(ids) + 1))
            total += w * col
        kk = min(k_out, len(cand))
        sel, scs = topk_from_scores(total, kk) if len(cand) > kk else (np.argsort(-total, kind="stable"), None)
        sel = sel[:kk]
        top_idx[i, :kk] = cand[sel]
        top_sc[i, :kk] = total[sel]
        if gold_rows is not None:
            g = gold_rows[i]
            j = np.searchsorted(cand, g)
            if j < len(cand) and cand[j] == g:
                ranks[i] = int((total > total[j]).sum()) + 1
            else:
                ranks[i] = 10**6          # 어느 모델의 상위 200개에도 없음
    return {"top_idx": top_idx, "top_scores": top_sc, "gold_rank": ranks}
