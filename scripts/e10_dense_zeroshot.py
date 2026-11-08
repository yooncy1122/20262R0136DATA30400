"""E10: zero-shot dense retrieval (학습 없이 pretrained 인코더로 검색).

리뷰 5개를 쓰는 두 방식을 함께 평가한다.
  concat : 리뷰 5개를 이어 붙여 한 번에 인코딩 (max_len에서 잘림)
  mean   : 리뷰를 하나씩 인코딩한 뒤 벡터 평균
사용법: python3 scripts/e10_dense_zeroshot.py --model minilm [--max_len 256] [--submit]
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.analyze import analyze
from src.config import EXP_DIR, set_seed
from src.data import load_all, load_splits
from src.dense import MODELS, Encoder, cached_encode, concat_texts, doc_texts, review_texts, search
from src.evaluate import save_run
from src.submission import submission_path, validate_submission, write_submission


def query_embs(enc, insts, tag):
    Qc = cached_encode(enc, concat_texts(insts), f"{tag}_concat")
    R = cached_encode(enc, review_texts(insts), f"{tag}_reviews").reshape(len(insts), 5, -1)
    Qm = R.mean(axis=1)
    if enc.normalize:
        Qm /= np.maximum(np.linalg.norm(Qm, axis=1, keepdims=True), 1e-9)
    return {"concat": Qc, "mean": Qm}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="contriever", choices=list(MODELS))
    ap.add_argument("--max_len", type=int, default=256)
    ap.add_argument("--batch_size", type=int, default=64)
    ap.add_argument("--submit", action="store_true", help="test 예측과 제출 파일까지 생성")
    ap.add_argument("--dummy", action="store_true", help="파이프라인 점검용 가짜 인코더")
    a = ap.parse_args()
    set_seed()

    catalog, train, test, _ = load_all()
    cat_ids = [c["item_id"] for c in catalog]
    id2row = {c: i for i, c in enumerate(cat_ids)}
    sp = load_splits().set_index("query_id")
    hold = [t for t in train if sp.at[t["query_id"], "holdout"]]
    g_hold = [id2row[t["item_id"]] for t in hold]

    enc = Encoder(a.model, max_len=a.max_len, batch_size=a.batch_size, dummy=a.dummy)
    D = cached_encode(enc, doc_texts(catalog), "catalog")
    Qs = query_embs(enc, hold, "holdout")

    tag = f"E10_dense_{a.model}" + ("_dummy" if a.dummy else "")
    res = {}
    for mode, Q in Qs.items():
        exp_id = f"{tag}_{mode}"
        run = search(Q, D, g_hold)
        m = save_run(exp_id, "holdout", [t["query_id"] for t in hold], run,
                     extra={"model": MODELS[a.model]["name"], "max_len": a.max_len, "query": mode,
                            "provenance": MODELS[a.model]["provenance"]})
        res[mode] = m
        print(f"[{exp_id}] holdout R@10 {m['R@10']:.4f} R@100 {m['R@100']:.4f} R@200 {m['R@200']:.4f}", flush=True)
        analyze(exp_id, base_id="E06_k1_b_ext", split="holdout")

    best = max(res, key=lambda k: res[k]["R@10"])
    with open(EXP_DIR / f"{tag}_summary.json", "w", encoding="utf-8") as f:
        json.dump({"best_mode": best, "holdout": res}, f, ensure_ascii=False, indent=2)

    if a.submit:
        exp_id = f"{tag}_{best}"
        Qt = query_embs(enc, test, "test")[best]
        run_t = search(Qt, D)
        save_run(exp_id, "test", [t["query_id"] for t in test], run_t)
        sub = submission_path(exp_id)
        write_submission(sub, [t["query_id"] for t in test], run_t["top_idx"], cat_ids)
        n = validate_submission(sub, [t["query_id"] for t in test], set(cat_ids))
        print(f"submission OK: {n:,} rows -> {sub}", flush=True)


if __name__ == "__main__":
    main()
