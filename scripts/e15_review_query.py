"""E15 1단계 확인 실험: bi-encoder에 리뷰를 하나씩 넣어 후보 검색 (학습 없음).

  holdout: python scripts/e15_review_query.py --split holdout
           -> 변형(concat/mean/max/mix)마다 bi-encoder 3개 + BM25를 합쳐 비교, 최선 변형으로 E15_fusion 저장
  test   : python scripts/e15_review_query.py --split test
           -> holdout에서 고른 변형으로 test 후보(E15_fusion) 저장
기존 체크포인트(E13b_hn_e13a, E13d_s7, E13d_s13)와 상품 벡터(catalog_emb.npy)를 그대로 쓴다.
E16: --models E16_s42,E16_s7,E16_s13 --out E16_fusion --base E15_fusion (상품 벡터가 없으면 새로 계산해 저장)
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import torch
from transformers import AutoTokenizer

from src.biencoder import BiEncoder, encode
from src.config import EXP_DIR, set_seed
from src.data import load_all, load_splits
from src.dense import catalog_fingerprint, doc_texts, norm_space
from src.evaluate import load_run, save_run
from src.fusion import fuse
from src.review_query import VARIANTS, r10, run_variant, select_variant

ORIGINAL_CATALOG_FP = "21b9f9cae53b7abb"
from src.stats import paired_bootstrap

MODELS = ["E13b_hn_e13a", "E13d_s7", "E13d_s13"]
BM25 = "E06_k1_b_ext"


def args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", choices=["holdout", "test", "train"], required=True)
    ap.add_argument("--models", default=",".join(MODELS))
    ap.add_argument("--variants", default=",".join(VARIANTS))
    ap.add_argument("--r_len", type=int, default=512, help="리뷰 1개의 최대 토큰")
    ap.add_argument("--bs", type=int, default=256)
    ap.add_argument("--ckpt_dir", default=os.environ.get("CKPT_DIR", "checkpoints"))
    ap.add_argument("--out", default="E15_fusion", help="저장할 실험 이름 (E16: E16_fusion)")
    ap.add_argument("--base", default="E14_fusion", help="holdout에서 비교할 기존 1단계 (E16: E15_fusion)")
    return ap.parse_args()


def main():
    a = args()
    set_seed()   # 명세서의 seed 고정 (random, numpy, torch)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    amp = torch.bfloat16 if device == "cuda" and torch.cuda.is_bf16_supported() else None
    catalog, train, test, _ = load_all()
    id2row = {c["item_id"]: i for i, c in enumerate(catalog)}
    OUT = a.out
    out = EXP_DIR / OUT
    out.mkdir(parents=True, exist_ok=True)

    base = load_run(BM25, a.split)                      # query 순서는 BM25 run(=E14와 같은 순서)을 따른다
    qids = [str(q) for q in base["qids"]]
    by = {t["query_id"]: t for t in (test if a.split == "test" else train)}
    insts = [by[q] for q in qids]
    gold = np.array([id2row[t["item_id"]] for t in insts]) if a.split != "test" else None
    if a.split != "holdout":   # test / train(R1 오답 pool용): holdout에서 고른 변형을 그대로 쓴다
        variants = [json.load(open(out / "summary.json"))["best"]]
        print(f"{a.split}: holdout에서 고른 변형 =", variants[0], flush=True)
    else:
        variants = a.variants.split(",")

    concat = [" ".join(norm_space(r["text"]) for r in t["reviews"]) for t in insts]
    flat = [norm_space(r["text"]) for t in insts for r in t["reviews"]]
    runs = {v: [] for v in variants}
    for m in a.models.split(","):
        t0 = time.time()
        cfg = json.load(open(EXP_DIR / m / "history.json"))["config"]
        tok = AutoTokenizer.from_pretrained(cfg["model"])
        model = BiEncoder(cfg["model"]).to(device)
        model.load_state_dict(torch.load(Path(a.ckpt_dir) / m / "best.pt", map_location=device))
        # The released catalog_emb.npy was computed for the original catalog (see ORIGINAL_CATALOG_FP).
        # For any other catalog, product embeddings are recomputed and cached under a new name.
        fp = catalog_fingerprint(catalog)
        emb = Path(a.ckpt_dir) / m / ("catalog_emb.npy" if fp == ORIGINAL_CATALOG_FP else f"catalog_emb_{fp}.npy")
        if emb.exists():
            D = np.load(emb).astype(np.float32)
        else:
            D = encode(model, tok, doc_texts(catalog), cfg["d_len"], a.bs, device, amp)
            emb.parent.mkdir(parents=True, exist_ok=True)
            np.save(emb, D.astype(np.float16))
        Qc = encode(model, tok, concat, cfg["q_len"], a.bs, device, amp)
        Qr = encode(model, tok, flat, a.r_len, a.bs, device, amp).reshape(len(insts), 5, -1)
        for v in variants:
            r = run_variant(Qc, Qr, D, v, gold)
            r["qids"] = base["qids"]
            runs[v].append(r)
        msg = " | ".join(f"{v} {r10(runs[v][-1]['gold_rank']):.4f}" for v in variants) if gold is not None else ""
        print(f"{m}: {msg} ({time.time() - t0:.0f}s)", flush=True)
        del model, D, Qc, Qr
        torch.cuda.empty_cache()

    if a.split == "holdout":
        res, fused = select_variant(runs, [base], gold)
        print("\n변형별 [bi-encoder 3개 + BM25] 합치기 holdout R@10:")
        for t in res["table"]:
            print(f"  {t['variant']:7s} R@10 {t['all']:.4f} (H1 {t['H1']:.4f}, H2 {t['H2']:.4f}) | R@50 {t['R@50']:.4f}"
                  f" | 모델별 단독 {t['single_R@10']}")
        best = res["best"]
        f = fused[best]
        b = load_run(a.base, "holdout")
        assert [str(q) for q in b["qids"]] == qids
        pb = paired_bootstrap(f["gold_rank"], b["gold_rank"])
        res["base"] = a.base
        res["vs_" + a.base] = pb
        res["vs_concat"] = paired_bootstrap(f["gold_rank"], fused["concat"]["gold_rank"]) if "concat" in fused else None
        save_run(OUT, "holdout", qids, f, extra={"variant": best})
        json.dump(res, open(out / "summary.json", "w"), ensure_ascii=False, indent=2)
        print(f"\n=> 최선 변형 {best} (교차 평가 R@10 {res['cv_R@10']:.4f}, picks {res['picks']})")
        print(f"   vs {a.base}: diff {pb['diff']*100:+.2f}%p, 95% CI [{pb['ci_lo']*100:+.2f}, {pb['ci_hi']*100:+.2f}], "
              f"win {pb['win']} / loss {pb['loss']}")
    else:
        v = variants[0]
        allr = runs[v] + [base]
        f = fuse(allr, [1.0] * len(allr), method="zscore", gold_rows=gold)
        m = save_run(OUT, a.split, qids, f, extra={"variant": v})
        print(f"{a.split} 후보 저장: experiments/{OUT}/run_{a.split}.npz" + (f" | R@10 {m['R@10']:.4f} R@50 {m['R@50']:.4f}" if m else ""), flush=True)


if __name__ == "__main__":
    main()
