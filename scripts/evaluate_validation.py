"""동결된 Validation Protocol을 이용한 신규 모델 평가."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.evaluate import load_run
from src.stats import paired_bootstrap


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_protocol():
    """원본 및 신규 split의 무결성을 검증한다."""

    config = json.loads(
        (ROOT / "configs/validation_protocol_v1.json")
        .read_text()
    )

    source = ROOT / config["source"]
    split = ROOT / config["split_file"]

    assert sha256(source) == config["source_sha256"]
    assert sha256(split) == config["split_sha256"]

    df = pd.read_csv(split, dtype={"query_id": str})

    assert df["query_id"].is_unique
    assert df["subset"].value_counts().to_dict() == config["counts"]

    return df, config


def aligned_ranks(run, qids, expected_ids):
    """Query ID를 기준으로 두 실험의 정답 순위를 정렬한다."""

    run_ids = [str(q) for q in run["qids"]]
    ranks = np.asarray(run["gold_rank"])

    assert len(run_ids) == len(ranks)
    assert len(set(run_ids)) == len(run_ids)
    assert set(run_ids) == expected_ids
    assert np.isfinite(ranks).all()
    assert (ranks >= 1).all()
    assert (ranks == np.floor(ranks)).all()

    index = {
        qid: i for i, qid in enumerate(run_ids)
    }

    return ranks[
        np.array([index[q] for q in qids])
    ]


def metrics(ranks):
    """평가 subset의 주요 성능 지표를 계산한다."""

    result = {
        f"R@{k}": float((ranks <= k).mean())
        for k in [1, 10, 50, 100, 200]
    }

    result["MRR"] = float((1.0 / ranks).mean())
    result["hits_at_10"] = int((ranks <= 10).sum())
    result["n"] = len(ranks)

    return result


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--exp", required=True)

    parser.add_argument(
        "--base",
        default="PA_electra_fields_combo3",
    )

    parser.add_argument(
        "--subset",
        choices=["development", "audit"],
        default="development",
    )

    parser.add_argument(
        "--allow_audit",
        action="store_true",
    )

    parser.add_argument("--output", required=True)

    args = parser.parse_args()

    # Audit 결과의 일상적인 조회를 방지한다.
    if args.subset == "audit" and not args.allow_audit:
        parser.error(
            "Audit evaluation requires --allow_audit."
        )

    output = Path(args.output).resolve()

    if output.exists():
        raise FileExistsError(output)

    protocol, config = load_protocol()

    expected_ids = set(
        protocol.loc[
            protocol["subset"] != "train",
            "query_id"
        ]
    )

    qids = sorted(
        protocol.loc[
            protocol["subset"] == args.subset,
            "query_id"
        ].tolist()
    )

    assert len(qids) == config["counts"][args.subset]

    new_run = load_run(args.exp, "holdout")
    base_run = load_run(args.base, "holdout")

    new_ranks = aligned_ranks(
        new_run, qids, expected_ids
    )

    base_ranks = aligned_ranks(
        base_run, qids, expected_ids
    )

    new_metrics = metrics(new_ranks)
    base_metrics = metrics(base_ranks)

    # 동일 Query의 성공 여부 차이를 bootstrap한다.
    comparison = paired_bootstrap(
        new_ranks,
        base_ranks,
        k=10,
        n_boot=2000,
        seed=42,
    )

    result = {
        "protocol": config["protocol"],
        "split_sha256": config["split_sha256"],
        "subset": args.subset,
        "experiment": args.exp,
        "baseline": args.base,
        "candidate_metrics": new_metrics,
        "baseline_metrics": base_metrics,
        "paired_bootstrap": comparison,
        "net_improvement": (
            comparison["win"] - comparison["loss"]
        ),
    }

    output.parent.mkdir(parents=True, exist_ok=True)

    with output.open("x") as f:
        json.dump(result, f, indent=2)

    print("===== VALIDATION EVALUATION =====")
    print("Protocol:", config["protocol"])
    print("Subset:", args.subset)
    print("Queries:", len(qids))
    print("Experiment:", args.exp)
    print("Baseline:", args.base)

    print("\n===== METRICS =====")

    for k in ["R@1", "R@10", "R@50", "R@100", "R@200", "MRR"]:
        print(
            f"{k}: "
            f"{base_metrics[k]:.6f} -> "
            f"{new_metrics[k]:.6f}"
        )

    print("\n===== PAIRED COMPARISON =====")
    print(f"Delta R@10: {comparison['diff']:+.6f}")

    print(
        "95% CI: "
        f"[{comparison['ci_lo']:+.6f}, "
        f"{comparison['ci_hi']:+.6f}]"
    )

    print("Win:", comparison["win"])
    print("Loss:", comparison["loss"])
    print("Net improvement:", result["net_improvement"])

    print("\n===== EVALUATION PASSED =====")


if __name__ == "__main__":
    main()
