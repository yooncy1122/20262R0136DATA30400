"""고정된 최종 모델 설정과 cached score로 예측 결과를 재현한다."""

import argparse
import hashlib
import json
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.combine_ce import combine
from src.config import EXP_DIR
from src.data import load_all, load_splits
from src.evaluate import load_run
from src.rerank_utils import zscore_rows
from src.submission import validate_submission, write_submission


def sha256(path):
    """파일의 SHA-256을 계산한다."""
    h = hashlib.sha256()

    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024**2), b""):
            h.update(chunk)

    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--config", required=True)
    parser.add_argument(
        "--split",
        choices=["holdout", "test"],
        required=True,
    )
    parser.add_argument("--output", required=True)

    args = parser.parse_args()

    config = json.loads(Path(args.config).read_text())
    output = Path(args.output).resolve()

    # 기존 결과 덮어쓰기 방지
    if output.exists():
        raise FileExistsError(output)

    # CPU 점수 결합에 필요한 seed 고정
    random.seed(config["seed"])
    np.random.seed(config["seed"])

    catalog, train, test, _ = load_all()

    cat_ids = [c["item_id"] for c in catalog]
    id_to_row = {
        item_id: i for i, item_id in enumerate(cat_ids)
    }

    assert len(id_to_row) == len(cat_ids)

    # Retrieval 결과 로드
    fusion = load_run(
        config["candidate_exp"],
        args.split,
    )

    qids = [str(q) for q in fusion["qids"]]

    n = len(qids)
    k = config["rerank_k"]
    candidate_count = config["candidate_count"]

    assert len(set(qids)) == n
    assert 10 <= k <= candidate_count
    assert config["submit_k"] == 10

    # 후보 배열 무결성 검사
    assert fusion["top_idx"].shape == (
        n, candidate_count
    )
    assert fusion["top_scores"].shape == (
        n, candidate_count
    )

    candidates = fusion["top_idx"]

    assert np.issubdtype(
        candidates.dtype, np.integer
    )
    assert np.isfinite(fusion["top_scores"]).all()
    assert (candidates >= 0).all()
    assert (candidates < len(cat_ids)).all()

    sorted_candidates = np.sort(candidates, axis=1)
    assert (
        np.diff(sorted_candidates, axis=1) != 0
    ).all()

    # 고정된 reranker score 로드
    zs, weights = [], []

    for reranker in config["rerankers"]:
        weight = float(reranker["weight"])

        # 가중치가 0인 모델의 score는 로드하지 않는다.
        if weight == 0:
            continue

        path = (
            EXP_DIR / reranker["exp_id"]
            / f"ce_{args.split}.npy"
        )

        scores = np.load(
            path,
            allow_pickle=False
        ).astype(np.float64)

        assert scores.shape == (n, k), (
            path, scores.shape, (n, k)
        )
        assert np.isfinite(scores).all()

        zs.append(zscore_rows(scores))
        weights.append(weight)

        print("[LOADED]", reranker["exp_id"])

    assert zs

    gold = None

    if args.split == "holdout":
        split_df = load_splits()

        holdout_ids = set(
            split_df.loc[
                split_df["holdout"], "query_id"
            ].astype(str)
        )

        assert set(qids) == holdout_ids

        by_qid = {
            str(row["query_id"]): row for row in train
        }

        gold = np.array([
            id_to_row[by_qid[q]["item_id"]]
            for q in qids
        ])

    else:
        assert qids == [
            str(row["query_id"]) for row in test
        ]

    # 검증된 기존 combine 함수 재사용
    run = combine(
        fusion,
        zs,
        weights,
        config["fusion_weight"],
        k,
        gold,
    )

    output.mkdir(parents=True, exist_ok=False)

    print("Model:", config["model_id"])
    print("Queries:", n)
    print("Weights:", weights)
    print("Fusion weight:", config["fusion_weight"])
    print("Rerank K:", k)

    reference = config["reference_metrics"]

    if args.split == "holdout":
        recall = float(
            (run["gold_rank"] <= 10).mean()
        )

        assert n == reference["holdout_n"]

        expected = reference[
            "holdout_recall_at_10"
        ]

        result = {
            "model_id": config["model_id"],
            "n": n,
            "R@10": recall,
            "reference_R@10": expected,
            "matches_reference": recall == expected,
        }

        (output / "metrics.json").write_text(
            json.dumps(result, indent=2)
        )

        print("Holdout R@10:", recall)
        print("Matches reference:", recall == expected)

        assert recall == expected

    else:
        assert n == reference["test_n"]

        csv_path = output / "2023150427_final.csv"

        write_submission(
            csv_path,
            qids,
            run["top_idx"],
            cat_ids,
        )

        validate_submission(
            csv_path,
            [str(t["query_id"]) for t in test],
            set(cat_ids),
        )

        actual_hash = sha256(csv_path)
        expected_hash = reference["test_csv_sha256"]

        print("CSV SHA-256:", actual_hash)
        print("Matches reference:",
              actual_hash == expected_hash)

        assert actual_hash == expected_hash

    print("===== VERIFICATION PASSED =====")


if __name__ == "__main__":
    main()
