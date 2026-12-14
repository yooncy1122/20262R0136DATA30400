"""P-K: 기존 CE score와 새로운 GPU precision 간의 비교.

Development query만 사용한다.
학습 및 audit 평가를 수행하지 않는다.
리뷰 원문을 출력하지 않는다.
"""

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from transformers import AutoTokenizer

from src.config import EXP_DIR, set_seed
from src.data import load_all
from src.evaluate import load_run
from src.dense import doc_texts, norm_space
from src.crossencoder import (
    field_doc_texts,
    make_ce,
    pick_amp,
    score_candidates_per_review,
)
from src.rerank_utils import zscore_rows
from scripts.evaluate_validation import load_protocol


def compare_scores(old, new):
    """Score 및 후보 순위의 일관성을 비교한다."""

    diff = new.astype(np.float64) - old

    old_order = np.argsort(
        -old, axis=1, kind="stable"
    )

    new_order = np.argsort(
        -new, axis=1, kind="stable"
    )

    overlaps = [
        len(set(a[:10]) & set(b[:10])) / 10
        for a, b in zip(old_order, new_order)
    ]

    from scipy.stats import spearmanr

    corr = [
        float(spearmanr(a, b).statistic)
        for a, b in zip(old, new)
        if np.std(a) > 0 and np.std(b) > 0
    ]

    return {
        "MAE": float(np.abs(diff).mean()),
        "RMSE": float(np.sqrt((diff**2).mean())),
        "P99_abs_error": float(
            np.quantile(np.abs(diff), 0.99)
        ),
        "max_abs_error": float(np.abs(diff).max()),
        "pearson": float(
            np.corrcoef(old.ravel(), new.ravel())[0, 1]
        ),
        "mean_spearman": (
            float(np.mean(corr)) if corr else None
        ),
        "mean_top10_overlap": float(np.mean(overlaps)),
        "exact_top10_set_match": float(
            (np.asarray(overlaps) == 1).mean()
        ),
        "top1_match": float(
            (old_order[:, 0] == new_order[:, 0]).mean()
        ),
    }


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--exp_id",
        default="E31_ce_review",
        choices=["E31_ce_review"],
    )

    parser.add_argument(
        "--revision",
        required=True,
    )

    parser.add_argument("--n", type=int, default=64)
    parser.add_argument("--K", type=int, default=100)
    parser.add_argument("--bs", type=int, default=128)

    parser.add_argument(
        "--amp",
        default="fp16",
        choices=["fp16", "bf16", "fp32"],
    )

    parser.add_argument("--output", required=True)

    parser.add_argument(
        "--electra_confirmed",
        action="store_true",
    )

    args = parser.parse_args()

    if (
        args.exp_id == "PA_electra_fields"
        and not args.electra_confirmed
    ):
        parser.error("ELECTRA eligibility not confirmed.")

    output = Path(args.output).resolve()

    if output.exists():
        raise FileExistsError(output)

    assert torch.cuda.is_available(), "GPU required"

    set_seed(42)

    if args.amp == "bf16":
        assert torch.cuda.is_bf16_supported()

    device = "cuda"
    amp = pick_amp(args.amp, device)

    print("===== GPU ENVIRONMENT =====")
    print("Torch:", torch.__version__)
    print("GPU count:", torch.cuda.device_count())
    print("GPU:", torch.cuda.get_device_name(0))
    print("Precision:", amp)

    folder = EXP_DIR / args.exp_id
    score_folder = EXP_DIR / "E16_rerank"

    cfg = json.loads(
        (folder / "history.json").read_text()
    )["config"]

    assert cfg["per_review"]
    assert cfg["model"] == "facebook/contriever-msmarco"
    assert cfg["max_len"] == 320
    assert cfg["d_words"] == 120

    cfg["cand"] = "E16_fusion"
    assert cfg["K"] == 50

    protocol, _ = load_protocol()

    dev_ids = set(
        protocol.loc[
            protocol["subset"] == "development",
            "query_id"
        ]
    )

    F = load_run(cfg["cand"], "holdout")
    qids = np.asarray([str(q) for q in F["qids"]])

    eligible = np.array([
        i for i, q in enumerate(qids)
        if q in dev_ids
    ])

    assert len(eligible) == 1197
    assert 1 <= args.n <= len(eligible)
    assert 50 < args.K <= F["top_idx"].shape[1]

    # Development에서만 무작위 표본 선택
    rng = np.random.default_rng(42)

    idx = np.sort(
        rng.choice(
            eligible,
            size=args.n,
            replace=False,
        )
    )

    catalog, train, _, _ = load_all()

    by = {
        str(t["query_id"]): t
        for t in train
    }

    reviews = [
        [
            norm_space(r["text"])
            for r in by[qids[i]]["reviews"]
        ]
        for i in idx
    ]

    assert all(len(r) == 5 for r in reviews)

    candidates = F["top_idx"][idx, :args.K].copy()

    old_mean = np.load(
        score_folder / "ce_holdout.npy",
        allow_pickle=False,
    )[idx].astype(np.float64)

    review_path = (
        score_folder / "ce_holdout_reviews.npy"
    )

    old_reviews = None

    if review_path.is_file():
        old_reviews = np.load(
            review_path,
            allow_pickle=False,
        )[idx].astype(np.float64)

        assert old_reviews.shape == (
            args.n, 50, 5
        )

    assert old_mean.shape == (args.n, 50)
    assert np.isfinite(old_mean).all()

    # 모델과 학습 당시 입력 구성 재사용
    from huggingface_hub import snapshot_download

    model_path = snapshot_download(
        repo_id=cfg["model"],
        revision=args.revision,
        allow_patterns=[
            "*.json",
            "*.txt",
            "*.model",
            "model.safetensors",
            "pytorch_model.bin",
        ],
    )

    assert Path(model_path).name == args.revision

    tok = AutoTokenizer.from_pretrained(model_path)

    if cfg.get("doc_mode", "words") == "fields":
        budgets = tuple(
            int(x)
            for x in cfg.get(
                "field_budgets", "48,12,160,96"
            ).split(",")
        )

        D = field_doc_texts(catalog, tok, budgets)
        d_words = 0

    else:
        D = doc_texts(catalog)
        d_words = cfg["d_words"]

    model = make_ce(
        "clshead",
        model_path,
    )

    ckpt = (
        ROOT / "checkpoints"
        / args.exp_id / "best.pt"
    )

    state = torch.load(
        ckpt,
        map_location="cpu",
        weights_only=True,
    )

    model.load_state_dict(state, strict=True)

    del state

    model = model.to(device)
    model.eval()

    print("\n===== DEBUG CONFIGURATION =====")
    print("Model:", args.exp_id)
    print("Queries:", args.n)
    print("K:", args.K)
    print("Batch size:", args.bs)
    print("Checkpoint strict load: PASSED")

    torch.cuda.reset_peak_memory_stats()
    torch.cuda.synchronize()

    t0 = time.perf_counter()

    per = score_candidates_per_review(
        model,
        tok,
        reviews,
        candidates,
        D,
        args.K,
        cfg["max_len"] or 320,
        d_words,
        args.bs,
        device,
        amp,
        log_every=0,
    )

    torch.cuda.synchronize()

    elapsed = time.perf_counter() - t0

    assert per.shape == (args.n, args.K, 5)
    assert np.isfinite(per).all()

    new_mean = per.mean(axis=2).astype(np.float64)

    # 기존 BF16 top-50 vs 신규 top-50
    report = compare_scores(
        old_mean,
        new_mean[:, :50],
    )

    # Hybrid: 기존 top-50 + 신규 추가 후보
    hybrid = np.concatenate(
        [old_mean, new_mean[:, 50:]],
        axis=1,
    )

    # Recomputed: 전체 후보 신규 score
    fresh = new_mean

    # 정규화된 score에 대한 비교
    hybrid_report = compare_scores(
        zscore_rows(hybrid),
        zscore_rows(fresh),
    )

    total_pairs = args.n * args.K * 5

    report_all = {
        "model": args.exp_id,
        "base_model_revision": args.revision,
        "architecture": "clshead",
        "subset": "development",
        "seed": 42,
        "n": args.n,
        "K": args.K,
        "precision": args.amp,
        "batch_size": args.bs,
        "top50_precision_comparison": report,
        "hybrid_vs_recomputed": hybrid_report,
        "review_score_MAE": (
            float(
                np.abs(
                    per[:, :50, :] - old_reviews
                ).mean()
            )
            if old_reviews is not None
            else None
        ),
        "pairs": total_pairs,
        "seconds": elapsed,
        "pairs_per_second": total_pairs / elapsed,
        "peak_memory_GiB": (
            torch.cuda.max_memory_allocated()
            / 1024**3
        ),
        "audit_evaluated": False,
    }

    output.mkdir(parents=True, exist_ok=False)

    # Debug score 보존
    np.savez_compressed(
        output / "debug_scores.npz",
        qids=qids[idx],
        indices=idx,
        candidates=candidates,
        per_review=per,
        mean=new_mean,
        hybrid=hybrid,
    )

    with (output / "summary.json").open("x") as f:
        json.dump(report_all, f, indent=2)

    print("\n===== PRECISION DEBUG RESULTS =====")
    print(json.dumps(report_all, indent=2))
    print("\n===== DEBUG PASSED =====")


if __name__ == "__main__":
    main()
