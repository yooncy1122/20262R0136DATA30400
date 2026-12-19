# DATA304 Final Project - 2023150427 윤채영

**Task.** Given five reviews of one product, return 10 distinct product IDs from a 50,000-item catalog, ranked by likelihood (metric: Recall@10).

---

## 1. Reproducing the submitted predictions

### 1.1 Quick reproduction of the submitted CSV (CPU, about 1 minute)

This mode regenerates the exact file submitted to Kaggle from intermediate outputs stored in this repository. No GPU and no checkpoint download are needed.

```bash
# 1. Place project_release.zip (the course dataset) in the repository root.
#    It is unpacked into data/ automatically on the first run.
# 2. Install dependencies
pip install -r requirements.txt
# 3. Run
bash run_all.sh
```

Output: `submissions/PA_electra_fields_combo3/2023150427_final.csv`

The script prints the SHA-256 of the output file. It must match the submitted file:

```
96e562c17f49924d75fc3fd731c412638fc8bd9a825572c90410d244b501bdc4
```

Files used by this mode (all included in the repository):

| File | Content |
|---|---|
| `experiments/E16_fusion/run_test.npz` | Stage-1 top-200 candidates and scores for each test query |
| `experiments/{E16_rerank,R1_ft_minilm,PA_electra_fields}/ce_test.npy` | Cross-encoder scores for the top-50 candidates |
| `experiments/PA_electra_fields_combo3/combo.json` | Final score-combination weights |

### 1.2 Full reproduction (GPU)

```bash
bash run_all.sh inference   # recompute all test scores from the trained checkpoints (GPU, about 8 h)
bash run_all.sh train       # retrain every model from the public checkpoints (GPU, about 40 h)
```

Both modes need the trained checkpoints, which are too large for GitHub.

**Checkpoint download:** https://drive.google.com/drive/folders/15n9xxjcTwMIfmErg2Y9jQXcAALHfBej8?usp=drive_link

The folder contains five `.tar` files, `E16_fusion_run_test.npz`, and `SHA256SUMS.txt`. Verify and extract them as follows (or set the environment variable `CKPT_DIR` to another location):

```bash
sha256sum -c SHA256SUMS.txt
mkdir -p checkpoints
for f in *.tar; do tar -xf "$f" -C checkpoints; done
```

```
checkpoints/
  E16_s42/best.pt, catalog_emb.npy      bi-encoder (seed 42)
  E16_s7/best.pt,  catalog_emb.npy      bi-encoder (seed 7)
  E16_s13/best.pt, catalog_emb.npy      bi-encoder (seed 13)
  R1_ft_minilm/best.pt                  MiniLM cross-encoder
  PA_electra_fields/best.pt             ELECTRA cross-encoder
```

The Contriever cross-encoder (`E16_rerank`) has weight 0 in the final combination, so its stored `ce_test.npy` is reused in `inference` mode. It is still retrained in `train` mode because it is used to build the hard-negative pools.

Environment used: NVIDIA L4 (24 GB), CUDA 12, PyTorch 2.x, transformers >= 4.48. On GPUs without bf16 support, add `--amp fp16`.

---

## 2. Method overview

![Overall framework](docs/figure1_framework.png)

- **Stage 1 (hybrid retrieval):** BM25 over the four product fields and three fine-tuned Contriever bi-encoders (different seeds) each return their top 200 products; their z-normalized scores are summed.
- **Stage 2 (per-review reranking):** each of the top 50 candidates is paired with each of the five original reviews and scored by two cross-encoders (ELECTRA with field-aware product input, MiniLM with the first 120 words); the five review scores are averaged.
- **Stage 3 (score fusion):** final score = 1.0 z(ELECTRA) + 0.25 z(MiniLM) + 0.5 z(stage 1); the top 10 are submitted.

Design rationale, ablations, and analysis are in the report.

---

## 3. Repository structure

| Path | Content |
|---|---|
| `run_all.sh` | Reproduction script (default / `inference` / `train`) |
| `src/` | Shared modules (config, data, splits, bm25, dense, biencoder, crossencoder, fusion, rerank_utils, evaluate, stats, submission) |
| `scripts/` | Entry-point scripts for each step |
| `experiments/<exp_id>/` | Metrics, saved runs, cross-encoder scores, and combination settings per experiment |
| `aws/`, `kaggle/` | Notebooks used for GPU training (SageMaker, Kaggle) |
| `eda/` | Exploratory data analysis |
| `docs/` | Figures used in this README |

---

## 4. Reproducibility

Random seeds for `random`, `numpy`, `torch`, and `torch.cuda` are fixed as required by the specification (`set_seed` in `src/config.py`, default 42), and every script calls it at start-up.

## 5. External LLM API usage

Not used (0 API calls), so there are no prompt/output files to submit.

## 6. Public pretrained models

None of the checkpoints below was fine-tuned on Amazon product data.

| Model | Role | Training data (evidence) |
|---|---|---|
| [`facebook/contriever-msmarco`](https://huggingface.co/facebook/contriever-msmarco) | Stage-1 bi-encoder | Fine-tuned version of the unsupervised Contriever model on MS MARCO; model card and Izacard et al., *Unsupervised Dense Information Retrieval with Contrastive Learning*, TMLR 2022 |
| [`cross-encoder/ms-marco-MiniLM-L6-v2`](https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2) | Stage-2 cross-encoder | Model card: trained on the MS MARCO Passage Ranking task; base model `microsoft/MiniLM-L12-H384-uncased` |
| [`xpmir/cross-encoder-ELECTRA-DistillRankNET`](https://huggingface.co/xpmir/cross-encoder-ELECTRA-DistillRankNET) | Stage-2 cross-encoder | Model card: base `google/electra-base-discriminator`, training data MS MARCO Passage, loss DistillRankNET; Morand et al., arXiv:2603.03010 (distillation labels are RankZephyr rankings of MS MARCO passages). Eligibility confirmed with the TA. |
