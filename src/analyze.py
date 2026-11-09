"""사후 분석 표준 패키지.

출력 파일
- analysis.md / analysis.json : 지표, 손실 분해, paired 비교, 슬라이스, confuser, 자동 태그, case 목록.
  리뷰 원문은 넣지 않는다 (외부 LLM에 리뷰가 전달되지 않도록, 이 파일만 공유/분석에 사용).
- cases_local.md : case study용 리뷰 원문 포함 파일. 본인만 로컬에서 읽는다 (git 제외).
"""
import json
import re

import numpy as np
import pandas as pd

from .config import EXP_DIR, SEED
from .data import FIELDS, clean_text, load_all, load_splits, tokenize
from .evaluate import load_run, recall_table

UNIT_RE = re.compile(r"\d+(?:\.\d+)?\s?(?:inch|inches|in\b|\"|oz|ounce|qt|quart|cm|mm|ft|feet|lb|lbs|pcs|pc|pack|piece|pieces|ml|l\b|gallon|watt|w\b)")
BUCKETS = [("hit (1~10위)", 1, 10), ("near miss (11~50위)", 11, 50),
           ("mid miss (51~200위)", 51, 200), ("far miss (200위 밖)", 201, 10**9)]
TAGS = ["변형 상품", "경쟁 상품 우세", "메타데이터 부족", "lexical 신호 약함", "단서 희석", "기타"]


def _title_key(item):
    return item["store"].strip().lower() + "||" + " ".join(re.findall(r"[a-z0-9]+", item["title"].lower())[:6])


def _jacc(a, b):
    a, b = set(a), set(b)
    return len(a & b) / max(len(a | b), 1)


def _features(inst, gold_item, cat_tok_sets):
    reviews = [r["text"] for r in inst["reviews"]]
    concat = " ".join(reviews)
    q = set(tokenize(concat))
    gold = cat_tok_sets
    per = [set(tokenize(t)) for t in reviews]
    store = gold_item["store"].strip().lower()
    return {
        "concat_nw": len(concat.split()),
        "ov_gold": len(q & gold) / max(len(q), 1),
        "best_review_ov": max(len(p & gold) / max(len(p), 1) for p in per),
        "store_mentioned": len(store) > 2 and store in clean_text(concat),
        "has_num_unit": bool(UNIT_RE.search(concat.lower())),
        "q_tokens": q,
    }


def analyze(exp_id: str, base_id: str = None, split: str = "holdout", n_each: int = 2):
    catalog, train, _, _ = load_all()
    id2row = {c["item_id"]: i for i, c in enumerate(catalog)}
    by_qid = {t["query_id"]: t for t in train}
    run = load_run(exp_id, split)
    qids = [str(q) for q in run["qids"]]
    ranks = run["gold_rank"].astype(int)
    top1 = run["top_idx"][:, 0]

    # catalog 쪽 보조 정보
    keys = [_title_key(c) for c in catalog]
    key_cnt = pd.Series(keys).value_counts()
    doc_len = np.array([len(tokenize(" ".join(c[f] for f in FIELDS))) for c in catalog])

    rows = []
    for i, q in enumerate(qids):
        inst = by_qid[q]
        g = id2row[inst["item_id"]]
        gtoks = set(tokenize(" ".join(catalog[g][f] for f in FIELDS)))
        f = _features(inst, catalog[g], gtoks)
        t1 = int(top1[i])
        t1toks = set(tokenize(" ".join(catalog[t1][f2] for f2 in FIELDS)))
        rows.append({
            "query_id": q, "rank": int(ranks[i]), "gold_row": g, "top1_row": t1,
            "L1": inst["category_path"].split(" > ")[0],
            "concat_nw": f["concat_nw"], "ov_gold": f["ov_gold"], "best_review_ov": f["best_review_ov"],
            "ov_top1": len(f["q_tokens"] & t1toks) / max(len(f["q_tokens"]), 1),
            "store_mentioned": f["store_mentioned"], "has_num_unit": f["has_num_unit"],
            "in_variant_group": key_cnt[keys[g]] >= 2, "desc_empty": catalog[g]["description"].strip() == "",
            "gold_doc_len": int(doc_len[g]),
            "same_store_top1": t1 != g and catalog[t1]["store"].strip().lower() == catalog[g]["store"].strip().lower(),
            "title_jacc_top1": _jacc(re.findall(r"[a-z0-9]+", catalog[g]["title"].lower()),
                                      re.findall(r"[a-z0-9]+", catalog[t1]["title"].lower())),
        })
    df = pd.DataFrame(rows)
    df["hit10"] = df["rank"] <= 10
    df["len_q"] = pd.qcut(df["concat_nw"].rank(method="first"), 4, labels=["Q1 짧음", "Q2", "Q3", "Q4 김"])

    # 자동 태그 (실패 query만, 우선순위 순)
    def tag(r):
        if r.hit10:
            return None
        if r.same_store_top1 and r.title_jacc_top1 >= 0.5:
            return "변형 상품"
        if r.gold_doc_len < 40:
            return "메타데이터 부족"
        if r.ov_gold < 0.08:
            return "lexical 신호 약함"
        if r.best_review_ov >= 2.5 * max(r.ov_gold, 1e-9) and r.best_review_ov >= 0.3:
            return "단서 희석"
        if r.ov_top1 > r.ov_gold:
            return "경쟁 상품 우세"
        return "기타"
    df["tag"] = df.apply(tag, axis=1)

    res = {"exp_id": exp_id, "split": split, "metrics": recall_table(ranks)}
    res["buckets"] = {name: {"n": int(((df["rank"] >= lo) & (df["rank"] <= hi)).sum()),
                             "share": round(float(((df["rank"] >= lo) & (df["rank"] <= hi)).mean()), 4)}
                      for name, lo, hi in BUCKETS}

    if base_id and not (EXP_DIR / base_id / f"run_{split}.npz").exists():
        print(f"  [analyze] 기준 실험 {base_id}의 run 파일이 없어 paired 비교를 건너뜀")
        base_id = None
    if base_id:
        b = load_run(base_id, split)
        bmap = dict(zip([str(x) for x in b["qids"]], b["gold_rank"].astype(int)))
        df["base_rank"] = df["query_id"].map(bmap)
        df["win"] = (df["base_rank"] > 10) & df["hit10"]
        df["loss"] = (df["base_rank"] <= 10) & ~df["hit10"]
        res["paired"] = {"base": base_id, "win": int(df["win"].sum()), "loss": int(df["loss"].sum()),
                         "net": int(df["win"].sum() - df["loss"].sum())}

    def sl(col):
        g = df.groupby(col, observed=True)["hit10"].agg(["mean", "size"])
        return {str(k): {"R@10": round(float(v["mean"]), 3), "n": int(v["size"])} for k, v in g.iterrows()}
    res["slices"] = {c: sl(c) for c in ["L1", "len_q", "store_mentioned", "has_num_unit",
                                        "in_variant_group", "desc_empty"]}

    fail = df[~df["hit10"]]
    res["confuser"] = {
        "n_fail": int(len(fail)),
        "top1 같은 store 비율": round(float(fail["same_store_top1"].mean()), 3),
        "top1-정답 title 유사도 평균(Jaccard)": round(float(fail["title_jacc_top1"].mean()), 3),
        "리뷰-top1 overlap > 리뷰-정답 overlap 비율": round(float((fail["ov_top1"] > fail["ov_gold"]).mean()), 3),
        "실패 query의 리뷰-정답 overlap 평균": round(float(fail["ov_gold"].mean()), 3),
        "성공 query의 리뷰-정답 overlap 평균": round(float(df[df["hit10"]]["ov_gold"].mean()), 3),
    }
    res["tags"] = {t: int((df["tag"] == t).sum()) for t in TAGS}

    # case 샘플링 (seed 고정)
    rng = np.random.default_rng(SEED)
    def pick(mask, n=n_each):
        idx = np.flatnonzero(mask.to_numpy())
        return list(rng.choice(idx, size=min(n, len(idx)), replace=False)) if len(idx) else []
    groups = {"성공": pick(df["hit10"]),
              "near miss": pick((df["rank"] > 10) & (df["rank"] <= 50)),
              "far miss": pick(df["rank"] > 200)}
    if base_id:
        groups["새로 맞힘"] = pick(df["win"])
        groups["새로 틀림"] = pick(df["loss"])
    else:
        groups["mid miss"] = pick((df["rank"] > 50) & (df["rank"] <= 200))
    cases = []
    for gname, idxs in groups.items():
        for i in idxs:
            r = df.iloc[int(i)]
            cases.append({"group": gname, "query_id": r.query_id, "rank": int(r["rank"]),
                          "tag": r.tag, "gold_id": catalog[r.gold_row]["item_id"],
                          "gold_title": catalog[r.gold_row]["title"][:110], "gold_store": catalog[r.gold_row]["store"],
                          "top1_id": catalog[r.top1_row]["item_id"],
                          "top1_title": catalog[r.top1_row]["title"][:110], "top1_store": catalog[r.top1_row]["store"],
                          "ov_gold": round(float(r.ov_gold), 3), "ov_top1": round(float(r.ov_top1), 3)})
    res["cases"] = cases

    out = EXP_DIR / exp_id
    df.drop(columns=[]).to_csv(out / f"analysis_{split}_per_query.csv", index=False)
    with open(out / "analysis.json", "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2, default=str)
    _write_md(out / "analysis.md", res)
    _write_cases_local(out / "cases_local.md", cases, by_qid)
    return res


def _write_md(path, res):
    L = [f"# {res['exp_id']} 사후 분석 ({res['split']})", "", "## 지표", ""]
    L += [f"- {k}: {v}" for k, v in res["metrics"].items()]
    L += ["", "## 손실 분해", "", "| 구간 | 개수 | 비율 |", "| --- | --- | --- |"]
    L += [f"| {k} | {v['n']} | {v['share']:.1%} |" for k, v in res["buckets"].items()]
    if "paired" in res:
        p = res["paired"]
        L += ["", f"## Paired 비교 (기준: {p['base']})", "", f"win {p['win']} / loss {p['loss']} / net {p['net']:+d}"]
    L += ["", "## 슬라이스별 R@10", ""]
    for c, d in res["slices"].items():
        L += [f"### {c}", "", "| 값 | R@10 | n |", "| --- | --- | --- |"]
        L += [f"| {k} | {v['R@10']} | {v['n']} |" for k, v in d.items()] + [""]
    L += ["## Confuser", ""] + [f"- {k}: {v}" for k, v in res["confuser"].items()]
    L += ["", "## 자동 태그 (실패 query)", ""] + [f"- {k}: {v}" for k, v in res["tags"].items()]
    L += ["", "## Case 목록 (리뷰 원문은 cases_local.md)", "", "| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |",
          "| --- | --- | --- | --- | --- | --- |"]
    L += [f"| {c['group']} | {c['query_id']} | {c['rank']} | {c['tag'] or '-'} | {c['gold_title']} | {c['top1_title']} |"
          for c in res["cases"]]
    path.write_text("\n".join(L), encoding="utf-8")


def _write_cases_local(path, cases, by_qid):
    L = ["# Case study (로컬 전용: 리뷰 원문 포함, 외부 공유·커밋 금지)", ""]
    for c in cases:
        L += [f"## [{c['group']}] {c['query_id']} — 정답 순위 {c['rank']} — 자동 태그: {c['tag'] or '-'}", "",
              f"- 정답 {c['gold_id']} ({c['gold_store']}): {c['gold_title']}",
              f"- top-1 {c['top1_id']} ({c['top1_store']}): {c['top1_title']}", "", "리뷰:"]
        L += [f"{k + 1}. {r['text']}" for k, r in enumerate(by_qid[c['query_id']]['reviews'])]
        L += ["", "수동 태그: ", "결정적 단서 / 혼동 원인: ", ""]
    path.write_text("\n".join(L), encoding="utf-8")
