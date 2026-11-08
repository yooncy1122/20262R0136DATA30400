"""검증 split 생성: leaf category로 stratify한 10% holdout + 5-fold 번호 (seed 42).

train의 item_id가 모두 고유하므로 instance 단위 split = 상품 단위 split이다.
"""
import collections

import numpy as np
import pandas as pd

from .config import SEED, SPLIT_PATH
from .data import load_all


def stratified_folds(labels, n_folds: int, seed: int = SEED) -> np.ndarray:
    rng = np.random.default_rng(seed)
    folds = np.empty(len(labels), dtype=int)
    by_label = collections.defaultdict(list)
    for i, l in enumerate(labels):
        by_label[l].append(i)
    for l in sorted(by_label):
        idxs = np.array(by_label[l])
        rng.shuffle(idxs)
        offset = int(rng.integers(n_folds))
        for j, i in enumerate(idxs):
            folds[i] = (j + offset) % n_folds
    return folds


def make_splits(path=SPLIT_PATH) -> pd.DataFrame:
    _, train, _, _ = load_all()
    labels = [t["category_path"] for t in train]
    split = pd.DataFrame({
        "query_id": [t["query_id"] for t in train],
        "item_id": [t["item_id"] for t in train],
        "category_path": labels,
        "fold5": stratified_folds(labels, 5, SEED),
        "holdout": stratified_folds(labels, 10, SEED) == 0,
    })
    path.parent.mkdir(parents=True, exist_ok=True)
    split.to_csv(path, index=False)
    return split
