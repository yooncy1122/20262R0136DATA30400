"""Controlled DRR ablation and failure-group analysis.

Development only.
Fixed ensemble weights.
No audit or test evaluation.
Aggregate statistics only.
"""

import sys
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data import load_all
from src.evaluate import load_run
from src.rerank_utils import zscore_rows
from scripts.evaluate_validation import load_protocol
from scripts.experiment_pf import paired


def rank_scores(scores, candidates, gold):

    order = np.argsort(
        -scores, axis=1, kind="stable"
    )

    ranked = np.take_along_axis(
        candidates, order, axis=1
    )

    match = ranked == gold[:, None]

    return np.where(
        match.any(axis=1),
        match.argmax(axis=1) + 1,
        1000000,
    )


def metrics(rank):

    return {
        "n": int(len(rank)),
        "R@1": float((rank <= 1).mean()),
        "R@10": float((rank <= 10).mean()),
        "hits_at_10": int((rank <= 10).sum()),
        "MRR@50": float(
            np.where(
                rank <= 50, 1.0 / rank, 0
            ).mean()
        ),
    }


def compare(new, base):

    return paired(
        new <= 10,
        base <= 10,
        seed=42,
        n_boot=2000,
    )


def main():

    out = ROOT / "experiments/DRR_ablation_v1"

    assert not out.exists()

    protocol, meta = load_protocol()

    dev_ids = set(
        protocol.loc[
            protocol["subset"] == "development",
            "query_id"
        ]
    )

    F = load_run("E16_fusion", "holdout")

    idx = np.array([
        i for i, q in enumerate(F["qids"])
        if str(q) in dev_ids
    ])

    qids = F["qids"][idx].astype(str)

    assert len(qids) == len(set(qids)) == 1197
    assert set(qids) == dev_ids

    candidates = F["top_idx"][idx, :50]

    assert candidates.shape == (1197, 50)

    assert all(
        len(set(row)) == 50
        for row in candidates
    )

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

    def load_old(exp, filename, shape):

        arr = np.load(
            ROOT / "experiments" /
            exp / filename,
            allow_pickle=False,
        )

        assert arr.shape == shape

        arr = arr[idx].astype(np.float32)

        assert np.isfinite(arr).all()

        return arr

    e31 = load_old(
        "E16_rerank",
        "ce_holdout.npy",
        (1995, 50),
    )

    r1 = load_old(
        "R1_ft_minilm",
        "ce_holdout.npy",
        (1995, 50),
    )

    r1_per = load_old(
        "R1_ft_minilm",
        "ce_holdout_reviews.npy",
        (1995, 50, 5),
    )

    assert np.allclose(
        r1_per.mean(axis=2), r1,
        atol=1e-5, rtol=1e-5
    )

    fusion = F["top_scores"][idx, :50]

    fixed = (
        zscore_rows(e31)
        + 2 * zscore_rows(fusion)
    )

    def ensemble_rank(ce):

        score = fixed + 2 * zscore_rows(ce)

        return rank_scores(
            score, candidates, gold
        )

    def review_hit_matrix(per):

        return np.stack([
            rank_scores(
                per[:, :, r],
                candidates,
                gold,
            ) <= 10
            for r in range(5)
        ], axis=1)

    base = ensemble_rank(r1)

    base_hit = base <= 10

    in50 = (
        candidates == gold[:, None]
    ).any(axis=1)

    failed = (~base_hit) & in50

    old_review_hits = review_hit_matrix(r1_per)

    group_a = failed & old_review_hits.any(axis=1)
    group_b = failed & ~old_review_hits.any(axis=1)

    assert base_hit.sum() == 889
    assert failed.sum() == 188
    assert group_a.sum() == 119
    assert group_b.sum() == 69
    assert (~in50).sum() == 120

    print("===== BASELINE VERIFIED =====")
    print("R1 hits:", int(base_hit.sum()))
    print("Group A:", int(group_a.sum()))
    print("Group B:", int(group_b.sum()))

    pure = {}
    ens = {}
    review_hits = {}

    pure["R1"] = rank_scores(
        r1, candidates, gold
    )

    ens["R1"] = base
    review_hits["R1"] = old_review_hits

    # -----------------------------------
    # 신규 DRR score 및 alignment 검증
    # -----------------------------------

    for mode in [
        "control",
        "uniform",
        "information",
    ]:

        p = (
            ROOT / "experiments" /
            f"DRR_{mode}_v1"
        )

        hist = json.loads(
            (p / "history.json").read_text()
        )

        cfg = hist["config"]

        assert cfg["drr_mode"] == mode
        assert cfg["epochs"] == 1
        assert cfg["seed"] == 42
        assert cfg["validation_subset"] == "development"
        assert cfg["debug_n_train"] == 0
        assert cfg["debug_n_eval"] == 0

        with np.load(
            p / "development_alignment.npz",
            allow_pickle=False,
        ) as z:

            assert np.array_equal(
                qids, z["qids"].astype(str)
            )

            assert np.array_equal(
                candidates, z["candidates"]
            )

        ce = np.load(
            p / "ce_development.npy",
            allow_pickle=False,
        )

        per = np.load(
            p / "ce_development_reviews.npy",
            allow_pickle=False,
        )

        assert ce.shape == (1197, 50)
        assert per.shape == (1197, 50, 5)
        assert np.isfinite(ce).all()
        assert np.isfinite(per).all()

        assert np.allclose(
            ce, per.mean(axis=2),
            atol=1e-6
        )

        pure[mode] = rank_scores(
            ce, candidates, gold
        )

        ens[mode] = ensemble_rank(ce)

        review_hits[mode] = (
            review_hit_matrix(per)
        )

    assert (pure["control"] <= 10).sum() == 822
    assert (pure["uniform"] <= 10).sum() == 820
    assert (pure["information"] <= 10).sum() == 821

    # -----------------------------------
    # 1. Pure 및 fixed ensemble 성능
    # -----------------------------------

    pure_report = {
        k: metrics(v)
        for k, v in pure.items()
    }

    ensemble_report = {
        k: metrics(v)
        for k, v in ens.items()
    }

    # -----------------------------------
    # 2. Controlled paired comparisons
    # -----------------------------------

    comparisons = {}

    for name, ranks in [
        ("pure", pure),
        ("ensemble", ens),
    ]:

        comparisons[name] = {}

        for a, b in [
            ("uniform", "control"),
            ("information", "control"),
            ("information", "uniform"),
            ("control", "R1"),
            ("uniform", "R1"),
            ("information", "R1"),
        ]:

            comparisons[name][f"{a}_vs_{b}"] = (
                compare(ranks[a], ranks[b])
            )

    # -----------------------------------
    # 3. 기존 실패 유형별 회복률
    # -----------------------------------

    groups = {
        "old_success": base_hit,
        "old_failure_A": group_a,
        "old_failure_B": group_b,
    }

    recovery = {}

    for mode in [
        "control",
        "uniform",
        "information",
    ]:

        hit = ens[mode] <= 10

        recovery[mode] = {
            "recovered_A": int(
                (hit & group_a).sum()
            ),
            "recovered_B": int(
                (hit & group_b).sum()
            ),
            "recovered_total": int(
                (hit & failed).sum()
            ),
            "lost_old_successes": int(
                ((~hit) & base_hit).sum()
            ),
            "group_metrics": {
                name: metrics(ens[mode][mask])
                for name, mask in groups.items()
            },
        }

    # -----------------------------------
    # 4. 개별 리뷰의 ranking 능력
    # -----------------------------------

    review_report = {}

    for mode, hits in review_hits.items():

        review_report[mode] = {}

        for name, mask in {
            "all_in50": in50,
            **groups,
        }.items():

            h = hits[mask]

            review_report[mode][name] = {
                "queries": int(mask.sum()),
                "mean_review_hit_count": float(
                    h.sum(axis=1).mean()
                ),
                "any_review_hit": int(
                    h.any(axis=1).sum()
                ),
                "all_reviews_hit": int(
                    h.all(axis=1).sum()
                ),
                "review_hit_rate": float(h.mean()),
                "hit_count_histogram": np.bincount(
                    h.sum(axis=1), minlength=6
                ).tolist(),
            }

    report = {
        "subset": "development",
        "split_sha256": meta["split_sha256"],
        "n": 1197,
        "seed": 42,
        "bootstrap_samples": 2000,
        "fixed_weights": {
            "E31": 1,
            "MiniLM": 2,
            "E16": 2,
        },
        "pure_metrics": pure_report,
        "ensemble_metrics": ensemble_report,
        "paired_comparisons": comparisons,
        "failure_recovery": recovery,
        "review_level_analysis": review_report,
        "audit_evaluated": False,
        "test_evaluated": False,
    }

    out.mkdir(parents=True, exist_ok=False)

    with (out / "summary.json").open("x") as f:
        json.dump(report, f, indent=2)

    for label, obj in [
        ("PURE RERANKER", pure_report),
        ("FIXED ENSEMBLE", ensemble_report),
        ("PAIRED COMPARISONS", comparisons),
        ("FAILURE RECOVERY", recovery),
        ("REVIEW-LEVEL ANALYSIS", review_report),
    ]:

        print(f"\n===== {label} =====")
        print(json.dumps(obj, indent=2))

    print("\n===== DRR ABLATION ANALYSIS PASSED =====")


if __name__ == "__main__":
    main()
