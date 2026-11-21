"""실험 비교용 통계: 같은 query 집합에서 두 실험의 Recall@k 차이와 paired bootstrap 신뢰구간."""
import numpy as np


def paired_bootstrap(rank_new, rank_base, k: int = 10, n_boot: int = 2000, seed: int = 0):
    """rank_*: 같은 순서의 query별 정답 순위. 반환: 차이, 95% CI, win/loss 수."""
    a = (np.asarray(rank_new) <= k).astype(np.int8)
    b = (np.asarray(rank_base) <= k).astype(np.int8)
    d = a - b
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(d), size=(n_boot, len(d)))
    boots = d[idx].mean(axis=1)
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return {"diff": float(d.mean()), "ci_lo": float(lo), "ci_hi": float(hi),
            "win": int(((a == 1) & (b == 0)).sum()), "loss": int(((a == 0) & (b == 1)).sum())}


def is_better(rank_new, rank_base, k: int = 10) -> bool:
    """채택 기준: 차이의 95% 신뢰구간 하한이 0보다 크다."""
    return paired_bootstrap(rank_new, rank_base, k)["ci_lo"] > 0
