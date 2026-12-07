"""P0 감사 (텍스트 출력 없음): split·ID 정합성, 저장된 run 재평가, CE 점수 캐시 정렬, 제출 파일 검증, 입력 길이 통계.

출력은 집계 수치와 불투명 ID 개수만 남긴다. 리뷰 원문/상품 원문은 출력·저장하지 않는다.
  python scripts/audit_p0.py   -> experiments/audit_20261207/p0_audit.json
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.config import EXP_DIR
from src.data import FIELDS, load_all, load_splits
from src.dense import doc_texts, norm_space
from src.evaluate import load_run
from src.rerank_utils import rerank_run
from src.submission import submission_path, validate_submission

OUT = EXP_DIR / "audit_20261207"
RUNS = ["E06_k1_b_ext", "E13b_hn_e13a", "E13d_s7", "E13d_s13", "E14_fusion", "E30a_ce_e13b", "E31_ce_review",
        "E15_fusion", "E15_rerank", "E15g_length_gate", "E16_fusion", "E16_rerank"]


def pct(x):
    return {k: float(np.percentile(x, k)) for k in (50, 90, 99)}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    catalog, train, test, _ = load_all()
    cat_ids = [c["item_id"] for c in catalog]
    id2row = {c: i for i, c in enumerate(cat_ids)}
    rep = {}

    # 1) ID·split 정합성
    sp = load_splits().set_index("query_id")
    hold_ids = set(sp.index[sp["holdout"].astype(bool)])
    gold_items = [t["item_id"] for t in train]
    rep["ids"] = {
        "catalog_unique": len(set(cat_ids)) == len(cat_ids),
        "train_gold_unique": len(set(gold_items)) == len(gold_items),
        "train_gold_in_catalog": all(g in id2row for g in gold_items),
        "train_test_qid_overlap": len({t["query_id"] for t in train} & {t["query_id"] for t in test}),
        "n_holdout": len(hold_ids), "n_train_non_holdout": len(train) - len(hold_ids),
        "split_covers_train": set(sp.index) == {t["query_id"] for t in train},
        "dup_review_text_within_query": int(sum(len({r["text"] for r in t["reviews"]}) < 5 for t in train + test)),
    }
    # 같은 리뷰 텍스트가 서로 다른 query에 나오는지 (집계만)
    cnt = Counter(norm_space(r["text"]) for t in train + test for r in t["reviews"])
    rep["ids"]["review_texts_shared_across_queries"] = int(sum(1 for v in cnt.values() if v > 1))
    # 리프 층화 확인: holdout 비율의 리프별 분포
    by = {t["query_id"]: t for t in train}
    leaf = Counter(t["category_path"] for t in train)
    leaf_h = Counter(by[q]["category_path"] for q in hold_ids)
    ratios = [leaf_h[l] / leaf[l] for l in leaf if leaf[l] >= 20]
    rep["ids"]["holdout_ratio_per_leaf(>=20)"] = pct(np.array(ratios)) | {"min": min(ratios), "max": max(ratios)}
    # hard negative 파일: holdout query가 없는지, 정답이 없는지 (로컬에 있는 파일만)
    hn = {}
    for f in sorted((Path("data/cache/hardneg")).glob("*.npz")):
        z = np.load(f)
        q, neg = z["qids"], z["neg_rows"]
        g = np.array([id2row[by[str(x)]["item_id"]] for x in q])
        hn[f.stem] = {"n": int(len(q)), "holdout_in_file": int(len(set(map(str, q)) & hold_ids)),
                      "gold_in_negatives": int((neg == g[:, None]).any(1).sum()), "K": int(neg.shape[1])}
    rep["hardneg_local"] = hn

    # 2) 저장된 holdout run 재평가: 저장된 gold_rank vs top_idx에서 다시 계산한 순위, metrics json과 비교
    q0, runs = None, {}
    rep["runs"] = {}
    for e in RUNS:
        p = EXP_DIR / e / "run_holdout.npz"
        if not p.exists():
            rep["runs"][e] = "missing (pull 필요하거나 AWS 전용)"
            continue
        r = load_run(e, "holdout"); runs[e] = r
        qids = [str(x) for x in r["qids"]]
        q0 = q0 or qids
        g = np.array([id2row[by[q]["item_id"]] for q in qids])
        hit = r["top_idx"] == g[:, None]
        rec = np.where(hit.any(1), hit.argmax(1) + 1, 10**6)
        stored = r["gold_rank"]
        inside = stored <= r["top_idx"].shape[1]
        m = json.load(open(EXP_DIR / e / "metrics_holdout.json")) if (EXP_DIR / e / "metrics_holdout.json").exists() else {}
        dup = int(sum(len(set(row[:10])) < 10 for row in r["top_idx"]))
        rep["runs"][e] = {
            "n": len(qids), "same_qid_order_as_first": qids == q0, "qids_are_holdout": set(qids) == hold_ids,
            "R@10_recomputed": float((rec <= 10).mean()), "R@10_metrics_json": m.get("R@10"),
            "stored_vs_recomputed_rank_mismatch_in_top": int((stored[inside] != rec[inside]).sum()),
            "rows_with_dup_in_top10": dup, "top_k_saved": int(r["top_idx"].shape[1]),
        }

    # 3) CE 점수 캐시 정렬: 저장된 ce로 최종 run이 그대로 재현되는가
    ce_chk = {}
    for rr, cand, lam_src in [("E31_ce_review", "E14_fusion", ("history", "final")), ("E15_rerank", "E15_fusion", ("final",)),
                              ("E16_rerank", "E16_fusion", ("final",))]:
        f = EXP_DIR / rr / "ce_holdout.npy"
        if not f.exists() or cand not in runs or rr not in runs:
            ce_chk[rr] = "missing"; continue
        ce = np.load(f).astype(np.float32)
        meta = json.load(open(EXP_DIR / rr / ("history.json" if lam_src[0] == "history" else "final.json")))
        lam = meta["final"]["lam"] if lam_src[0] == "history" else meta["lam"]
        F = runs[cand]
        qids = [str(x) for x in F["qids"]]
        g = np.array([id2row[by[q]["item_id"]] for q in qids])
        out = rerank_run(F["top_idx"], F["top_scores"], ce, lam, g)
        ce_chk[rr] = {"shape": list(ce.shape), "finite": bool(np.isfinite(ce).all()), "lam": lam,
                      "reproduced_R@10": float((out["gold_rank"] <= 10).mean()),
                      "saved_R@10": float((runs[rr]["gold_rank"] <= 10).mean()),
                      "top10_identical_rows": float((out["top_idx"][:, :10] == runs[rr]["top_idx"][:, :10]).all(1).mean())}
        t = EXP_DIR / rr / "ce_test.npy"
        if t.exists():
            ct = np.load(t)
            ce_chk[rr]["test_shape"] = list(ct.shape); ce_chk[rr]["test_finite"] = bool(np.isfinite(ct).all())
    rep["ce_cache"] = ce_chk

    # 4) 로컬 제출 파일 검증
    subs = {}
    for e in ["E01_bm25", "E06_k1_b_ext", "E31_ce_review", "E15_rerank", "E15g_length_gate", "E16_rerank"]:
        p = submission_path(e)
        if not p.exists():
            subs[e] = "missing"; continue
        try:
            subs[e] = {"rows": validate_submission(p, [t["query_id"] for t in test], set(cat_ids)), "valid": True}
        except AssertionError as ex:
            subs[e] = {"valid": False, "error": str(ex)[:80]}
    rep["submissions_local"] = subs

    # 5) 입력 길이 (단어 기준. 토큰 수는 tokenizer가 필요해 AWS에서 측정)
    def words(s):
        return len(s.split())
    qw = np.array([words(" ".join(norm_space(r["text"]) for r in t["reviews"])) for t in train + test])
    rw = np.array([words(norm_space(r["text"])) for t in train + test for r in t["reviews"]])
    D = doc_texts(catalog)
    dw = np.array([words(d) for d in D])
    fw = {f: np.array([words(norm_space(c[f])) for c in catalog]) for f in FIELDS}
    head = fw["title"] + fw["store"] + fw["features"]
    rep["lengths_words"] = {
        "query_concat": pct(qw) | {"share_gt_380": float((qw > 380).mean())},
        "single_review": pct(rw) | {"share_gt_240": float((rw > 240).mean())},
        "product_doc": pct(dw) | {"share_gt_120": float((dw > 120).mean())},
        "fields": {f: pct(v) | {"empty_share": float((v == 0).mean())} for f, v in fw.items()},
        "share_desc_never_seen_at_120w": float(((head >= 120) & (fw["description"] > 0)).mean()),
        "share_features_cut_at_120w": float(((fw["title"] + fw["store"] < 120) & (head > 120)).mean()),
    }
    json.dump(rep, open(OUT / "p0_audit.json", "w"), ensure_ascii=False, indent=2)
    print(json.dumps(rep, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
