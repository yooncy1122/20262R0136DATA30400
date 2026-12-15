"""P-K development-only candidate scoring.

Existing checkpoints only.
No training, audit evaluation, or test inference.
No raw review text in outputs.
"""

import argparse
import hashlib
import sys
import time
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from transformers import AutoTokenizer
from huggingface_hub import snapshot_download

from src.config import set_seed
from src.data import load_all
from src.evaluate import load_run
from src.dense import doc_texts, norm_space
from src.crossencoder import (
    make_ce,
    score_candidates_per_review,
)
from scripts.evaluate_validation import load_protocol


MODELS = {
    "e31": {
        "model": "facebook/contriever-msmarco",
        "revision": "abe8c1493371369031bcb1e02acb754cf4e162fa",
        "arch": "clshead",
        "checkpoint": "E31_ce_review",
    },
    "minilm": {
        "model": "cross-encoder/ms-marco-MiniLM-L6-v2",
        "revision": "233902d25c440f23af6f7d6e94d2946bac0bee0a",
        "arch": "seqcls",
        "checkpoint": "R1_ft_minilm",
    },
}


def sha256(path):

    h = hashlib.sha256()

    with path.open("rb") as f:
        for chunk in iter(
            lambda: f.read(4 * 1024**2), b""
        ):
            h.update(chunk)

    return h.hexdigest()


def main():

    p = argparse.ArgumentParser()

    p.add_argument(
        "--model",
        choices=list(MODELS),
        required=True,
    )

    p.add_argument(
        "--n",
        type=int,
        choices=[64, 1197],
        default=1197,
    )

    p.add_argument(
        "--start",
        type=int,
        choices=[0, 50],
        default=50,
    )

    p.add_argument("--bs", type=int, default=128)
    p.add_argument("--output", required=True)

    a = p.parse_args()

    out = Path(a.output).resolve()

    assert not out.exists()
    assert torch.cuda.is_available()

    set_seed(42)

    protocol, meta = load_protocol()

    dev_ids = set(protocol.loc[
        protocol["subset"] == "development",
        "query_id",
    ])

    F = load_run("E16_fusion", "holdout")

    qids = F["qids"].astype(str)

    assert len(qids) == len(set(qids)) == 1995

    idx = np.array([
        i for i, q in enumerate(qids)
        if q in dev_ids
    ])

    assert len(idx) == 1197
    assert set(qids[idx]) == dev_ids

    if a.n == 64:
        idx = np.sort(
            np.random.default_rng(42).choice(
                idx, size=64, replace=False
            )
        )

    candidates = F["top_idx"][
        idx, a.start:100
    ].copy()

    assert candidates.shape == (
        a.n, 100-a.start
    )

    assert all(
        len(set(row)) == len(row)
        for row in candidates
    )

    catalog, train, _, _ = load_all()

    assert candidates.min() >= 0
    assert candidates.max() < len(catalog)

    by = {
        str(t["query_id"]): t
        for t in train
    }

    reviews = [
        [
            norm_space(r["text"])
            for r in by[q]["reviews"]
        ]
        for q in qids[idx]
    ]

    assert all(len(r) == 5 for r in reviews)

    D = doc_texts(catalog)

    cfg = MODELS[a.model]

    model_path = snapshot_download(
        repo_id=cfg["model"],
        revision=cfg["revision"],
        allow_patterns=[
            "*.json", "*.txt", "*.model",
            "model.safetensors",
            "pytorch_model.bin",
        ],
    )

    assert Path(model_path).name == cfg["revision"]

    tok = AutoTokenizer.from_pretrained(
        model_path
    )

    model = make_ce(cfg["arch"], model_path)

    ckpt = (
        ROOT / "checkpoints"
        / cfg["checkpoint"] / "best.pt"
    )

    checkpoint_hash = sha256(ckpt)

    state = torch.load(
        ckpt,
        map_location="cpu",
        weights_only=True,
    )

    model.load_state_dict(state, strict=True)

    del state

    model = model.to("cuda")
    model.eval()

    print(
        a.model,
        "| queries:", a.n,
        "| candidate ranks:", a.start+1, "to", 100,
        "| strict load: PASSED",
        flush=True,
    )

    torch.cuda.reset_peak_memory_stats()
    torch.cuda.synchronize()

    t0 = time.perf_counter()

    per = score_candidates_per_review(
        model,
        tok,
        reviews,
        candidates,
        D,
        100-a.start,
        320,
        120,
        a.bs,
        "cuda",
        torch.float16,
        log_every=500,
    )

    torch.cuda.synchronize()

    sec = time.perf_counter() - t0

    assert per.shape == (
        a.n, 100-a.start, 5
    )

    assert np.isfinite(per).all()

    mean = per.mean(axis=2)

    out.parent.mkdir(
        parents=True, exist_ok=True
    )

    with out.open("xb") as f:

        np.savez_compressed(
            f,
            qids=qids[idx],
            indices=idx,
            candidates=candidates,
            mean=mean,
            per_review=per,
            seconds=sec,
            model=a.model,
            revision=cfg["revision"],
            checkpoint_sha256=checkpoint_hash,
            split_sha256=meta["split_sha256"],
            precision="fp16",
            batch_size=a.bs,
            start=a.start,
        )

    print(
        a.model,
        "| seconds:", round(sec, 2),
        "| pairs/sec:", round(per.size/sec, 2),
        "| peak GiB:", round(
            torch.cuda.max_memory_allocated()
            / 1024**3, 3
        ),
        flush=True,
    )

    print("Score saved:", out, flush=True)


if __name__ == "__main__":
    main()
