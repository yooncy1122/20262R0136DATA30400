"""E01: BM25 baseline (전체 필드, 리뷰 5개 concat, k1=1.2, b=0.75).

1) holdout 1,995개로 검증 (검색 대상 = catalog 50,000개 전체)
2) test 19,858개 예측 → Kaggle 제출 CSV 작성·검증
3) holdout 사후 분석
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.analyze import analyze
from src.bm25 import BM25
from src.config import set_seed
from src.data import FIELDS, doc_text, load_all, load_splits, query_text, tokenize
from src.evaluate import run_retrieval, save_run
from src.submission import submission_path, validate_submission, write_submission

EXP_ID = "E01_bm25"
K1, B = 1.2, 0.75


def main():
    set_seed()
    catalog, train, test, _ = load_all()
    cat_ids = [c["item_id"] for c in catalog]
    id2row = {c: i for i, c in enumerate(cat_ids)}

    t0 = time.time()
    index = BM25([tokenize(doc_text(c, FIELDS)) for c in catalog], k1=K1, b=B)
    print(f"index built: {time.time() - t0:.1f}s, vocab={len(index.vocab):,}")
    score = lambda inst: index.score(tokenize(query_text(inst)))

    # 1) holdout
    sp = load_splits()
    hold_q = set(sp.loc[sp["holdout"], "query_id"])
    hold = [t for t in train if t["query_id"] in hold_q]
    run = run_retrieval(score, hold, gold_rows=[id2row[t["item_id"]] for t in hold])
    m = save_run(EXP_ID, "holdout", [t["query_id"] for t in hold], run,
                 extra={"k1": K1, "b": B, "fields": FIELDS, "query": "concat"})
    print("holdout:", json.dumps(m, ensure_ascii=False))

    # 2) test
    run_t = run_retrieval(score, test)
    save_run(EXP_ID, "test", [t["query_id"] for t in test], run_t)
    sub = submission_path(EXP_ID)
    write_submission(sub, [t["query_id"] for t in test], run_t["top_idx"], cat_ids)
    n = validate_submission(sub, [t["query_id"] for t in test], set(cat_ids))
    print(f"submission OK: {n:,} rows -> {sub}")

    # 3) 사후 분석
    res = analyze(EXP_ID, split="holdout")
    print("analysis done:", {k: res[k] for k in ["buckets", "tags"]})


if __name__ == "__main__":
    main()
