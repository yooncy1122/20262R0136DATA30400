"""Phase 1에서 고른 BM25 최종 설정(experiments/phase1_summary.json)으로 holdout과 test를 검색한다.

튜닝을 다시 하지 않고 E06 결과(run_holdout.npz, run_test.npz)만 만든다. AWS에서 E14 test 합치기 전에 실행.
사용법: python scripts/bm25_final.py [--exp_id E06_k1_b_ext]
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.bm25 import BM25
from src.config import EXP_DIR, set_seed
from src.data import FIELDS, load_all, load_splits, make_tokenizer, query_text
from src.evaluate import run_retrieval, save_run


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp_id", default="E06_k1_b_ext")
    ap.add_argument("--splits", default="holdout,test", help="train = holdout을 뺀 학습 query (R1 오답 pool용)")
    a = ap.parse_args()
    set_seed()
    cfg = json.loads((EXP_DIR / "phase1_summary.json").read_text())["final_config"]
    catalog, train, test, _ = load_all()
    id2row = {c["item_id"]: i for i, c in enumerate(catalog)}
    tok = make_tokenizer(**cfg["tok"])
    ft = {f: [tok(c[f]) for c in catalog] for f in FIELDS}
    docs = [ft["title"][i] * cfg["w_title"] + ft["store"][i] * cfg["w_store"]
            + ft["features"][i] + ft["description"][i] for i in range(len(catalog))]
    del ft
    index = BM25(docs, k1=cfg["k1"], b=cfg["b"])
    del docs
    score = lambda x: index.score(tok(query_text(x)), qtf_mode=cfg["qtf"])
    sp = load_splits().set_index("query_id")
    splits = a.splits.split(",")
    for name in ("holdout", "train"):
        if name not in splits:
            continue
        qs = [t for t in train if bool(sp.at[t["query_id"], "holdout"]) == (name == "holdout")]
        run = run_retrieval(score, qs, gold_rows=[id2row[t["item_id"]] for t in qs], log_every=0 if name == "holdout" else 5000)
        m = save_run(a.exp_id, name, [t["query_id"] for t in qs], run, extra={"config": cfg})
        print(f"[{a.exp_id}] {name} ({len(qs):,}) R@10 {m['R@10']:.4f} R@200 {m['R@200']:.4f}", flush=True)
    if "test" in splits:
        run_t = run_retrieval(score, test, log_every=5000)
        save_run(a.exp_id, "test", [t["query_id"] for t in test], run_t)
        print(f"[{a.exp_id}] test run saved", flush=True)


if __name__ == "__main__":
    main()
