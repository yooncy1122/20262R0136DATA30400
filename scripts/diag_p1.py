"""P1 병목 진단 (텍스트 출력 없음): 후보 단계와 reranker 단계에서 정답이 어디서 빠지는지.

  python scripts/diag_p1.py --cand E15_fusion --final E15_rerank --ce E15_rerank [--compare E31_ce_review]
  -> experiments/audit_20261207/p1_<final>.json
ce: <ce 폴더>/ce_holdout.npy (cand 상위 K개 순서의 reranker 점수)
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.config import EXP_DIR
from src.data import FIELDS, load_all
from src.dense import norm_space
from src.evaluate import load_run
from src.stats import paired_bootstrap

OUT = EXP_DIR / "audit_20261207"
BUCKETS = [(1, 10), (11, 20), (21, 30), (31, 50), (51, 100), (101, 200), (201, 10**7)]


def r(x, k):
    return float((x <= k).mean())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cand", required=True)
    ap.add_argument("--final", required=True)
    ap.add_argument("--ce", required=True)
    ap.add_argument("--compare", default="")
    a = ap.parse_args()
    catalog, train, _, _ = load_all()
    id2row = {c["item_id"]: i for i, c in enumerate(catalog)}
    by = {t["query_id"]: t for t in train}
    F, R = load_run(a.cand, "holdout"), load_run(a.final, "holdout")
    assert (F["qids"] == R["qids"]).all()
    qids = [str(q) for q in F["qids"]]
    g = np.array([id2row[by[q]["item_id"]] for q in qids])
    fr, rr = F["gold_rank"], R["gold_rank"]
    ce = np.load(EXP_DIR / a.ce / "ce_holdout.npy").astype(np.float32)
    K = ce.shape[1]
    rep = {"cand": a.cand, "final": a.final, "K": K, "n": len(qids)}

    rep["cand_recall"] = {f"R@{k}": r(fr, k) for k in (10, 20, 30, 50, 100, 200)}
    rep["final_R@10"] = r(rr, 10)
    # reranker 단독: 후보 상위 K개 안에서 ce만으로 정렬했을 때 정답 순위
    in_k = fr <= K
    ce_rank = np.full(len(qids), 10**6)
    for i in np.flatnonzero(in_k):
        j = int(fr[i]) - 1
        ce_rank[i] = int((ce[i] > ce[i, j]).sum()) + 1
    rep["ce_only_R@10_within_topK"] = r(ce_rank, 10)
    rep["fusion_only_R@10"] = r(fr, 10)

    rows = []
    for lo, hi in BUCKETS:
        m = (fr >= lo) & (fr <= hi)
        rows.append({"bucket": f"{lo}-{hi if hi < 10**7 else 'out'}", "n": int(m.sum()), "share": float(m.mean()),
                     "final_in_top10": float((rr[m] <= 10).mean()) if m.any() else None,
                     "ce_only_in_top10": float((ce_rank[m] <= 10).mean()) if m.any() and hi <= K else None})
    rep["by_fusion_rank_bucket"] = rows
    top = fr <= 10
    rep["rescue_demotion"] = {
        "demoted_out_of_top10": int((top & (rr > 10)).sum()),
        "rescued_into_top10_from_11_K": int(((fr > 10) & (fr <= K) & (rr <= 10)).sum()),
        "net": int((rr <= 10).sum() - (fr <= 10).sum()),
    }
    # 최종 실패 구성
    miss = rr > 10
    rep["final_miss_composition"] = {"miss": float(miss.mean()),
                                     "gold_outside_topK": float((miss & (fr > K)).mean()),
                                     "gold_in_11_K_not_rescued": float((miss & (fr > 10) & (fr <= K)).mean()),
                                     "gold_in_top10_demoted": float((miss & (fr <= 10)).mean())}

    # 길이·메타데이터 구간별 (단어 기준)
    qw = np.array([len(" ".join(norm_space(x["text"]) for x in by[q]["reviews"]).split()) for q in qids])
    item = [catalog[i] for i in g]
    dw = np.array([sum(len(norm_space(c[f]).split()) for f in FIELDS) for c in item])
    desc_empty = np.array([not c["description"].strip() for c in item])
    def sl(m):
        return {"n": int(m.sum()), "cand_R@50": r(fr[m], 50), "final_R@10": r(rr[m], 10),
                "ce_only_R@10": r(ce_rank[m], 10)}
    rep["slices"] = {"query_le_380w": sl(qw <= 380), "query_gt_380w": sl(qw > 380),
                     "gold_doc_le_120w": sl(dw <= 120), "gold_doc_gt_120w": sl(dw > 120),
                     "gold_desc_empty": sl(desc_empty), "gold_desc_present": sl(~desc_empty)}
    if a.compare:
        C = load_run(a.compare, "holdout")
        assert (C["qids"] == F["qids"]).all()
        rep["vs_" + a.compare] = paired_bootstrap(rr, C["gold_rank"])
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump(rep, open(OUT / f"p1_{a.final}.json", "w"), ensure_ascii=False, indent=2)
    print(json.dumps(rep, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
