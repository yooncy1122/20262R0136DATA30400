"""Kaggle 제출 CSV 작성과 검증 (dummy baseline의 assert를 그대로 반영)."""
import csv

from .config import SUB_DIR, SUBMIT_K

STUDENT_ID = "2023150427"
FIELDNAMES = ["query_id"] + [f"item_id_{r}" for r in range(1, SUBMIT_K + 1)]


def submission_path(exp_id: str):
    """submissions/<실험ID>/<학번>_final.csv"""
    return SUB_DIR / exp_id / f"{STUDENT_ID}_final.csv"


def write_submission(path, qids, top_idx, cat_ids):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(FIELDNAMES)
        for q, row in zip(qids, top_idx):
            ids = []
            for j in row:                      # 중복 없이 상위 10개
                cid = cat_ids[int(j)]
                if cid not in ids:
                    ids.append(cid)
                if len(ids) == SUBMIT_K:
                    break
            assert len(ids) == SUBMIT_K, f"{q}: 후보가 10개 미만"
            w.writerow([q] + ids)


def validate_submission(path, test_qids, cat_id_set) -> int:
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert reader.fieldnames == FIELDNAMES, "컬럼 이름/순서 불일치"
    assert len(rows) == len(test_qids), "행 수 불일치"
    assert [r["query_id"] for r in rows] == list(test_qids), "query_id 순서 불일치"
    for r in rows:
        ids = [r[f"item_id_{k}"] for k in range(1, SUBMIT_K + 1)]
        assert len(set(ids)) == SUBMIT_K, f"{r['query_id']}: 중복 ID"
        assert all(i in cat_id_set for i in ids), f"{r['query_id']}: catalog에 없는 ID"
    return len(rows)
