"""길이에 따라 골라 쓰기 (E15g): 리뷰 묶음이 길면(잘리는 구간) A 실험, 짧으면 B 실험의 순위를 쓴다.

근거 (E15 사후 분석): 리뷰별 query(E15)의 이득은 380단어 초과(약 512토큰 초과로 잘리는 구간)에 집중되고,
짧은 리뷰 묶음에서는 E31이 약간 나았다. 380단어는 E31 분석 때부터 써 온 기준이다 (holdout에 맞춰 새로 고른 값 아님).

  python scripts/length_gate.py            # holdout 평가 + test 제출 파일 (두 실험의 제출 CSV를 줄 단위로 합침)
GPU 불필요. test는 submissions/<실험>/<학번>_final.csv 두 개가 있어야 한다.
"""
import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.config import EXP_DIR
from src.data import load_all
from src.dense import norm_space
from src.evaluate import load_run, save_run
from src.stats import paired_bootstrap
from src.submission import submission_path, validate_submission


def n_words(inst):
    return len(" ".join(norm_space(r["text"]) for r in inst["reviews"]).split())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--long", default="E15_rerank", help="긴 리뷰 묶음에 쓸 실험")
    ap.add_argument("--short", default="E31_ce_review", help="짧은 리뷰 묶음에 쓸 실험")
    ap.add_argument("--words", type=int, default=380)
    ap.add_argument("--exp", default="E15g_length_gate")
    a = ap.parse_args()
    catalog, train, test, _ = load_all()

    # holdout
    L, S = load_run(a.long, "holdout"), load_run(a.short, "holdout")
    assert (L["qids"] == S["qids"]).all()
    by = {t["query_id"]: t for t in train}
    is_long = np.array([n_words(by[str(q)]) > a.words for q in L["qids"]])
    run = {k: np.where(is_long[:, None] if L[k].ndim == 2 else is_long, L[k], S[k])
           for k in ["top_idx", "top_scores", "gold_rank"]}
    res = {"long": a.long, "short": a.short, "words": a.words, "share_long": float(is_long.mean()),
           "vs_" + a.long: paired_bootstrap(run["gold_rank"], L["gold_rank"]),
           "vs_" + a.short: paired_bootstrap(run["gold_rank"], S["gold_rank"])}
    m = save_run(a.exp, "holdout", L["qids"], run, extra=res)
    print(f"holdout: 긴 리뷰 {is_long.mean():.1%} | R@10 {m['R@10']:.4f}")
    for k in ["vs_" + a.long, "vs_" + a.short]:
        pb = res[k]
        print(f"  {k}: {pb['diff']*100:+.2f}%p [{pb['ci_lo']*100:+.2f}, {pb['ci_hi']*100:+.2f}], win {pb['win']} / loss {pb['loss']}")

    # test: 두 제출 파일을 줄 단위로 합친다
    fl, fs = submission_path(a.long), submission_path(a.short)
    if not (fl.exists() and fs.exists()):
        print("test 제출 파일이 없어 test는 생략:", fl, fs)
        return
    rl, rs = list(csv.reader(open(fl, encoding="utf-8"))), list(csv.reader(open(fs, encoding="utf-8")))
    assert rl[0] == rs[0] and [r[0] for r in rl] == [r[0] for r in rs]
    tby = {t["query_id"]: t for t in test}
    out_rows, n_long, n_diff = [rl[0]], 0, 0
    for x, y in zip(rl[1:], rs[1:]):
        lg = n_words(tby[x[0]]) > a.words
        n_long += lg
        n_diff += set(x[1:]) != set(y[1:])
        out_rows.append(x if lg else y)
    out = submission_path(a.exp)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(out_rows)
    n = validate_submission(out, [t["query_id"] for t in test], {c["item_id"] for c in catalog})
    print(f"test: 긴 리뷰 {n_long / n:.1%} ({n_long:,}개는 {a.long}, 나머지는 {a.short}) | 두 파일의 상위 10개 구성이 다른 행 {n_diff / n:.1%}")
    print(f"submission OK: {n:,} rows -> {out}")
    json.dump({**res, "test_share_long": n_long / n}, open(EXP_DIR / a.exp / "gate.json", "w"), ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
