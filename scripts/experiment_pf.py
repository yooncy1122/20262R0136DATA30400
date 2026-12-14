"""PF Field-aware MiniLM ensemble evaluation.

Development only. No audit or test evaluation.
No review text is printed.
"""

import sys
import json
import itertools
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data import load_all
from src.evaluate import load_run
from src.rerank_utils import zscore_rows
from scripts.evaluate_validation import load_protocol


def paired(a, b, seed=42, n_boot=2000):
    """Paired bootstrap on Recall@10 hit indicators."""

    delta = a.astype(float) - b.astype(float)

    rng = np.random.default_rng(seed)

    boot = np.array([
        delta[
            rng.integers(0, len(delta), len(delta))
        ].mean()
        for _ in range(n_boot)
    ])

    return {
        "diff": float(delta.mean()),
        "ci_lo": float(np.quantile(boot, 0.025)),
        "ci_hi": float(np.quantile(boot, 0.975)),
        "win": int((delta > 0).sum()),
        "loss": int((delta < 0).sum()),
    }


def main():

    out = ROOT / "experiments/PF_ensemble"

    assert not out.exists()

    protocol, _ = load_protocol()

    dev_ids = set(
        protocol.loc[
            protocol["subset"] == "development",
            "query_id"
        ]
    )

    F = load_run("E16_fusion", "holdout")

    qids = np.array([
        str(q) for q in F["qids"]
    ])

    idx = np.array([
        i for i, q in enumerate(qids)
        if q in dev_ids
    ])

    assert len(idx) == 1197

    qids = qids[idx]
    candidates = F["top_idx"][idx, :50]

    assert set(qids) == dev_ids

    # 기존 full-holdout score를 development 순서로 선택
    def load_old(exp):
        s = np.load(
            ROOT / "experiments" / exp / "ce_holdout.npy",
            allow_pickle=False,
        )

        assert s.shape == (1995, 50)
        assert np.isfinite(s).all()

        return s[idx].copy()

    e31 = load_old("E16_rerank")
    r1 = load_old("R1_ft_minilm")

    pf_dir = ROOT / "experiments/PF_minilm_fields"

    pf = np.load(
        pf_dir / "ce_development.npy",
        allow_pickle=False,
    )

    # PF Score의 query 및 candidate 정렬 확인
    with np.load(
        pf_dir / "development_alignment.npz",
        allow_pickle=False,
    ) as a:

        assert np.array_equal(
            qids, a["qids"].astype(str)
        )

        assert np.array_equal(
            candidates, a["candidates"]
        )

    assert pf.shape == (1197, 50)
    assert np.isfinite(pf).all()

    Z = [
        zscore_rows(e31),
        zscore_rows(r1),
        zscore_rows(pf),
        zscore_rows(F["top_scores"][idx, :50]),
    ]

    catalog, train, _, _ = load_all()

    id2row = {
        c["item_id"]: i
        for i, c in enumerate(catalog)
    }

    by = {
        str(t["query_id"]): t["item_id"]
        for t in train
    }

    gold = np.array([
        id2row[by[q]]
        for q in qids
    ])

    def evaluate(weights, rows=None):

        score = sum(
            w * z for w, z in zip(weights, Z)
        )

        order = np.argsort(
            -score, axis=1, kind="stable"
        )

        top10 = np.take_along_axis(
            candidates,
            order[:, :10],
            axis=1,
        )

        hit = (
            top10 == gold[:, None]
        ).any(axis=1)

        if rows is not None:
            return float(hit[rows].mean())

        return hit

    baseline = evaluate((1, 2, 0, 2))

    assert baseline.sum() == 889

    pf_control = evaluate((0, 0, 1, 1))

    assert pf_control.sum() == 880

    print("===== BASELINE VERIFIED =====")
    print("R1:", float(baseline.mean()))
    print("PF + Fusion:", float(pf_control.mean()))

    results = []

    def add(name, weights):

        hit = evaluate(weights)

        row = {
            "name": name,
            "weights": list(weights),
            "R@10": float(hit.mean()),
            "hits": int(hit.sum()),
            "vs_R1": paired(hit, baseline),
        }

        results.append(row)

    # 고정 구성 비교
    add("R1_baseline", (1, 2, 0, 2))
    add("PF_only", (0, 0, 1, 0))
    add("PF_fusion", (0, 0, 1, 1))

    add("PF_R1_fusion", (0, 1, 1, 1))
    add("PF_E31_fusion", (1, 0, 2, 2))

    # 기존 R1 유지 + PF 추가
    for w in [0.25, 0.5, 1, 2, 4]:
        add(
            f"R1_plus_PF_{w}",
            (1, 2, w, 2),
        )

    print("\n===== FIXED ENSEMBLES =====")

    for r in results:
        p = r["vs_R1"]

        print(
            f"{r['name']:24s} "
            f"R@10={r['R@10']:.6f} "
            f"hits={r['hits']} "
            f"delta={p['diff']:+.6f} "
            f"CI=[{p['ci_lo']:+.6f},"
            f"{p['ci_hi']:+.6f}]"
        )

    # 제한된 weight grid
    # PF의 상대 가중치를 1로 고정
    grid = list(itertools.product(
        [0, 0.25, 0.5, 1],
        [0, 0.25, 0.5, 1, 2],
        [1],
        [0.5, 1, 2, 4],
    ))

    # 기존 R1 구조를 선택지로 포함
    grid.append((1, 2, 0, 2))

    # Development 내부 2-fold
    rng = np.random.default_rng(42)

    perm = rng.permutation(len(gold))

    H1, H2 = np.array_split(perm, 2)

    scores = []

    for w in grid:

        hit = evaluate(w)

        scores.append({
            "weights": list(w),
            "all": float(hit.mean()),
            "H1": float(hit[H1].mean()),
            "H2": float(hit[H2].mean()),
        })

    best = max(
        scores,
        key=lambda x: x["all"]
    )

    p1 = max(
        scores,
        key=lambda x: x["H1"]
    )

    p2 = max(
        scores,
        key=lambda x: x["H2"]
    )

    cv_hit = np.empty(len(gold), dtype=bool)

    cv_hit[H2] = evaluate(p1["weights"])[H2]
    cv_hit[H1] = evaluate(p2["weights"])[H1]

    best_hit = evaluate(best["weights"])

    summary = {
        "subset": "development",
        "n": len(gold),
        "seed": 42,
        "weight_order": [
            "E31", "R1", "PF", "E16"
        ],
        "baseline_R@10": float(baseline.mean()),
        "fixed_ensembles": results,
        "grid_size": len(grid),
        "grid_best": best,
        "grid_best_vs_R1": paired(
            best_hit, baseline
        ),
        "weight_cv": {
            "R@10": float(cv_hit.mean()),
            "H1_selected": p1["weights"],
            "H2_selected": p2["weights"],
            "vs_R1": paired(cv_hit, baseline),
        },
        "audit_evaluated": False,
        "test_evaluated": False,
    }

    out.mkdir(parents=True, exist_ok=False)

    (out / "summary.json").write_text(
        json.dumps(summary, indent=2)
    )

    (out / "grid.json").write_text(
        json.dumps(scores, indent=2)
    )

    print("\n===== GRID BEST =====")
    print(json.dumps(best, indent=2))

    print("\n===== GRID BEST VS R1 =====")
    print(json.dumps(
        summary["grid_best_vs_R1"],
        indent=2
    ))

    print("\n===== WEIGHT CV =====")
    print(json.dumps(
        summary["weight_cv"],
        indent=2
    ))

    print("\n===== PF ENSEMBLE EVALUATION PASSED =====")


if __name__ == "__main__":
    main()
