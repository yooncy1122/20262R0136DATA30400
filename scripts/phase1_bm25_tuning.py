"""Phase 1: BM25 튜닝 (E02 정제 → E03 k1·b → E04 필드 가중치 → E05 query tf).

- 설정은 tuning set(holdout이 아닌 train 중 fold5 == 0, 약 3,600개)에서 고른다.
- 각 단계에서 고른 설정은 holdout으로 따로 검증하고, 직전 단계와 paired 비교한다.
- 마지막 단계(E05)의 설정으로 test를 예측해 제출 파일을 만든다.
- 중간 결과를 experiments/phase1_state.json에 저장하므로, 중단되면 다시 실행해 이어서 진행한다.
"""
import hashlib
import itertools
import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.analyze import analyze
from src.bm25 import BM25
from src.config import DATA_ROOT, EXP_DIR, set_seed
from src.data import FIELDS, load_all, load_splits, make_tokenizer, query_text
from src.evaluate import recall_table, run_retrieval, save_run
from src.submission import submission_path, validate_submission, write_submission

STATE_PATH = EXP_DIR / "phase1_state.json"
TIME_BUDGET = float(sys.argv[1]) if len(sys.argv) > 1 else 1e9   # 초 단위. 넘으면 저장 후 종료


def load_state():
    return json.loads(STATE_PATH.read_text()) if STATE_PATH.exists() else {"results": {}, "holdout": {}}


def save_state(st):
    STATE_PATH.write_text(json.dumps(st, ensure_ascii=False, indent=1))


STAGES = {
    "E02_text_clean": "텍스트 정제",
    "E03_k1_b": "k1, b 튜닝",
    "E04_field_weight": "필드 가중치 (title, store 반복)",
    "E05_query_tf": "query 단어 빈도 처리",
    "E06_k1_b_ext": "k1, b 재튜닝 (범위 확장)",
}
MIN_GAIN = 0.005   # tuning set R@10이 현재 설정보다 0.5%p 이상 좋아야 채택 (작은 차이는 잡음으로 봄)


CACHE_DIR = DATA_ROOT / "cache"


def tok_cache(cfg_tok, catalog, insts):
    """토크나이저 설정별 catalog 필드 토큰 + query 토큰을 디스크에 캐싱한다."""
    key = json.dumps(cfg_tok, sort_keys=True)
    path = CACHE_DIR / f"tok_{hashlib.md5(key.encode()).hexdigest()[:10]}.pkl"
    if path.exists():
        with open(path, "rb") as f:
            return pickle.load(f)
    tok = make_tokenizer(**cfg_tok)
    data = {"fields": {f: [tok(c[f]) for c in catalog] for f in FIELDS},
            "queries": {x["query_id"]: tok(query_text(x)) for x in insts}}
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as f:
        pickle.dump(data, f, protocol=pickle.HIGHEST_PROTOCOL)
    return data


def build(tc, cfg, n):
    ft = tc["fields"]
    docs = [ft["title"][i] * cfg["w_title"] + ft["store"][i] * cfg["w_store"]
            + ft["features"][i] + ft["description"][i] for i in range(n)]
    return BM25(docs, k1=cfg["k1"], b=cfg["b"])


def evaluate(cfg, index, insts, gold, qtoks):
    return run_retrieval(lambda x: index.score(qtoks[x["query_id"]], qtf_mode=cfg["qtf"]), insts,
                         gold_rows=gold, log_every=0 if gold is not None else 5000)


def main():
    set_seed()
    catalog, train, test, _ = load_all()
    cat_ids = [c["item_id"] for c in catalog]
    id2row = {c: i for i, c in enumerate(cat_ids)}
    sp = load_splits().set_index("query_id")
    tune = [t for t in train if not sp.at[t["query_id"], "holdout"] and sp.at[t["query_id"], "fold5"] == 0]
    hold = [t for t in train if sp.at[t["query_id"], "holdout"]]
    g_tune = [id2row[t["item_id"]] for t in tune]
    g_hold = [id2row[t["item_id"]] for t in hold]
    print(f"tuning set {len(tune):,} / holdout {len(hold):,}", flush=True)

    best = {"tok": {"stop": True, "stem": False, "join_units": False},
            "k1": 1.2, "b": 0.75, "w_title": 1, "w_store": 1, "qtf": "raw"}   # = E01
    prev_exp, prev_rank = "E01_bm25", None

    grids = {
        "E02_text_clean": [{"tok": {"stop": s, "stem": st, "join_units": j}}
                           for s, st, j in [(True, False, False), (False, False, False), (True, True, False),
                                            (True, False, True), (True, True, True)]],
        "E03_k1_b": [{"k1": k1, "b": b} for k1, b in itertools.product([0.6, 0.9, 1.2, 1.5, 2.0], [0.4, 0.6, 0.75, 0.9])],
        "E04_field_weight": [{"w_title": wt, "w_store": ws} for wt, ws in itertools.product([1, 2, 3], [1, 2, 3])],
        "E05_query_tf": [{"qtf": q} for q in ["raw", "log", "binary"]],
        "E06_k1_b_ext": [{"k1": k1, "b": b} for k1, b in itertools.product([1.5, 2.0, 2.5, 3.0, 4.0], [0.8, 0.9, 1.0])]
                        + [{"k1": k1, "b": b} for k1, b in itertools.product([5.0, 6.0, 8.0], [0.9, 1.0])],
    }

    st, T0 = load_state(), time.time()
    summary = []
    for exp_id, grid in grids.items():
        t0 = time.time()
        rows = []
        for change in grid:
            cfg = {**best, **change}
            key = exp_id + "|" + json.dumps(cfg, sort_keys=True)
            if key not in st["results"]:
                if time.time() - T0 > TIME_BUDGET:
                    save_state(st); print("PAUSED (time budget) - rerun to continue", flush=True); sys.exit(3)
                tc = tok_cache(cfg["tok"], catalog, tune + hold)
                idx = build(tc, cfg, len(catalog))
                m = recall_table(evaluate(cfg, idx, tune, g_tune, tc["queries"])["gold_rank"])
                st["results"][key] = {k: m[k] for k in ["R@10", "R@100", "R@200", "MRR"]}
                save_state(st)
                print(f"  [{exp_id}] {change} -> R@10 {m['R@10']:.4f} R@200 {m['R@200']:.4f}", flush=True)
            rows.append({"change": change, **st["results"][key]})
        cur = next(r for r in rows if {**best, **r["change"]} == best)        # 현재 설정 (grid에 항상 포함)
        top = max(rows, key=lambda r: (r["R@10"], r["MRR"]))
        if top["R@10"] - cur["R@10"] < MIN_GAIN:
            top = cur
        best = {**best, **top["change"]}

        # holdout 검증 + 직전 단계와 paired 비교
        if (exp_id in st["holdout"] and st["holdout"][exp_id].get("config") == best
                and (EXP_DIR / exp_id / "run_holdout.npz").exists()):
            m = st["holdout"][exp_id]
            r = np.load(EXP_DIR / exp_id / "run_holdout.npz")["gold_rank"]
        else:
            if time.time() - T0 > TIME_BUDGET:
                save_state(st); print("PAUSED (time budget) - rerun to continue", flush=True); sys.exit(3)
            tc = tok_cache(best["tok"], catalog, tune + hold)
            idx = build(tc, best, len(catalog))
            run = evaluate(best, idx, hold, g_hold, tc["queries"])
            m = save_run(exp_id, "holdout", [t["query_id"] for t in hold], run, extra={"config": best})
            st["holdout"][exp_id] = m
            save_state(st)
            r = run["gold_rank"]
        if prev_rank is None:
            prev_rank = np.load(EXP_DIR / prev_exp / "run_holdout.npz")["gold_rank"]
        win, loss = int(((prev_rank > 10) & (r <= 10)).sum()), int(((prev_rank <= 10) & (r > 10)).sum())
        rec = {"exp_id": exp_id, "desc": STAGES[exp_id], "chosen": top["change"], "config": best,
               "tuning_table": rows, "holdout": m, "vs_prev": {"base": prev_exp, "win": win, "loss": loss}}
        with open(EXP_DIR / exp_id / "tuning.json", "w", encoding="utf-8") as f:
            json.dump(rec, f, ensure_ascii=False, indent=2)
        summary.append({k: rec[k] for k in ["exp_id", "chosen"]} | {"tune_R@10": top["R@10"],
                        "hold_R@10": m["R@10"], "hold_R@200": m["R@200"], "win": win, "loss": loss})
        print(f"[{exp_id}] chosen {top['change']} | holdout R@10 {m['R@10']:.4f} R@200 {m['R@200']:.4f} "
              f"| vs {prev_exp}: win {win} loss {loss} ({time.time() - t0:.0f}s)", flush=True)
        prev_exp, prev_rank = exp_id, r

    # 최종 설정으로 test 예측
    if time.time() - T0 > TIME_BUDGET * 0.4:
        save_state(st); print("PAUSED before test - rerun to continue", flush=True); sys.exit(3)
    tc = tok_cache(best["tok"], catalog, tune + hold)
    idx = build(tc, best, len(catalog))
    tok = make_tokenizer(**best["tok"])
    run_t = evaluate(best, idx, test, None, {x["query_id"]: tok(query_text(x)) for x in test})
    save_run(prev_exp, "test", [t["query_id"] for t in test], run_t)
    sub = submission_path(prev_exp)
    write_submission(sub, [t["query_id"] for t in test], run_t["top_idx"], cat_ids)
    n = validate_submission(sub, [t["query_id"] for t in test], set(cat_ids))
    print(f"submission OK: {n:,} rows -> {sub}", flush=True)
    analyze(prev_exp, base_id="E01_bm25", split="holdout")
    with open(EXP_DIR / "phase1_summary.json", "w", encoding="utf-8") as f:
        json.dump({"final_config": best, "stages": summary}, f, ensure_ascii=False, indent=2)
    print("FINAL", json.dumps(best), flush=True)


if __name__ == "__main__":
    main()
