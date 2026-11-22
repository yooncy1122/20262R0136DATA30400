"""E14: 여러 retriever의 상위 200개를 가중합으로 합치기 (z-score fusion).

가중치 고르기: holdout을 반으로 나눠(H1/H2) 한쪽에서 고르고 다른 쪽에서 평가하는 2-fold.
보고하는 성능은 이 교차 평가 점수(cv_R@10)다. 최종 가중치는 holdout 전체에서 다시 고른다.
dense 모델은 train으로 학습했으므로 train에서 가중치를 고르면 안 된다.

모델 묶음
  main : 최고 설정의 seed 모델들 (같은 가중치 1)
  var  : 설정이 다른 dense 모델들 (가중치 w_var)
  bm25 : BM25 최종 (가중치 w_bm)
test run(run_test.npz)이 모두 있으면 test도 합쳐 제출 파일과 reranker 후보를 만든다.
"""
import itertools
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.analyze import analyze
from src.config import EXP_DIR, SEED
from src.data import load_all
from src.evaluate import recall_table, save_run
from src.fusion import fuse, load_runs
from src.stats import paired_bootstrap
from src.submission import submission_path, validate_submission, write_submission

EXP_ID = "E14_fusion"
GROUPS = {
    "main": ["E13b_hn_e13a", "E13d_s7", "E13d_s13"],
    "var": ["E13a_qlen512", "E13c_dlen512", "E12b_hn_dense"],
    "bm25": ["E06_k1_b_ext"],
}
GRID = {"w_var": [0, 0.25, 0.5, 1.0], "w_bm": [0, 0.25, 0.5, 0.75, 1.0, 1.5]}
BASELINE = "E13b_hn_e13a"
TOL = 0.003   # 최고 점수와 이 차이 이내면 더 단순한(모델 수가 적은) 조합을 고른다 (과적합 방지)


def available(split):
    out = {}
    for g, exps in GROUPS.items():
        ok = [e for e in exps if (EXP_DIR / e / f"run_{split}.npz").exists()]
        miss = sorted(set(exps) - set(ok))
        if miss:
            print(f"  [{split}] {g}: 없는 run 제외 -> {miss}")
        out[g] = ok
    return out


def weights_for(groups, w_var, w_bm):
    exps, w = [], []
    for g, ws in [("main", 1.0), ("var", w_var), ("bm25", w_bm)]:
        for e in groups[g]:
            exps.append(e); w.append(ws)
    return exps, w


def main():
    catalog, train, test, _ = load_all()
    cat_ids = [c["item_id"] for c in catalog]
    id2row = {c: i for i, c in enumerate(cat_ids)}
    by = {t["query_id"]: t for t in train}

    groups = available("holdout")
    exps, _ = weights_for(groups, 1, 1)
    runs = dict(zip(exps, load_runs(exps, "holdout")))
    qids = runs[exps[0]]["qids"]
    g = np.array([id2row[by[str(q)]["item_id"]] for q in qids])
    n = len(g)
    half = np.random.default_rng(SEED).permutation(n)
    H = [np.sort(half[: n // 2]), np.sort(half[n // 2:])]

    def sub(run, idx):
        return {k: (v[idx] if len(v) == n else v) for k, v in run.items()}

    # 가중치 조합별 R@10 (H1, H2, 전체)
    table = []
    for w_var, w_bm in itertools.product(GRID["w_var"], GRID["w_bm"]):
        es, ws = weights_for(groups, w_var, w_bm)
        if sum(ws) == 0:
            continue
        r = fuse([runs[e] for e in es], ws, "zscore", gold_rows=g)["gold_rank"]
        table.append({"w_var": w_var, "w_bm": w_bm, "all": float((r <= 10).mean()),
                      "H1": float((r[H[0]] <= 10).mean()), "H2": float((r[H[1]] <= 10).mean())})
        print(f"  w_var={w_var:<5} w_bm={w_bm:<5} R@10 all {table[-1]['all']:.4f} "
              f"(H1 {table[-1]['H1']:.4f} / H2 {table[-1]['H2']:.4f})", flush=True)

    def n_models(t):
        return len(weights_for(groups, t["w_var"], t["w_bm"])[0]) - sum(
            1 for w in weights_for(groups, t["w_var"], t["w_bm"])[1] if w == 0)

    def pick(key):
        top = max(t[key] for t in table)
        near = [t for t in table if t[key] >= top - TOL]
        return min(near, key=lambda t: (n_models(t), -t[key]))

    # 2-fold 교차 평가: H1에서 고른 가중치를 H2에서, H2에서 고른 가중치를 H1에서 평가
    pick1, pick2 = pick("H1"), pick("H2")
    cv = (pick1["H2"] * len(H[1]) + pick2["H1"] * len(H[0])) / n
    final = pick("all")
    print(f"CV: H1에서 고름 {pick1['w_var'], pick1['w_bm']} -> H2 {pick1['H2']:.4f} | "
          f"H2에서 고름 {pick2['w_var'], pick2['w_bm']} -> H1 {pick2['H1']:.4f} | cv_R@10 {cv:.4f}", flush=True)

    es, ws = weights_for(groups, final["w_var"], final["w_bm"])
    run = fuse([runs[e] for e in es], ws, "zscore", gold_rows=g)
    base = runs[BASELINE]["gold_rank"] if BASELINE in runs else None
    pb = paired_bootstrap(run["gold_rank"], base) if base is not None else None
    cfg = {"models": es, "weights": ws, "method": "zscore", "cv_R@10": round(cv, 4),
           "picks": {"H1": [pick1["w_var"], pick1["w_bm"]], "H2": [pick2["w_var"], pick2["w_bm"]]},
           "vs_" + BASELINE: pb}
    m = save_run(EXP_ID, "holdout", qids, run, extra=cfg)
    with open(EXP_DIR / EXP_ID / "fusion.json", "w", encoding="utf-8") as f:
        json.dump({"config": cfg, "grid": table, "holdout": m}, f, ensure_ascii=False, indent=2)
    print(f"[{EXP_ID}] final weights w_var={final['w_var']} w_bm={final['w_bm']} | holdout R@10 {m['R@10']:.4f} "
          f"R@100 {m['R@100']:.4f} R@200 {m['R@200']:.4f} | cv_R@10 {cv:.4f}", flush=True)
    if pb:
        print(f"  vs {BASELINE}: diff {pb['diff']*100:+.2f}%p, 95% CI [{pb['ci_lo']*100:+.2f}, {pb['ci_hi']*100:+.2f}]")
    analyze(EXP_ID, base_id=BASELINE if base is not None else None, split="holdout")

    # test: 같은 모델의 test run이 모두 있을 때만
    if all((EXP_DIR / e / "run_test.npz").exists() for e in es):
        truns = load_runs(es, "test")
        run_t = fuse(truns, ws, "zscore")
        save_run(EXP_ID, "test", truns[0]["qids"], run_t)
        sub_path = submission_path(EXP_ID)
        write_submission(sub_path, [t["query_id"] for t in test], run_t["top_idx"], cat_ids)
        print(f"submission OK: {validate_submission(sub_path, [t['query_id'] for t in test], set(cat_ids)):,} rows -> {sub_path}")
    else:
        print("test run이 없는 모델이 있어 test 합치기는 건너뜀 (AWS에서 실행)")


if __name__ == "__main__":
    main()
