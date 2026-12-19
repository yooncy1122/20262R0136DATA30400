# DATA304 Final Project - 2023150427 윤채영

## 1. How to reproduce

### 1.1 Verifying the submitted Kaggle file

This mode does **not** run the models. It recombines the model scores stored in this repository for the original test set to regenerate the exact file submitted to Kaggle, so it applies only to the released `test_queries.json`. No GPU or checkpoint is needed.

**Step 1. Get the code and data**

```bash
git clone https://github.com/yooncy1122/20262R0136DATA30400.git
cd 20262R0136DATA30400
# Place project_release.zip in the repository root.
```

**Step 2. Install dependencies**

```bash
pip install -r requirements.txt
```

**Step 3. Run**

```bash
bash run_all.sh
```

Output: `submissions/2023150427_final.csv` (identical to the file submitted to Kaggle).

### 1.2 Inference: predictions from the trained checkpoints

This mode runs the full inference pipeline (BM25, three bi-encoders, two cross-encoders, score fusion) on the test queries in `project_release.zip`. It works for any test set in the course data format.

**Steps 1 and 2.** Same as in Section 1.1 (clone the repository, place `project_release.zip` in the root, install dependencies).

**Step 3. Download the trained checkpoints into `checkpoints/`**

Download the five `.tar` files from the Google Drive folder below into a new folder `checkpoints/` in the repository root (if Google Drive delivers them as a `.zip`, unzip it there first), then extract them:

**Checkpoint download:** https://drive.google.com/drive/folders/15n9xxjcTwMIfmErg2Y9jQXcAALHfBej8?usp=drive_link

```bash
cd checkpoints
for f in *.tar; do tar -xf "$f"; done
cd ..
```

The resulting layout must be:

```
checkpoints/
  E16_s42/best.pt, catalog_emb.npy      bi-encoder (seed 42)
  E16_s7/best.pt,  catalog_emb.npy      bi-encoder (seed 7)
  E16_s13/best.pt, catalog_emb.npy      bi-encoder (seed 13)
  R1_ft_minilm/best.pt                  MiniLM cross-encoder
  PA_electra_fields/best.pt             ELECTRA cross-encoder
```

To keep the checkpoints elsewhere, set the environment variable `CKPT_DIR` to that folder instead.

**Step 4. Run**

```bash
bash run_all.sh inference
```

Output: `submissions/2023150427_final.csv`

Notes:
- Runtime is about 8 hours on one NVIDIA L4 GPU, mostly for the cross-encoders, which must read every review–product pair jointly (19,858 queries × 50 candidates × 5 reviews ≈ 5M pairs per model).
- `catalog_emb.npy` holds precomputed product embeddings for the original catalog. If the catalog differs, embeddings are recomputed automatically.
- The Contriever cross-encoder (`E16_rerank`) has weight 0 in the final combination, so it is not needed for inference.
- Environment used: NVIDIA L4 (24 GB), CUDA 12, PyTorch 2.x, transformers >= 4.48. On GPUs without bf16 support, add `--amp fp16`.

### 1.3 Retraining from scratch

```bash
bash run_all.sh train
```

This retrains every model from the public pretrained checkpoints (about 40 GPU hours) and then runs Section 1.2. Intermediate models are written to `checkpoints/`.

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

## 6. Public pretrained models and compliance

The final system uses the following publicly available checkpoints. According to their official model cards and training documentation, the task-specific fine-tuning they received before this project used MS MARCO, not Amazon product data. All further fine-tuning in this project uses only the provided training data.

| Model | Role | Training data and evidence |
| --- | --- | --- |
| [`facebook/contriever-msmarco`](https://huggingface.co/facebook/contriever-msmarco) | Stage-1 bi-encoder | Unsupervised contrastive pretraining on English Wikipedia and CCNet, followed by supervised fine-tuning on MS MARCO. See the [official repository](https://github.com/facebookresearch/contriever) and [Izacard et al., TMLR 2022](https://arxiv.org/abs/2112.09118), Appendix A.1–A.2. |
| [`cross-encoder/ms-marco-MiniLM-L6-v2`](https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2) | Stage-2 cross-encoder | Trained on the MS MARCO Passage Ranking task, as documented in its official model card. |
| [`xpmir/cross-encoder-ELECTRA-DistillRankNET`](https://huggingface.co/xpmir/cross-encoder-ELECTRA-DistillRankNET) | Stage-2 cross-encoder | Base model `google/electra-base-discriminator`; training data MS MARCO Passage; objective DistillRankNET. [Morand et al. (2026), Sections 3.2 and 3.4.2](https://arxiv.org/html/2603.03010v1) specify that the distillation labels are RankZephyr rankings of the top 50 passages retrieved by ColBERTv2 for 10,000 MS MARCO queries. |
