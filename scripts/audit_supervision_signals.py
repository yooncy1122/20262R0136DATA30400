"""Audit training negatives and review informativeness.

Development-only ranking analysis.
Train-only category lookup and negative-cache analysis.
Aggregate outputs only.
"""

import sys
import json
from collections import Counter
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data import load_all, tokenize
from src.evaluate import load_run
from src.rerank_utils import zscore_rows
from scripts.evaluate_validation import load_protocol


def category(t):
    return json.dumps(
        t["category_path"],
        sort_keys=True,
        ensure_ascii=False,
    )


def tokens(text):
    return set(tokenize(
        text or "",
        stem=True,
        join_units=True,
    ))


def main():
    out = ROOT / "experiments/SUPERVISION_signals_v1"
    assert not out.exists()

    catalog, train, _, _ = load_all()
    protocol, _ = load_protocol()

    train_ids = set(protocol.loc[
        protocol["subset"] == "train",
        "query_id",
    ])

    dev_ids = set(protocol.loc[
        protocol["subset"] == "development",
        "query_id",
    ])

    by = {str(t["query_id"]): t for t in train}

    id2row = {
        c["item_id"]: i
        for i, c in enumerate(catalog)
    }

    cat_by_row = {}

    for q in train_ids:
        t = by[q]
        row = id2row[t["item_id"]]
        cat_by_row.setdefault(row, set()).add(category(t))

    @lru_cache(maxsize=None)
    def title(i):
        return tokens(catalog[i]["title"])

    # -----------------------------------------
    # 1. Training Negative Pool audit
    # -----------------------------------------

    n1_path = (
        ROOT / "data/cache/hardneg/n1_e16_e31.npz"
    )

    train_run_path = Path.home() / (
        "DATA304_backup/extracted/20262R0136DATA30400/"
        "experiments/E16_fusion/run_train.npz"
    )

    with np.load(train_run_path, allow_pickle=False) as f:
        train_qids = f["qids"].astype(str)
        train_cand = f["top_idx"].copy()

    assert len(train_qids) == len(set(train_qids)) == 18005
    assert set(train_qids) == train_ids

    train_index = {
        q: i for i, q in enumerate(train_qids)
    }

    pool_stats = {}

    # CPU 비용 절약을 위해 고정된 2,000개 Train Query
    rng = np.random.default_rng(42)

    with np.load(n1_path, allow_pickle=False) as n1:

        qids = n1["qids"].astype(str)

        assert len(qids) == len(set(qids)) == 18005
        assert set(qids) == train_ids

        sample = np.sort(rng.choice(
            len(qids), 2000, replace=False
        ))

        for key in [
            "ce_pool",
            "fus_pool",
            "other_pool",
        ]:

            known = same = total = 0
            similarity = []
            source_rank = []

            pool = n1[key]

            for i in sample:

                t = by[qids[i]]
                g = id2row[t["item_id"]]
                c = category(t)

                original = train_cand[
                    train_index[qids[i]]
                ]

                rankmap = {
                    int(d): j + 1
                    for j, d in enumerate(original)
                }

                gt = title(g)

                for d in pool[i]:

                    if d < 0:
                        continue

                    d = int(d)

                    assert d != g

                    total += 1

                    if d in cat_by_row:
                        known += 1
                        same += int(c in cat_by_row[d])

                    dt = title(d)

                    similarity.append(
                        len(gt & dt) /
                        max(1, len(gt | dt))
                    )

                    source_rank.append(
                        rankmap.get(d, 201)
                    )

            pool_stats[key] = {
                "queries_sampled": 2000,
                "total_negatives": total,
                "known_category_count": known,
                "known_category_fraction": known / total,
                "same_category_fraction_among_known": (
                    same / known if known else None
                ),
                "mean_title_jaccard": float(
                    np.mean(similarity)
                ),
                "median_fusion_rank": float(
                    np.median(source_rank)
                ),
                "outside_top200_fraction": float(
                    (np.asarray(source_rank) == 201).mean()
                ),
            }

    # -----------------------------------------
    # 2. Catalog-derived IDF
    # -----------------------------------------

    df = Counter()

    for i in range(len(catalog)):
        df.update(title(i))

    def idf(t):
        return np.log(
            1 + (len(catalog) - df[t] + .5) /
            (df[t] + .5)
        )

    def coverage(review, product):
        if not product:
            return 0.0

        return (
            sum(idf(t) for t in review & product) /
            sum(idf(t) for t in product)
        )

    # -----------------------------------------
    # 3. Development review-level audit
    # -----------------------------------------

    F = load_run("E16_fusion", "holdout")

    idx = np.array([
        i for i, q in enumerate(F["qids"])
        if str(q) in dev_ids
    ])

    assert len(idx) == 1197
    assert set(F["qids"][idx].astype(str)) == dev_ids

    candidates = F["top_idx"][idx, :50]

    per = np.load(
        ROOT / "experiments/R1_ft_minilm/"
        "ce_holdout_reviews.npy",
        allow_pickle=False,
    )[idx].astype(np.float32)

    assert per.shape == (1197, 50, 5)
    assert np.isfinite(per).all()

    e31 = np.load(
        ROOT / "experiments/E16_rerank/ce_holdout.npy",
        allow_pickle=False,
    )[idx]

    mini = np.load(
        ROOT / "experiments/R1_ft_minilm/ce_holdout.npy",
        allow_pickle=False,
    )[idx]

    ensemble = (
        zscore_rows(e31)
        + 2 * zscore_rows(mini)
        + 2 * zscore_rows(F["top_scores"][idx, :50])
    )

    gold = np.array([
        id2row[by[str(q)]["item_id"]]
        for q in F["qids"][idx]
    ])

    order = np.argsort(-ensemble, axis=1, kind="stable")

    top10 = np.take_along_axis(
        candidates, order[:, :10], axis=1
    )

    baseline_hit = (top10 == gold[:, None]).any(1)
    assert baseline_hit.sum() == 889

    groups = {
        "success": [],
        "rerank_failure": [],
    }

    for i, original_i in enumerate(idx):

        pos = np.flatnonzero(candidates[i] == gold[i])

        if len(pos) == 0:
            continue

        assert len(pos) == 1

        p = pos[0]

        t = by[str(F["qids"][original_i])]

        review_tokens = [
            tokens(r["text"])
            for r in t["reviews"]
        ]

        gt = title(gold[i])

        # 각 리뷰가 정답 제목을 얼마나 설명하는가
        gold_coverage = np.array([
            coverage(r, gt)
            for r in review_tokens
        ])

        # 정답과 경쟁 상품의 lexical 구별 가능성
        neg_rows = [
            int(d) for d in candidates[i]
            if d != gold[i]
        ]

        lexical_margin = np.array([
            coverage(r, gt) - max(
                coverage(r, title(d))
                for d in neg_rows
            )
            for r in review_tokens
        ])

        # 실제 MiniLM의 리뷰별 Top-10 Margin
        neg = np.delete(per[i], p, axis=0)

        ce_margin = (
            per[i, p] - np.sort(neg, axis=0)[-10]
        )

        ranks = np.argsort(
            -per[i], axis=0, kind="stable"
        )

        review_hit = (ranks[:10] == p).any(0)

        lengths = np.array([
            len(r) for r in review_tokens
        ], dtype=float)

        name = (
            "success" if baseline_hit[i]
            else "rerank_failure"
        )

        groups[name].append({
            "coverage": gold_coverage,
            "lexical_margin": lexical_margin,
            "length": lengths,
            "ce_margin": ce_margin,
            "hit": review_hit,
        })

    assert len(groups["success"]) == 889
    assert len(groups["rerank_failure"]) == 188

    review_stats = {}

    for name, rows in groups.items():

        measures = {}

        for signal in [
            "coverage",
            "lexical_margin",
            "length",
        ]:

            corr = []
            selected_hit = []
            random_hit = []
            oracle_hit = []

            pooled_signal = []
            pooled_margin = []

            for r in rows:

                x = r[signal]
                y = r["ce_margin"]

                pooled_signal.extend(x.tolist())
                pooled_margin.extend(y.tolist())

                if np.std(x) > 0 and np.std(y) > 0:
                    c = spearmanr(x, y).statistic

                    if np.isfinite(c):
                        corr.append(float(c))

                # 동점이면 해당 리뷰들의 평균 성공률
                best = np.flatnonzero(x == x.max())

                selected_hit.append(
                    r["hit"][best].mean()
                )

                random_hit.append(r["hit"].mean())
                oracle_hit.append(r["hit"].any())

            measures[signal] = {
                "mean_within_query_spearman": (
                    float(np.mean(corr)) if corr else None
                ),
                "correlation_queries": len(corr),
                "pooled_spearman": float(spearmanr(
                    pooled_signal, pooled_margin
                ).statistic),
                "signal_selected_review_hit_rate": float(
                    np.mean(selected_hit)
                ),
                "uniform_random_review_hit_rate": float(
                    np.mean(random_hit)
                ),
                "oracle_review_hit_rate": float(
                    np.mean(oracle_hit)
                ),
            }

        review_stats[name] = {
            "n": len(rows),
            "signals": measures,
        }

    report = {
        "seed": 42,
        "training_negative_audit": pool_stats,
        "review_signal_audit": review_stats,
        "audit_evaluated": False,
        "test_evaluated": False,
    }

    out.mkdir(parents=True, exist_ok=False)

    (out / "summary.json").write_text(
        json.dumps(report, indent=2)
    )

    print(json.dumps(report, indent=2))

    print(
        "\n===== SUPERVISION SIGNAL AUDIT PASSED ====="
    )


if __name__ == "__main__":
    main()
