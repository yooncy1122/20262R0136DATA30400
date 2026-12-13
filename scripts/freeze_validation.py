"""기존 Train/Holdout은 유지하고 향후 검증용 split을 동결한다."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

SOURCE = ROOT / "data/splits/train_splits.csv"
OUTPUT = ROOT / "data/splits/validation_protocol_v1.csv"
MANIFEST = ROOT / "configs/validation_protocol_v1.json"

SEED = 42
N_TRAIN = 18005
N_HOLDOUT = 1995
N_DEV = 1197
N_AUDIT = 798


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    # 기존 분할의 실수로 인한 덮어쓰기 방지
    if OUTPUT.exists() or MANIFEST.exists():
        raise FileExistsError("Validation protocol already exists.")

    source_hash = sha256(SOURCE)

    df = pd.read_csv(
        SOURCE,
        dtype={
            "query_id": str,
            "item_id": str,
            "category_path": str,
        },
    )

    assert len(df) == 20000
    assert df["query_id"].is_unique
    assert df["item_id"].is_unique
    assert df["category_path"].notna().all()
    assert df["holdout"].isin([True, False]).all()

    train = df.loc[~df["holdout"]].copy()
    hold = df.loc[df["holdout"]].copy()

    assert len(train) == N_TRAIN
    assert len(hold) == N_HOLDOUT

    rng = np.random.default_rng(SEED)

    # 카테고리별 Holdout 표본 수
    counts = (
        hold.groupby("category_path")
        .size()
        .sort_index()
    )

    # Audit에 카테고리별로 40%씩 비례 배분
    ideal = counts * N_AUDIT / N_HOLDOUT
    allocation = np.floor(ideal).astype(int)

    # Largest Remainder Method:
    # 반올림 오차를 조정해 정확히 798개를 확보한다.
    remainder = N_AUDIT - int(allocation.sum())

    priority = pd.DataFrame({
        "fraction": ideal - allocation,
        "tie_break": rng.random(len(counts)),
    }).sort_values(
        ["fraction", "tie_break"],
        ascending=[False, True],
    )

    for category in priority.index[:remainder]:
        allocation.loc[category] += 1

    assert int(allocation.sum()) == N_AUDIT

    audit_ids = set()

    # 카테고리별 무작위 표본 선택
    for category, group in hold.groupby(
        "category_path",
        sort=True,
    ):
        ids = sorted(group["query_id"].tolist())
        shuffled = rng.permutation(ids)

        n = int(allocation.loc[category])
        audit_ids.update(shuffled[:n].tolist())

    result = df[["query_id"]].copy()
    result["subset"] = "train"

    result.loc[
        df["holdout"], "subset"
    ] = "development"

    result.loc[
        result["query_id"].isin(audit_ids),
        "subset"
    ] = "audit"

    dev_ids = set(
        result.loc[
            result["subset"] == "development",
            "query_id"
        ]
    )

    train_ids = set(train["query_id"])
    hold_ids = set(hold["query_id"])

    # 분할 무결성 검사
    assert len(dev_ids) == N_DEV
    assert len(audit_ids) == N_AUDIT

    assert not dev_ids & audit_ids
    assert not train_ids & audit_ids
    assert not train_ids & dev_ids

    assert dev_ids | audit_ids == hold_ids

    assert (
        train_ids | dev_ids | audit_ids
        == set(df["query_id"])
    )

    # 새로운 split 저장
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(OUTPUT, index=False, mode="x")

    assert sha256(SOURCE) == source_hash

    # 재현 가능한 설정과 hash 기록
    metadata = {
        "protocol": "validation_v1",
        "seed": SEED,
        "source": str(SOURCE.relative_to(ROOT)),
        "source_sha256": source_hash,
        "split_file": str(OUTPUT.relative_to(ROOT)),
        "split_sha256": sha256(OUTPUT),
        "allocation": "category_largest_remainder",
        "counts": {
            "train": N_TRAIN,
            "development": N_DEV,
            "audit": N_AUDIT,
        },
        "limitations": (
            "Audit is derived from the historical holdout "
            "and is not an independent unseen evaluation set."
        ),
    }

    MANIFEST.parent.mkdir(parents=True, exist_ok=True)

    with MANIFEST.open("x") as f:
        json.dump(metadata, f, indent=2)

    print("===== VALIDATION PROTOCOL V1 =====")
    print(result["subset"].value_counts().to_string())

    print("\n===== CATEGORY DIAGNOSTICS =====")
    print("Original Holdout categories:", len(counts))
    print("Audit categories:", int((allocation > 0).sum()))
    print(
        "Development categories:",
        int(((counts - allocation) > 0).sum())
    )

    print(
        "Maximum allocation deviation:",
        round(float((allocation - ideal).abs().max()), 6)
    )

    print("\n===== INTEGRITY CHECKS =====")
    print("Original split unchanged:", True)
    print("Train/Holdout overlap:", 0)
    print("Development/Audit overlap:", 0)
    print("Original split SHA-256:", source_hash)
    print("Validation split SHA-256:", sha256(OUTPUT))

    print("\n===== VALIDATION FREEZE PASSED =====")


if __name__ == "__main__":
    main()
