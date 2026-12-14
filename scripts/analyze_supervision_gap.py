"""Development-only supervision gap analysis.

Only aggregate statistics are printed.
No review texts, product titles, or individual IDs are exported.
"""

import sys
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data import load_all, tokenize, clean_text
from src.evaluate import load_run
from src.rerank_utils import zscore_rows
from scripts.evaluate_validation import load_protocol


def distribution(x):
    x = np.asarray(x, dtype=float)

    if len(x) == 0:
        return {"n": 0}

    return {
        "n": int(len(x)),
        "mean": float(x.mean()),
        "median": float(np.median(x)),
        "p10": float(np.quantile(x, .1)),
        "p90": float(np.quantile(x, .9)),
    }


def jaccard(a, b):
    return len(a & b) / max(1, len(a | b))


def ranks(scores, candidates, gold):
    order = np.argsort(
        -scores, axis=1, kind="stable"
    )

    ranked = np.take_along_axis(
        candidates, order, axis=1
    )

    hit = ranked == gold[:, None]

    return np.where(
        hit.any(1),
        hit.argmax(1) + 1,
        1000000,
    ), ranked


def main():

    out = ROOT / "experiments/SUPERVISION_gap_v1"

    assert not out.exists(), out

    protocol, _ = load_protocol()

    dev_ids = set(
        protocol.loc[
            protocol["subset"] == "development",
            "query_id"
        ]
    )

    F = load_run("E16_fusion", "holdout")

    full_ids = np.array([
        str(q) for q in F["qids"]
    ])

    idx = np.array([
        i for i, q in enumerate(full_ids)
        if q in dev_ids
    ])

    qids = full_ids[idx]

    assert len(qids) == 1197
    assert len(set(qids)) == 1197
    assert set(qids) == dev_ids

    catalog, train, _, _ = load_all()

    by = {
        str(t["query_id"]): t
        for t in train
    }

    id2row = {
        c["item_id"]: i
        for i, c in enumerate(catalog)
    }

    gold = np.array([
        id2row[by[q]["item_id"]]
        for q in qids
    ])

    candidates = F["top_idx"][idx, :50]

    raw_fusion = F["top_scores"][idx, :50]

    def load_ce(exp):
        arr = np.load(
            ROOT / "experiments" / exp /
            "ce_holdout.npy",
            allow_pickle=False,
        )

        assert arr.shape == (1995, 50)

        arr = arr[idx].copy()

        assert np.isfinite(arr).all()

        return arr

    e31 = load_ce("E16_rerank")
    r1 = load_ce("R1_ft_minilm")

    Z_e31 = zscore_rows(e31)
    Z_r1 = zscore_rows(r1)
    Z_fusion = zscore_rows(raw_fusion)

    ensemble = (
        Z_e31 + 2 * Z_r1 + 2 * Z_fusion
    )

    base_rank, base_order = ranks(
        ensemble, candidates, gold
    )

    success = base_rank <= 10
    in50 = (candidates == gold[:, None]).any(1)

    rerank_failure = (~success) & in50
    retrieval_failure = ~in50

    assert success.sum() == 889
    assert rerank_failure.sum() == 188
    assert retrieval_failure.sum() == 120

    report = {
        "subset": "development",
        "n": len(qids),
        "baseline": "R1",
        "baseline_hits": int(success.sum()),
        "audit_evaluated": False,
        "test_evaluated": False,
    }

    # -------------------------------------------------
    # 1. 실패 위치 분석
    # -------------------------------------------------

    report["failure_breakdown"] = {
        "success": int(success.sum()),
        "rerank_failure": int(rerank_failure.sum()),
        "retrieval_failure": int(retrieval_failure.sum()),
    }

    # -------------------------------------------------
    # 2. 각 모델의 상호보완성
    # -------------------------------------------------

    components = {
        "E31": Z_e31,
        "MiniLM": Z_r1,
        "Fusion": Z_fusion,
    }

    component_hits = {}

    for name, score in components.items():

        r, _ = ranks(score, candidates, gold)

        component_hits[name] = r <= 10

    hit_matrix = np.stack(
        list(component_hits.values()), axis=1
    )

    report["component_complementarity"] = {
        "individual_hits": {
            name: int(hit.sum())
            for name, hit in component_hits.items()
        },
        "oracle_any_component": int(
            hit_matrix.any(1).sum()
        ),
        "all_components_hit": int(
            hit_matrix.all(1).sum()
        ),
        "all_components_miss": int(
            (~hit_matrix.any(1)).sum()
        ),
        "ensemble_miss_but_component_hit": int(
            ((~success) & hit_matrix.any(1)).sum()
        ),
        "ensemble_hit_but_all_components_miss": int(
            (success & ~hit_matrix.any(1)).sum()
        ),
        "rerank_failure_rescuable_by_component": int(
            (rerank_failure & hit_matrix.any(1)).sum()
        ),
    }

    # -------------------------------------------------
    # 3. Review별 Ranking 분석
    # -------------------------------------------------

    per = np.load(
        ROOT / "experiments/R1_ft_minilm" /
        "ce_holdout_reviews.npy",
        allow_pickle=False,
    )

    assert per.shape == (1995, 50, 5)

    per = per[idx].astype(np.float32)

    assert np.isfinite(per).all()

    assert np.allclose(
        per.mean(axis=2), r1,
        atol=1e-5,
        rtol=1e-5,
    )

    review_ranks = []

    for r in range(5):

        rank, _ = ranks(
            per[:, :, r], candidates, gold
        )

        review_ranks.append(rank)

    review_ranks = np.stack(
        review_ranks, axis=1
    )

    review_hits = review_ranks <= 10

    def review_group(mask):

        hit = review_hits[mask]

        return {
            "n": int(mask.sum()),
            "mean_individual_review_hits": float(
                hit.sum(axis=1).mean()
            ),
            "any_review_top10": int(
                hit.any(1).sum()
            ),
            "all_reviews_top10": int(
                hit.all(1).sum()
            ),
            "no_review_top10": int(
                (~hit.any(1)).sum()
            ),
            "review_hit_count_histogram": (
                np.bincount(
                    hit.sum(1), minlength=6
                ).tolist()
            ),
        }

    report["review_supervision"] = {
        "success": review_group(success),
        "rerank_failure": review_group(rerank_failure),
    }

    # -------------------------------------------------
    # 4. Score Margin 분석
    # -------------------------------------------------

    margin_report = {}

    for name, score in {
        **components,
        "R1_ensemble": ensemble,
    }.items():

        values = {
            "success": [],
            "rerank_failure": [],
        }

        for i in np.flatnonzero(in50):

            pos = np.flatnonzero(
                candidates[i] == gold[i]
            )[0]

            neg = np.delete(score[i], pos)

            tenth_negative = np.sort(neg)[-10]

            margin = (
                score[i, pos] - tenth_negative
            )

            group = (
                "success" if success[i]
                else "rerank_failure"
            )

            values[group].append(float(margin))

        margin_report[name] = {
            g: distribution(v)
            for g, v in values.items()
        }

    report["top10_score_margin"] = margin_report

    # -------------------------------------------------
    # 5. 유사 상품 및 속성 혼동
    # -------------------------------------------------

    title_tokens = [
        set(tokenize(
            c["title"],
            stem=True,
            join_units=True,
        ))
        for c in catalog
    ]

    # 수치가 포함된 token을 규격의 proxy로 이용
    numeric_tokens = [
        {t for t in tokens
         if any(ch.isdigit() for ch in t)}
        for tokens in title_tokens
    ]

    stores = [
        clean_text(c["store"]).strip()
        for c in catalog
    ]

    # 동일 Category 여부는 train label로 알려진
    # 상품끼리만 확인한다.
    train_ids = set(
        protocol.loc[
            protocol["subset"] == "train",
            "query_id"
        ]
    )

    item_categories = defaultdict(set)

    def category_key(t):
        return json.dumps(
            t["category_path"],
            ensure_ascii=False,
            sort_keys=True,
        )

    for q in train_ids:
        t = by[q]

        item_categories[t["item_id"]].add(
            category_key(t)
        )

    def similarity_group(mask):

        title_sim = []
        store_matches = []
        numeric_conflicts = []
        category_matches = []

        for i in np.flatnonzero(mask):

            g = int(gold[i])

            wrong = [
                int(d) for d in base_order[i]
                if d != g
            ][:10]

            for d in wrong:

                title_sim.append(
                    jaccard(
                        title_tokens[g],
                        title_tokens[d],
                    )
                )

                if stores[g] and stores[d]:
                    store_matches.append(
                        stores[g] == stores[d]
                    )

                if numeric_tokens[g] and numeric_tokens[d]:
                    numeric_conflicts.append(
                        numeric_tokens[g].isdisjoint(
                            numeric_tokens[d]
                        )
                    )

                cats = item_categories.get(
                    catalog[d]["item_id"]
                )

                if cats:
                    category_matches.append(
                        category_key(by[qids[i]]) in cats
                    )

        return {
            "queries": int(mask.sum()),
            "title_jaccard": distribution(title_sim),
            "same_store": distribution(store_matches),
            "disjoint_numeric_tokens": distribution(
                numeric_conflicts
            ),
            "same_known_category": distribution(
                category_matches
            ),
        }

    report["product_confusion"] = {
        "success": similarity_group(success),
        "rerank_failure": similarity_group(rerank_failure),
    }

    # -------------------------------------------------
    # 6. 리뷰의 길이 및 lexical coverage
    # -------------------------------------------------

    def coverage_group(mask):

        lengths = []
        distinct_tokens = []
        coverage = []

        for i in np.flatnonzero(mask):

            reviews = by[qids[i]]["reviews"]

            toks = [
                tokenize(
                    r["text"],
                    stem=True,
                    join_units=True,
                )
                for r in reviews
            ]

            union = set(
                t for r in toks for t in r
            )

            gt = title_tokens[gold[i]]

            lengths.append(
                np.mean([len(r) for r in toks])
            )

            distinct_tokens.append(len(union))

            coverage.append(
                len(union & gt) / max(1, len(gt))
            )

        return {
            "mean_review_length": distribution(lengths),
            "unique_query_tokens": distribution(
                distinct_tokens
            ),
            "gold_title_token_coverage": distribution(
                coverage
            ),
        }

    report["query_information"] = {
        "success": coverage_group(success),
        "rerank_failure": coverage_group(
            rerank_failure
        ),
        "retrieval_failure": coverage_group(
            retrieval_failure
        ),
    }

    # -------------------------------------------------
    # 7. Category별 성능 분산
    # -------------------------------------------------

    categories = defaultdict(list)

    for i, q in enumerate(qids):

        categories[
            category_key(by[q])
        ].append(i)

    # Category당 표본이 너무 작으면 제외
    eligible = [
        np.asarray(rows)
        for rows in categories.values()
        if len(rows) >= 5
    ]

    report["category_heterogeneity"] = {
        "total_categories": len(categories),
        "categories_with_at_least_5_queries": len(
            eligible
        ),
        "category_recall_distribution": distribution([
            success[rows].mean()
            for rows in eligible
        ]),
        "category_candidate_recall_distribution": distribution([
            in50[rows].mean()
            for rows in eligible
        ]),
    }

    # 집계 통계만 저장
    out.mkdir(parents=True, exist_ok=False)

    (out / "summary.json").write_text(
        json.dumps(report, indent=2)
    )

    print(json.dumps(report, indent=2))

    print(
        "\n===== SUPERVISION GAP ANALYSIS PASSED ====="
    )


if __name__ == "__main__":
    main()
