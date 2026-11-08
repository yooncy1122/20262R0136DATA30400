"""검색 실행, 정답 순위 계산, 지표, 실행 결과 저장/로드."""
import json
import time

import numpy as np

from .config import EXP_DIR, TOP_K_SAVE

KS = [1, 10, 50, 100, 200]


def topk_from_scores(scores: np.ndarray, k: int = TOP_K_SAVE):
    """점수 벡터에서 상위 k개 index와 점수 (동점은 index 순으로 고정)."""
    part = np.argpartition(-scores, k)[:k]
    order = np.lexsort((part, -scores[part]))
    top = part[order]
    return top, scores[top]


def gold_rank(scores: np.ndarray, gold_row: int) -> int:
    """정답보다 점수가 엄격히 큰 상품 수 + 1."""
    return int((scores > scores[gold_row]).sum()) + 1


def run_retrieval(score_fn, queries, gold_rows=None, k: int = TOP_K_SAVE, log_every: int = 2000):
    """queries: score_fn에 넘길 입력 리스트. score_fn(q) -> 길이 N 점수 벡터."""
    n = len(queries)
    top_idx = np.zeros((n, k), dtype=np.int32)
    top_sc = np.zeros((n, k), dtype=np.float32)
    ranks = np.zeros(n, dtype=np.int32) if gold_rows is not None else None
    t0 = time.time()
    for i, q in enumerate(queries):
        s = score_fn(q)
        top_idx[i], top_sc[i] = topk_from_scores(s, k)
        if gold_rows is not None:
            ranks[i] = gold_rank(s, gold_rows[i])
        if log_every and (i + 1) % log_every == 0:
            print(f"  {i + 1:,}/{n:,} queries ({time.time() - t0:.0f}s)", flush=True)
    return {"top_idx": top_idx, "top_scores": top_sc, "gold_rank": ranks}


def recall_table(ranks) -> dict:
    r = np.asarray(ranks)
    out = {f"R@{k}": round(float((r <= k).mean()), 4) for k in KS}
    out["MRR"] = round(float((1.0 / r).mean()), 4)
    out["rank_p50"] = float(np.quantile(r, 0.5))
    out["rank_p90"] = float(np.quantile(r, 0.9))
    out["n"] = int(len(r))
    return out


def save_run(exp_id: str, split: str, qids, run: dict, extra: dict = None):
    d = EXP_DIR / exp_id
    d.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(d / f"run_{split}.npz", qids=np.asarray(qids), top_idx=run["top_idx"],
                        top_scores=run["top_scores"],
                        gold_rank=run["gold_rank"] if run["gold_rank"] is not None else np.array([]))
    if run["gold_rank"] is not None:
        metrics = {"exp_id": exp_id, "split": split, **recall_table(run["gold_rank"]), **(extra or {})}
        with open(d / f"metrics_{split}.json", "w", encoding="utf-8") as f:
            json.dump(metrics, f, ensure_ascii=False, indent=2)
        return metrics
    return None


def load_run(exp_id: str, split: str) -> dict:
    z = np.load(EXP_DIR / exp_id / f"run_{split}.npz", allow_pickle=False)
    return {k: z[k] for k in z.files}
