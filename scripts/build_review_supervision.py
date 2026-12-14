"""DRR: train-only discriminative review supervision.

No audit/test labels used.
Only aggregate statistics are printed.
No review text is exported.
"""

import hashlib
import json
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data import load_all, tokenize
from scripts.evaluate_validation import load_protocol


def sha256(p):
    h = hashlib.sha256()

    with p.open("rb") as f:
        for chunk in iter(
            lambda: f.read(4 * 1024**2), b""
        ):
            h.update(chunk)

    return h.hexdigest()


def tokens(text):
    return set(tokenize(
        text or "",
        stem=True,
        join_units=True,
    ))


def main():

    out = ROOT / "data/cache/supervision/drr_v1.npz"

    report_path = (
        ROOT / "experiments/DRR_supervision_v1/summary.json"
    )

    assert not out.exists()
    assert not report_path.exists()

    catalog, train, _, _ = load_all()

    protocol, meta = load_protocol()

    train_ids = set(protocol.loc[
        protocol["subset"] == "train",
        "query_id",
    ])

    by = {
        str(t["query_id"]): t
        for t in train
        if str(t["query_id"]) in train_ids
    }

    assert len(by) == 18005
    assert set(by) == train_ids

    id2row = {
        c["item_id"]: i
        for i, c in enumerate(catalog)
    }

    source = Path.home() / (
        "DATA304_backup/extracted/20262R0136DATA30400/"
        "experiments/E16_fusion/run_train.npz"
    )

    with np.load(source, allow_pickle=False) as F:

        qids = F["qids"].astype(str)

        candidates = F["top_idx"][:, :50].copy()

    assert len(qids) == len(set(qids)) == 18005
    assert set(qids) == train_ids
    assert candidates.shape == (18005, 50)
    assert candidates.min() >= 0
    assert candidates.max() < len(catalog)

    assert all(
        len(set(row)) == 50
        for row in candidates
    )

    # Catalog Title 기반 IDF 계산
    @lru_cache(maxsize=None)
    def title(i):
        return tokens(catalog[i]["title"])

    df = Counter()

    for i in range(len(catalog)):
        df.update(title(i))

    N = len(catalog)

    idf = {
        token: float(np.log(
            1 + (N - count + .5) / (count + .5)
        ))
        for token, count in df.items()
    }

    title_denominator = np.array([
        sum(idf[t] for t in title(i))
        for i in range(N)
    ])

    def coverage(review, row):

        denom = title_denominator[row]

        if denom == 0:
            return 0.0

        return (
            sum(
                idf[t]
                for t in review & title(row)
            ) / denom
        )

    n = len(qids)

    gold_coverage = np.zeros(
        (n, 5), dtype=np.float32
    )

    neg_coverage = np.zeros(
        (n, 5), dtype=np.float32
    )

    for i, q in enumerate(qids):

        inst = by[q]

        g = id2row[inst["item_id"]]

        negs = [
            int(d)
            for d in candidates[i]
            if d != g
        ]

        assert len(negs) in (49, 50)

        reviews = inst["reviews"]

        assert len(reviews) == 5

        for r, review in enumerate(reviews):

            rt = tokens(review["text"])

            gold_coverage[i, r] = coverage(rt, g)

            neg_coverage[i, r] = max(
                coverage(rt, d)
                for d in negs
            )

        if (i + 1) % 2000 == 0:
            print(
                f"Processed {i+1:,}/{n:,} train queries",
                flush=True,
            )

    margins = gold_coverage - neg_coverage

    assert margins.shape == (18005, 5)
    assert np.isfinite(margins).all()
    assert margins.min() >= -1.000001
    assert margins.max() <= 1.000001

    # 전체 5개 리뷰 기준 weight 분포 진단
    rho = .75
    tau = .1

    z = margins.astype(np.float64) / tau

    z -= z.max(axis=1, keepdims=True)

    e = np.exp(z)

    soft = e / e.sum(axis=1, keepdims=True)

    weights = (1-rho)/5 + rho*soft

    assert np.allclose(weights.sum(axis=1), 1)

    # 실제 학습에서는 선택된 3개 리뷰에 대해
    # raw margin으로 weight를 다시 정규화한다.

    def dist(x):

        return {
            "mean": float(np.mean(x)),
            "std": float(np.std(x)),
            "min": float(np.min(x)),
            "p10": float(np.quantile(x, .1)),
            "median": float(np.median(x)),
            "p90": float(np.quantile(x, .9)),
            "max": float(np.max(x)),
        }

    out.parent.mkdir(
        parents=True, exist_ok=True
    )

    with out.open("xb") as f:

        np.savez_compressed(
            f,
            qids=qids,
            gold_coverage=gold_coverage,
            negative_coverage=neg_coverage,
            lexical_margin=margins,
        )

    report = {
        "method": "DRR_v1",
        "subset": "train",
        "queries": n,
        "reviews": n*5,
        "negative_source": "E16_fusion_train_top50",
        "source_sha256": sha256(source),
        "validation_split_sha256": (
            meta["split_sha256"]
        ),
        "cache_sha256": sha256(out),
        "gold_coverage": dist(gold_coverage),
        "negative_coverage": dist(neg_coverage),
        "lexical_margin": dist(margins),
        "positive_margin_fraction": float(
            (margins > 0).mean()
        ),
        "queries_with_positive_margin": float(
            (margins > 0).any(axis=1).mean()
        ),
        "within_query_margin_range": dist(
            np.ptp(margins, axis=1)
        ),
        "weight_diagnostic": {
            "rho": rho,
            "tau": tau,
            "max_weight": dist(
                weights.max(axis=1)
            ),
            "min_weight": dist(
                weights.min(axis=1)
            ),
            "effective_review_count": dist(
                1 / (weights**2).sum(axis=1)
            ),
        },
        "audit_labels_used": False,
        "test_labels_used": False,
    }

    report_path.parent.mkdir(
        parents=True, exist_ok=True
    )

    with report_path.open("x") as f:
        json.dump(report, f, indent=2)

    print(json.dumps(report, indent=2))

    print(
        "\n===== DRR SUPERVISION CACHE READY ====="
    )


if __name__ == "__main__":
    main()
