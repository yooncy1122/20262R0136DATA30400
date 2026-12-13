"""P-R: 리뷰별 CE score의 aggregation 비교.

Development만 평가하며 기존 PA의 K와 가중치를 고정한다.
GPU 및 Audit 평가 없이 실행한다.
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.combine_ce import combine
from scripts.evaluate_validation import load_protocol
from src.config import EXP_DIR
from src.data import load_all
from src.evaluate import load_run
from src.rerank_utils import zscore_rows
from src.stats import paired_bootstrap


METHODS = [
    "max",
    "top2",
    "top3",
    "median",
    "trimmed",
    "lse1",
    "meanmax25",
]


def aggregate(scores, method):
    """(n, K, 5) -> (n, K) 리뷰 점수 결합."""

    mean = scores.mean(axis=2)

    if method == "mean":
        return mean

    if method == "max":
        return scores.max(axis=2)

    if method == "top2":
        return np.sort(scores, axis=2)[:, :, -2:].mean(axis=2)

    if method == "top3":
        return np.sort(scores, axis=2)[:, :, -3:].mean(axis=2)

    if method == "median":
        return np.median(scores, axis=2)

    if method == "trimmed":
        return np.sort(scores, axis=2)[:, :, 1:-1].mean(axis=2)

    if method == "lse1":
        # Temperature=1, overflow 방지를 위한 안정적인 계산
        m = scores.max(axis=2, keepdims=True)
        return m.squeeze(2) + np.log(
            np.exp(scores - m).mean(axis=2)
        )

    if method == "meanmax25":
        return 0.75 * mean + 0.25 * scores.max(axis=2)

    raise ValueError(method)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    output = Path(args.output).resolve()

    if output.exists():
        raise FileExistsError(output)

    # 1. 기존 PA 설정 로드
    cfg = json.loads(
        (ROOT / "configs/final_pa.json").read_text()
    )

    K = cfg["rerank_k"]

    assert K == 50

    names = [r["exp_id"] for r in cfg["rerankers"]]
    weights = [r["weight"] for r in cfg["rerankers"]]
    lam = cfg["fusion_weight"]

    assert names == [
        "R1_ft_minilm",
        "PA_electra_fields",
    ]
    assert weights == [0.25, 1.0]
    assert lam == 0.5

    # 2. 동결된 Development split 확인
    protocol, meta = load_protocol()

    dev_ids = set(
        protocol.loc[
            protocol["subset"] == "development",
            "query_id"
        ]
    )

    holdout_ids = set(
        protocol.loc[
            protocol["subset"] != "train",
            "query_id"
        ]
    )

    full = load_run(cfg["candidate_exp"], "holdout")
    all_qids = [str(q) for q in full["qids"]]

    assert len(set(all_qids)) == len(all_qids)
    assert set(all_qids) == holdout_ids

    # Development 행만 선택
    idx = np.array([
        i for i, q in enumerate(all_qids)
        if q in dev_ids
    ])

    qids = [all_qids[i] for i in idx]
    n = len(qids)

    assert n == 1197

    F = {
        "qids": full["qids"][idx],
        "top_idx": full["top_idx"][idx],
        "top_scores": full["top_scores"][idx],
    }

    # 3. Development 정답 상품 index
    catalog, train, _, _ = load_all()

    id2row = {
        c["item_id"]: i for i, c in enumerate(catalog)
    }

    by_qid = {
        str(t["query_id"]): t["item_id"]
        for t in train
    }

    gold = np.array([
        id2row[by_qid[q]]
        for q in qids
    ])

    # 4. 기존 평균 score와 리뷰별 score
    original = {}
    reviews = {}

    for name in names:
        folder = EXP_DIR / name

        mean = np.load(
            folder / "ce_holdout.npy",
            allow_pickle=False,
        )

        per = np.load(
            folder / "ce_holdout_reviews.npy",
            allow_pickle=False,
        )

        assert mean.shape == (len(all_qids), K)
        assert per.shape == (len(all_qids), K, 5)

        original[name] = mean[idx].astype(np.float64)
        reviews[name] = per[idx].astype(np.float64)

        assert np.isfinite(original[name]).all()
        assert np.isfinite(reviews[name]).all()

    M, E = names

    # 5. 기존 float32 Mean baseline 재현
    def run_with(m, e):
        return combine(
            F,
            [zscore_rows(m), zscore_rows(e)],
            weights,
            lam,
            K,
            gold,
        )

    base = run_with(original[M], original[E])

    saved = load_run(
        "PA_electra_fields_combo3",
        "holdout"
    )

    saved_ids = [str(q) for q in saved["qids"]]

    assert saved_ids == all_qids

    assert np.array_equal(
        base["top_idx"],
        saved["top_idx"][idx],
    )

    assert np.array_equal(
        base["gold_rank"],
        saved["gold_rank"][idx],
    )

    base_ranks = base["gold_rank"]
    base_r10 = float((base_ranks <= 10).mean())

    assert int((base_ranks <= 10).sum()) == 940

    print("===== P-R BASELINE =====")
    print("Subset: development")
    print("Queries:", n)
    print("K:", K)
    print("Baseline R@10:", base_r10)
    print("Baseline ranking reproduced: True")

    results = []

    # 6. 후보별 paired 평가
    def evaluate(tag, m_method, e_method, m, e):
        run = run_with(m, e)
        ranks = run["gold_rank"]

        pb = paired_bootstrap(
            ranks,
            base_ranks,
            k=10,
            n_boot=2000,
            seed=42,
        )

        result = {
            "experiment": tag,
            "minilm_aggregation": m_method,
            "electra_aggregation": e_method,
            "R@10": float((ranks <= 10).mean()),
            "R@1": float((ranks <= 1).mean()),
            "MRR": float((1.0 / ranks).mean()),
            "hits_at_10": int((ranks <= 10).sum()),
            "different_ranking_rows": int(
                np.any(
                    run["top_idx"] != base["top_idx"],
                    axis=1,
                ).sum()
            ),
            **pb,
        }

        results.append(result)

    # 7. Mean Control: float16 리뷰별 점수로 Mean 복원
    evaluate(
        "PR_MEAN_CONTROL",
        "mean",
        "mean",
        aggregate(reviews[M], "mean"),
        aggregate(reviews[E], "mean"),
    )

    # 8. Aggregation만 변경한 실험
    for method in METHODS:

        m_agg = aggregate(reviews[M], method)
        e_agg = aggregate(reviews[E], method)

        evaluate(
            f"PR_E_{method}",
            "original_mean",
            method,
            original[M],
            e_agg,
        )

        evaluate(
            f"PR_M_{method}",
            method,
            "original_mean",
            m_agg,
            original[E],
        )

        evaluate(
            f"PR_EM_{method}",
            method,
            method,
            m_agg,
            e_agg,
        )

    # 9. Development 성능순 출력
    results.sort(
        key=lambda r: r["R@10"],
        reverse=True,
    )

    print("\n===== P-R DEVELOPMENT RESULTS =====")
    print(
        f"{'Experiment':24s} "
        f"{'R@10':>8s} "
        f"{'Delta':>9s} "
        f"{'95% CI':>22s} "
        f"{'Win/Loss':>10s}"
    )

    for r in results:
        ci = f"[{r['ci_lo']:+.4f}, {r['ci_hi']:+.4f}]"
        wl = f"{r['win']}/{r['loss']}"

        print(
            f"{r['experiment']:24s} "
            f"{r['R@10']:8.6f} "
            f"{r['diff']:+9.6f} "
            f"{ci:>22s} "
            f"{wl:>10s}"
        )

    # 10. 결과 저장 (기존 파일 수정 없음)
    report = {
        "protocol": meta["protocol"],
        "split_sha256": meta["split_sha256"],
        "subset": "development",
        "n": n,
        "baseline_R@10": base_r10,
        "K": K,
        "models": names,
        "weights": weights,
        "fusion_weight": lam,
        "results": results,
        "selection": "exploratory development comparison",
    }

    output.parent.mkdir(parents=True, exist_ok=True)

    with output.open("x") as f:
        json.dump(report, f, indent=2)

    print("\n===== EXPERIMENT FINISHED =====")
    print("Experiments:", len(results))
    print("Audit evaluated: False")
    print("Test evaluated: False")
    print("GPU used: False")


if __name__ == "__main__":
    main()
