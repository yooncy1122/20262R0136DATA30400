# Pretrained Model Provenance

Audit date: 2026-12-14

## Eligibility policy

General language-model pretraining is permitted.
Public checkpoints trained on Amazon data for
downstream tasks such as QA or retrieval are prohibited.

Sufficient public documentation of training datasets
and objectives is required.

The assessments below are internal evidence-based
judgments, not official instructor approvals.

## Existing models

### facebook/contriever-msmarco

- Role: dense retrieval and initialization of E31.
- Unsupervised training: English Wikipedia and CCNet.
- Supervised retrieval fine-tuning: MS MARCO.
- Objective: contrastive representation learning
  and supervised retrieval.
- Assessment: strong documented eligibility evidence.
- Limitation: historical exact revision and complete
  corpus-level overlap are not independently verified.

Sources:
- https://github.com/facebookresearch/contriever
- https://huggingface.co/facebook/contriever-msmarco

### cross-encoder/ms-marco-MiniLM-L6-v2

- Role: R1 cross-encoder.
- Documented downstream task: MS MARCO passage ranking.
- MiniLM uses task-agnostic language-model distillation.
- Assessment: strong documented eligibility evidence.
- Limitation: exact historical initialization lineage
  requires further confirmation.

Sources:
- https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2
- https://github.com/microsoft/unilm/tree/master/minilm

### xpmir/cross-encoder-ELECTRA-DistillRankNET

- Role: historical PA reranker.
- Base model: Google ELECTRA base discriminator.
- Direct training dataset: MS MARCO.
- Objective: DistillRankNET.
- Ranking supervision: RankZephyr.
- Upstream teacher lineage includes Zephyr-7B-beta.
- Assessment: unresolved eligibility.
- Decision: preserve historical artifacts, but exclude
  from the submission-ready pipeline unless sufficient
  eligibility evidence becomes available.

This decision reflects uncertainty, not a confirmed
finding of a project-rule violation.

Sources:
- https://huggingface.co/xpmir/cross-encoder-ELECTRA-DistillRankNET
- https://arxiv.org/html/2603.03010v1
- https://zenodo.org/records/12528410
- https://huggingface.co/HuggingFaceH4/zephyr-7b-beta

## Replacement candidates

### cross-encoder/ms-marco-electra-base

- Base model: google/electra-base-discriminator.
- Documented downstream task: MS MARCO passage ranking.
- Assessment: promising documented alternative.
- Exact training recipe and revision require recording.

Source:
- https://huggingface.co/cross-encoder/ms-marco-electra-base

### xpmir/cross-encoder-ELECTRA-BCE

- Base model: Google ELECTRA.
- Direct training dataset: MS MARCO.
- Objective: binary cross-entropy on relevance labels.
- Assessment: promising alternative, pending confirmation
  of the exact negative-sampling provenance.

Sources:
- https://huggingface.co/xpmir/cross-encoder-ELECTRA-BCE
- https://arxiv.org/html/2603.03010v1

### google/electra-base-discriminator

- General language-model pretraining.
- Objective: replaced token detection.
- Assessment: strong candidate for direct task-specific
  fine-tuning without external ranking distillation.

Sources:
- https://huggingface.co/google/electra-base-discriminator
- https://github.com/google-research/electra

### google-bert/bert-base-uncased

- Training corpora: Wikipedia and BookCorpus.
- Objectives: MLM and next sentence prediction.
- Assessment: clearly documented base-model alternative.

Source:
- https://huggingface.co/google-bert/bert-base-uncased

## Project-trained lineage

Verified against repository history.json configurations.

- E13a: Contriever-msmarco.
- E13b: Contriever-msmarco, E13a hard negatives.
- E16_s42/s7/s13: Contriever-msmarco, E13a hard negatives.
- E30a: initialized from the project-trained E13b encoder.
- E31: initialized from the project-trained E30a model.
- R1: MS MARCO MiniLM with project-specific N1 negatives.
- PA: ELECTRA-DistillRankNET with project-specific N1 negatives.

E16 and N1 have no documented direct dependency on the
PA ELECTRA checkpoint.

## Outstanding checks

- Record exact Hugging Face revisions and weight hashes.
- Resolve MiniLM initialization lineage where possible.
- Verify replacement checkpoint training recipes.
- Confirm provenance of all retained hard-negative caches.
- Verify the complete reproducible training pipeline.

## Submission decision

Prioritize documented compliance and reproducibility.
Do not treat the historical PA public score as an
eligible final submission without sufficient evidence.
