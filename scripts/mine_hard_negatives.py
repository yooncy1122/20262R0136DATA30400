"""Hard negative 후보 만들기: 학습 query(holdout 제외)마다 정답이 아닌 상위 K개 상품.

  --source bm25  : Phase 1 최종 BM25 설정(experiments/phase1_summary.json)으로 검색 (CPU)
  --source dense : fine-tuning한 bi-encoder checkpoint로 검색 (GPU 권장)
출력: data/cache/hardneg/<name>.npz  (qids, neg_rows[n, K] 순위순, gold_rank[n])
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.config import DATA_ROOT, EXP_DIR, set_seed
from src.data import FIELDS, load_all, load_splits, make_tokenizer, query_text
from src.evaluate import topk_from_scores

OUT_DIR = DATA_ROOT / "cache" / "hardneg"


def mine_bm25(catalog, tr, K):
    from src.bm25 import BM25
    cfg = json.loads((EXP_DIR / "phase1_summary.json").read_text())["final_config"]
    tok = make_tokenizer(**cfg["tok"])
    ft = {f: [tok(c[f]) for c in catalog] for f in FIELDS}
    docs = [ft["title"][i] * cfg["w_title"] + ft["store"][i] * cfg["w_store"]
            + ft["features"][i] + ft["description"][i] for i in range(len(catalog))]
    del ft
    index = BM25(docs, k1=cfg["k1"], b=cfg["b"])
    del docs
    t0 = time.time()
    for i, t in enumerate(tr):
        s = index.score(tok(query_text(t)), qtf_mode=cfg["qtf"])
        yield i, s
        if (i + 1) % 3000 == 0:
            print(f"  {i + 1:,}/{len(tr):,} ({time.time() - t0:.0f}s)", flush=True)


def mine_dense(catalog, tr, a):
    import torch
    from transformers import AutoTokenizer
    from src.biencoder import BiEncoder, encode, pick_device
    from src.dense import doc_texts, norm_space
    device = pick_device()
    amp = torch.bfloat16 if device == "cuda" else None
    tok = AutoTokenizer.from_pretrained(a.model)
    model = BiEncoder(a.model).to(device)
    model.load_state_dict(torch.load(a.ckpt, map_location=device))
    D = encode(model, tok, doc_texts(catalog), a.d_len, 256, device, amp)
    Q = encode(model, tok, [" ".join(norm_space(r["text"]) for r in t["reviews"]) for t in tr], a.q_len, 256, device, amp)
    for i in range(len(tr)):
        yield i, Q[i] @ D.T


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", choices=["bm25", "dense"], required=True)
    ap.add_argument("--name", required=True, help="출력 이름 (예: bm25_e06, dense_e11a)")
    ap.add_argument("--K", type=int, default=100)
    ap.add_argument("--ckpt", help="dense: best.pt 경로")
    ap.add_argument("--model", default="facebook/contriever-msmarco")
    ap.add_argument("--q_len", type=int, default=256, help="dense: checkpoint 학습 때와 같은 리뷰 입력 길이")
    ap.add_argument("--d_len", type=int, default=256, help="dense: checkpoint 학습 때와 같은 상품 입력 길이")
    ap.add_argument("--from_exp", default="", help="dense: experiments/<exp>/history.json에서 q_len/d_len을 읽는다")
    a = ap.parse_args()
    if a.from_exp:
        cfg = json.loads((EXP_DIR / a.from_exp / "history.json").read_text())["config"]
        a.q_len, a.d_len, a.model = cfg["q_len"], cfg["d_len"], cfg["model"]
        print(f"mining with {a.from_exp}: q_len={a.q_len} d_len={a.d_len}", flush=True)
    set_seed()
    catalog, train, _, _ = load_all()
    id2row = {c["item_id"]: i for i, c in enumerate(catalog)}
    sp = load_splits().set_index("query_id")
    tr = [t for t in train if not sp.at[t["query_id"], "holdout"]]   # holdout은 절대 쓰지 않음
    gold = np.array([id2row[t["item_id"]] for t in tr])
    neg = np.zeros((len(tr), a.K), dtype=np.int32)
    grank = np.zeros(len(tr), dtype=np.int32)
    gen = mine_bm25(catalog, tr, a.K) if a.source == "bm25" else mine_dense(catalog, tr, a)
    for i, s in gen:
        top, _ = topk_from_scores(s, a.K + 1)
        top = top[top != gold[i]][: a.K]
        neg[i] = top
        grank[i] = int((s > s[gold[i]]).sum()) + 1
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / f"{a.name}.npz"
    np.savez_compressed(out, qids=np.array([t["query_id"] for t in tr]), neg_rows=neg, gold_rank=grank)
    print(f"saved {out} | train queries {len(tr):,} | gold rank p50 {np.median(grank):.0f} "
          f"| gold in top-10 {np.mean(grank <= 10):.3f}", flush=True)


if __name__ == "__main__":
    main()
