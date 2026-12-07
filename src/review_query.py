"""E15: bi-encoder 1단계에서 리뷰를 '이어 붙이지 않고 하나씩' 벡터로 만드는 실험용 numpy 유틸.

배경: 리뷰 5개를 이어 붙이면 q_len(512 토큰)을 넘는 긴 리뷰 묶음(holdout의 약 35%)은 뒤쪽 리뷰가 잘린다.
E31(reranker)에서 리뷰별로 읽어 이 문제를 풀었고, 같은 아이디어를 1단계 bi-encoder에 적용한다.

변형 (Qc: 이어 붙인 리뷰 벡터, Qr: 리뷰별 벡터 (n, 5, H), D: 상품 벡터)
  concat : Qc . d                         (기존 방식)
  mean   : 리뷰별 코사인의 평균 = mean(Qr) . d   (선형이라 벡터 평균 1번으로 계산)
  max    : 리뷰별 코사인 중 최댓값 (가장 잘 맞는 리뷰 하나)
  mixA   : Qc . d + A * mean(Qr) . d      (두 방식 섞기)
학습은 하지 않는다. 기존 E13b/E13d 체크포인트를 그대로 쓴다.
"""
import numpy as np

from .dense import search
from .fusion import fuse
from .rerank_utils import holdout_halves

VARIANTS = ["concat", "mean", "max", "mix0.5", "mix1", "mix2", "mix4"]


def variant_query(Qc, Qr, v):
    Qm = Qr.mean(axis=1)
    if v == "concat":
        return Qc
    if v == "mean":
        return Qm
    if v.startswith("mix"):
        return Qc + float(v[3:]) * Qm
    raise ValueError(v)


def search_max(Qr, D, gold_rows=None, k=200, chunk=128):
    """query마다 리뷰 R개 중 가장 높은 코사인을 그 상품의 점수로 쓴다."""
    n, R, H = Qr.shape
    top_idx = np.zeros((n, k), dtype=np.int32)
    top_sc = np.zeros((n, k), dtype=np.float32)
    ranks = np.zeros(n, dtype=np.int32) if gold_rows is not None else None
    for s in range(0, n, chunk):
        q = Qr[s:s + chunk]
        S = (q.reshape(-1, H) @ D.T).reshape(len(q), R, -1).max(axis=1)
        part = np.argpartition(-S, k, axis=1)[:, :k]
        psc = np.take_along_axis(S, part, axis=1)
        order = np.lexsort((part, -psc), axis=1)
        top_idx[s:s + chunk] = np.take_along_axis(part, order, axis=1)
        top_sc[s:s + chunk] = np.take_along_axis(psc, order, axis=1)
        if gold_rows is not None:
            g = np.asarray(gold_rows[s:s + chunk])
            gs = S[np.arange(len(g)), g][:, None]
            ranks[s:s + chunk] = (S > gs).sum(axis=1) + 1
    return {"top_idx": top_idx, "top_scores": top_sc, "gold_rank": ranks}


def run_variant(Qc, Qr, D, v, gold_rows=None):
    if v == "max":
        return search_max(Qr, D, gold_rows)
    return search(variant_query(Qc, Qr, v).astype(np.float32), D, gold_rows)


def r10(ranks):
    return float((np.asarray(ranks) <= 10).mean())


def select_variant(runs_by_variant, extra_runs, gold_rows):
    """변형마다 [bi-encoder 3개 + BM25]를 E14와 같은 방식(z-score, 가중치 1)으로 합쳐 비교한다.

    runs_by_variant: {variant: [run, run, run]} (bi-encoder별 run)
    extra_runs: [BM25 run]
    고르는 기준은 합친 결과의 holdout R@10이고, 고르는 과정의 낙관 편향을 보려고 2-fold 교차 평가 값도 낸다.
    """
    n = len(gold_rows)
    H = holdout_halves(n)
    table, fused = [], {}
    for v, runs in runs_by_variant.items():
        allr = list(runs) + list(extra_runs)
        f = fuse(allr, [1.0] * len(allr), method="zscore", gold_rows=gold_rows)
        fused[v] = f
        g = f["gold_rank"]
        table.append({"variant": v, "all": r10(g), "H1": r10(g[H[0]]), "H2": r10(g[H[1]]),
                      "R@50": float((g <= 50).mean()),
                      "single_R@10": [round(r10(r["gold_rank"]), 4) for r in runs]})
    p1 = max(table, key=lambda t: t["H1"]); p2 = max(table, key=lambda t: t["H2"])
    cv = (p1["H2"] * len(H[1]) + p2["H1"] * len(H[0])) / n
    best = max(table, key=lambda t: t["all"])
    return {"table": table, "best": best["variant"], "cv_R@10": cv,
            "picks": [p1["variant"], p2["variant"]]}, fused


def merge_ce(old_cand, old_ce, new_cand):
    """새 후보(new_cand, (n, K))에 대해 이미 E31로 점수 낸 (query, 상품)은 재사용하고, 없는 칸만 돌려준다.

    반환: ce (n, K, 없는 칸은 nan), missing [(i, j), ...]
    """
    n, K = new_cand.shape
    ce = np.full((n, K), np.nan, dtype=np.float32)
    missing = []
    for i in range(n):
        m = dict(zip(old_cand[i].tolist(), old_ce[i].tolist()))
        for j, r in enumerate(new_cand[i].tolist()):
            if r in m:
                ce[i, j] = m[r]
            else:
                missing.append((i, j))
    return ce, missing
