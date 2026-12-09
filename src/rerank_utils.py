"""Reranker(E30)용 numpy 유틸: 학습 오답 후보, 점수 섞기, 교차 평가. torch 없이 동작한다."""
import itertools

import numpy as np

from .config import DATA_ROOT, SEED

HN_DIR = DATA_ROOT / "cache" / "hardneg"


def load_neg_pool(names, qids, hn_hi=30):
    """여러 hard negative 파일(상위 hn_hi개)의 합집합을 query마다 만든다.

    E14 후보가 dense와 BM25를 합친 것이므로, 학습 오답도 두 출처에서 함께 뽑는다.
    """
    pools = None
    for name in names:
        z = np.load(HN_DIR / f"{name}.npz")
        qh, neg = z["qids"], z["neg_rows"]
        row = {q: i for i, q in enumerate(qh)}
        sel = neg[np.array([row[q] for q in qids])][:, :hn_hi]
        pools = [set(s) for s in sel] if pools is None else [p | set(s) for p, s in zip(pools, sel)]
    return [np.array(sorted(p), dtype=np.int64) for p in pools]


def load_n1(name, qids):
    """build_n1.py가 만든 오답 pool(data/cache/hardneg/<name>.npz)을 qids 순서로 읽는다. -1은 빈칸."""
    z = np.load(HN_DIR / f"{name}.npz")
    q = [str(x) for x in z["qids"]]
    row = {x: i for i, x in enumerate(q)}
    sel = np.array([row[x] for x in qids])
    return {k: z[k][sel] for k in ("ce_pool", "fus_pool", "other_pool")}


class N1Sampler:
    """query마다 오답 n개 = CE-hard a개 + fusion-hard b개 + 기타 c개 (중복 없이). 부족하면 남은 pool에서 채운다."""
    def __init__(self, pools, mix=(3, 3, 1)):
        self.p = pools
        self.mix = mix

    def __call__(self, i, rng):
        chosen = []
        srcs = [self.p["ce_pool"][i], self.p["fus_pool"][i], self.p["other_pool"][i]]
        for src, k in zip(srcs, self.mix):
            cand = [int(x) for x in src if x >= 0 and int(x) not in chosen]
            if cand and k:
                chosen += [int(x) for x in rng.choice(cand, min(k, len(cand)), replace=False)]
        need = sum(self.mix) - len(chosen)
        if need > 0:   # refill: 남은 모든 pool에서
            rest = [int(x) for src in srcs for x in src if x >= 0 and int(x) not in chosen]
            rest = list(dict.fromkeys(rest))
            assert len(rest) >= need, f"query {i}: 오답 pool 부족"
            chosen += [int(x) for x in rng.choice(rest, need, replace=False)]
        return np.array(chosen, dtype=np.int64)


def zscore_rows(x):
    x = np.asarray(x, dtype=np.float64)
    return (x - x.mean(1, keepdims=True)) / (x.std(1, keepdims=True) + 1e-9)


def rerank_run(cand_full, fusion_full, ce, lam, gold_rows=None):
    """상위 K개(ce.shape[1])를 ce + lam*fusion 점수로 다시 정렬하고, K위 밖은 원래(합치기) 순서를 유지한다.

    cand_full, fusion_full: (n, 200) 합치기 결과. ce: (n, K) reranker 점수.
    반환: evaluate.save_run과 같은 형식의 run (top_idx 200개, gold_rank).
    """
    n, K = ce.shape
    comb = zscore_rows(ce) + lam * zscore_rows(fusion_full[:, :K])
    order = np.argsort(-comb, axis=1, kind="stable")
    top_k = np.take_along_axis(cand_full[:, :K], order, axis=1)
    top_idx = np.concatenate([top_k, cand_full[:, K:]], axis=1).astype(np.int32)
    top_sc = np.concatenate([np.take_along_axis(comb, order, axis=1),
                             np.full((n, cand_full.shape[1] - K), -1e9)], axis=1).astype(np.float32)
    ranks = None
    if gold_rows is not None:
        ranks = np.full(n, 10**6, dtype=np.int32)
        for i, g in enumerate(gold_rows):
            hit = np.flatnonzero(top_idx[i] == g)
            if len(hit):
                ranks[i] = hit[0] + 1
    return {"top_idx": top_idx, "top_scores": top_sc, "gold_rank": ranks}


def holdout_halves(n):
    """E14와 같은 방식(같은 seed)으로 holdout을 반으로 나눈다."""
    perm = np.random.default_rng(SEED).permutation(n)
    return [np.sort(perm[: n // 2]), np.sort(perm[n // 2:])]


def cv_lambda(cand_full, fusion_full, ce, gold_rows, lams=(0, 0.1, 0.25, 0.5, 1.0, 2.0, 4.0)):
    """reranker 점수와 합치기 점수를 섞는 비율 lam을 holdout 2-fold 교차 평가로 고른다."""
    n = len(gold_rows)
    H = holdout_halves(n)
    table = []
    for lam in lams:
        r = rerank_run(cand_full, fusion_full, ce, lam, gold_rows)["gold_rank"]
        table.append({"lam": lam, "all": float((r <= 10).mean()),
                      "H1": float((r[H[0]] <= 10).mean()), "H2": float((r[H[1]] <= 10).mean())})
    p1 = max(table, key=lambda t: t["H1"]); p2 = max(table, key=lambda t: t["H2"])
    cv = (p1["H2"] * len(H[1]) + p2["H1"] * len(H[0])) / n
    final = max(table, key=lambda t: t["all"])
    return {"table": table, "cv_R@10": cv, "lam": final["lam"], "picks": [p1["lam"], p2["lam"]]}
