"""같은 후보(상위 K개) 위에서 reranker 점수 여러 개 + 1단계 점수를 섞어 비교한다 (R1 평가, CPU).

점수 = sum_k w_k * z(ce_k) + lam * z(fusion), query별 z-score (후보 K개 기준). K위 밖은 1단계 순서 유지.
  holdout: python scripts/combine_ce.py --split holdout --cand E16_fusion --ce E16_rerank,R1_ft_minilm --exp R1_combo
           -> 각 CE 단독, 고정 lam=1, (w, lam) 작은 격자의 2-fold 교차 평가, E16_rerank 대비 paired bootstrap
  test   : python scripts/combine_ce.py --split test --cand E16_fusion --ce E16_rerank,R1_ft_minilm --exp R1_combo
           -> holdout에서 고른 (w, lam)으로 제출 파일
--ce의 각 폴더에는 같은 후보 순서의 ce_<split>.npy가 있어야 한다 (E16_rerank: E31 점수, R1: e30_rerank.py 결과).
"""
import argparse
import itertools
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.config import EXP_DIR, set_seed
from src.data import load_all
from src.evaluate import load_run, recall_table, save_run
from src.rerank_utils import holdout_halves, zscore_rows
from src.stats import paired_bootstrap
from src.submission import submission_path, validate_submission, write_submission

W_GRID = (0.0, 0.25, 0.5, 1.0, 2.0)
LAM_GRID = (0.5, 1.0, 2.0)


def combine(F, zs, ws, lam, K, gold=None):
    n = len(F["qids"])
    comb = sum(w * z for w, z in zip(ws, zs)) + lam * zscore_rows(F["top_scores"][:, :K])
    order = np.argsort(-comb, axis=1, kind="stable")
    top = np.concatenate([np.take_along_axis(F["top_idx"][:, :K], order, axis=1), F["top_idx"][:, K:]], axis=1)
    sc = np.concatenate([np.take_along_axis(comb, order, axis=1), np.full((n, F["top_idx"].shape[1] - K), -1e9)], axis=1)
    ranks = None
    if gold is not None:
        hit = top == gold[:, None]
        ranks = np.where(hit.any(1), hit.argmax(1) + 1, 10**6).astype(np.int32)
    return {"top_idx": top.astype(np.int32), "top_scores": sc.astype(np.float32), "gold_rank": ranks}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", choices=["holdout", "test"], required=True)
    ap.add_argument("--cand", default="E16_fusion")
    ap.add_argument("--ce", required=True, help="쉼표 구분 CE 점수 폴더. 첫 번째가 기준(E16_rerank)")
    ap.add_argument("--base", default="E16_rerank", help="holdout 비교 대상 run")
    ap.add_argument("--exp", default="R1_combo")
    a = ap.parse_args()
    set_seed()   # 명세서의 seed 고정 (random, numpy, torch)
    catalog, train, test, _ = load_all()
    cat_ids = [c["item_id"] for c in catalog]
    id2row = {c: i for i, c in enumerate(cat_ids)}
    F = load_run(a.cand, a.split)
    qids = [str(q) for q in F["qids"]]
    names = a.ce.split(",")
    out = EXP_DIR / a.exp
    # In test mode a component with weight 0 cannot change the ranking, so its scores are not
    # loaded (this lets the pipeline run on a new test set without that model's checkpoint).
    w_fixed = json.load(open(out / "combo.json"))["best"]["w"] if a.split == "test" else [1.0] * len(names)
    ces = [np.load(EXP_DIR / c / f"ce_{a.split}.npy").astype(np.float64) if w != 0 else None
           for c, w in zip(names, w_fixed)]
    K = next(c.shape[1] for c in ces if c is not None)
    assert all(c.shape == (len(qids), K) for c in ces if c is not None), [c.shape for c in ces if c is not None]
    assert all(np.isfinite(c).all() for c in ces if c is not None)
    zs = [zscore_rows(c) if c is not None else np.zeros((len(qids), K)) for c in ces]
    out.mkdir(parents=True, exist_ok=True)

    if a.split == "holdout":
        by = {t["query_id"]: t for t in train}
        gold = np.array([id2row[by[q]["item_id"]] for q in qids])
        n, H = len(qids), holdout_halves(len(qids))
        r10 = lambda g: float((g <= 10).mean())
        rep = {"cand": a.cand, "ce": names, "K": K}
        # 각 CE 단독 (후보 K개 안에서만), 각 CE + fusion 고정 lam=1
        for nm, z in zip(names, zs):
            rep[f"{nm}_alone"] = r10(combine(F, [z], [1.0], 0.0, K, gold)["gold_rank"])
            rep[f"{nm}_lam1"] = r10(combine(F, [z], [1.0], 1.0, K, gold)["gold_rank"])
        # 작은 격자: 첫 CE 가중치 {0,1}, 나머지 W_GRID, lam LAM_GRID
        grids = [(0.0, 1.0)] + [W_GRID] * (len(zs) - 1)
        table = []
        for ws in itertools.product(*grids):
            if sum(ws) == 0:
                continue
            for lam in LAM_GRID:
                g = combine(F, zs, ws, lam, K, gold)["gold_rank"]
                table.append({"w": list(ws), "lam": lam, "all": r10(g), "H1": r10(g[H[0]]), "H2": r10(g[H[1]])})
        p1 = max(table, key=lambda t: t["H1"]); p2 = max(table, key=lambda t: t["H2"])
        cv = (p1["H2"] * len(H[1]) + p2["H1"] * len(H[0])) / n
        best = max(table, key=lambda t: t["all"])
        run = combine(F, zs, best["w"], best["lam"], K, gold)
        b = load_run(a.base, "holdout")
        assert [str(q) for q in b["qids"]] == qids
        pb = paired_bootstrap(run["gold_rank"], b["gold_rank"])
        fr = F["gold_rank"]
        buckets = {}
        for lo, hi in [(1, 10), (11, 20), (21, 30), (31, K)]:
            m = (fr >= lo) & (fr <= hi)
            buckets[f"{lo}-{hi}"] = {"n": int(m.sum()), "base_in_top10": r10(b["gold_rank"][m]), "new_in_top10": r10(run["gold_rank"][m])}
        rep.update({"best": best, "cv_R@10": cv, "picks": [p1, p2], "vs_" + a.base: pb, "buckets": buckets,
                    "table": table, **{k: v for k, v in recall_table(run["gold_rank"]).items() if k.startswith("R@")}})
        save_run(a.exp, "holdout", qids, run, extra={"w": best["w"], "lam": best["lam"], "cv_R@10": cv})
        json.dump(rep, open(out / "combo.json", "w"), ensure_ascii=False, indent=2)
        for nm in names:
            print(f"{nm}: 단독 {rep[nm + '_alone']:.4f} | + fusion(lam=1) {rep[nm + '_lam1']:.4f}")
        print(f"최선 w={best['w']} lam={best['lam']} R@10 {best['all']:.4f} (2-fold cv {cv:.4f}, picks {[p['w'] + [p['lam']] for p in (p1, p2)]})")
        print(f"  vs {a.base}: diff {pb['diff']*100:+.2f}%p, 95% CI [{pb['ci_lo']*100:+.2f}, {pb['ci_hi']*100:+.2f}], win {pb['win']} / loss {pb['loss']}")
        for k, v in buckets.items():
            print(f"  1단계 {k}위 ({v['n']}): top-10 진입 {v['base_in_top10']:.3f} -> {v['new_in_top10']:.3f}")
    else:
        rep = json.load(open(out / "combo.json"))
        assert rep["ce"] == names and rep["cand"] == a.cand
        run = combine(F, zs, rep["best"]["w"], rep["best"]["lam"], K)
        save_run(a.exp, "test", qids, run)
        sub = submission_path(a.exp)
        write_submission(sub, qids, run["top_idx"], cat_ids)
        print(f"submission OK (w={rep['best']['w']}, lam={rep['best']['lam']}): "
              f"{validate_submission(sub, [t['query_id'] for t in test], set(cat_ids)):,} rows -> {sub}")


if __name__ == "__main__":
    main()
