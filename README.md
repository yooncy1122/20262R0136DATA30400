# DATA304 Final Project — Which Product Are These Reviews About?

상품 하나에 대한 리뷰 5개가 주어지면 50,000개 catalog에서 그 상품을 찾아 **서로 다른 상품 ID 10개**를 순위대로 제출한다. 평가 지표는 Recall@10이다.

- 최종 Kaggle public R@10: **0.78749**
- 최종 모델: `PA_electra_fields_combo3`
- 내부 holdout R@10: 0.7754 (2-fold 교차 평가 0.7714)

## 빠른 시작 — 제출 CSV 재현 (CPU, 약 1분)

```bash
# 1. project_release.zip을 저장소 루트에 둔다 (첫 실행 때 data/ 아래로 자동으로 풀린다)
# 2. 의존성 설치
pip install -r requirements.txt
# 3. 실행
bash run_all.sh
```

끝나면 `submissions/PA_electra_fields_combo3/2023150427_final.csv`가 만들어지고, 스크립트가 sha256을 출력한다. Kaggle에 제출한 파일과 같아야 한다.

- 기대 sha256: `96e562c17f49924d75fc3fd731c412638fc8bd9a825572c90410d244b501bdc4`

이 모드는 저장소에 포함된 중간 산출물만 쓴다. GPU도, 외부 다운로드도 필요 없다.

| 쓰는 파일 | 내용 |
|---|---|
| `experiments/E16_fusion/run_test.npz` | 1단계가 고른 test query별 상위 200개 후보와 점수 |
| `experiments/{E16_rerank,R1_ft_minilm,PA_electra_fields}/ce_test.npy` | reranker 3개가 상위 50개 후보에 매긴 점수 |
| `experiments/PA_electra_fields_combo3/combo.json` | holdout 2-fold 교차 평가로 고른 결합 가중치 |

## 전체 재현

```bash
bash run_all.sh inference   # 학습된 checkpoint에서 추론부터. GPU 약 8시간
bash run_all.sh train       # 전체 학습부터. GPU 약 40시간
```

두 모드 모두 checkpoint가 필요하다. 아래 링크에서 받아 `checkpoints/` 아래에 풀거나, 환경 변수 `CKPT_DIR`로 경로를 지정한다.

- checkpoint 다운로드: https://drive.google.com/drive/folders/15n9xxjcTwMIfmErg2Y9jQXcAALHfBej8?usp=drive_link
  (tar 5개 + `E16_fusion_run_test.npz`, 무결성 확인은 같은 폴더의 `SHA256SUMS.txt`로 `sha256sum -c SHA256SUMS.txt`)

```
checkpoints/
  E16_s42/best.pt, catalog_emb.npy      bi-encoder (seed 42)
  E16_s7/best.pt,  catalog_emb.npy      bi-encoder (seed 7)
  E16_s13/best.pt, catalog_emb.npy      bi-encoder (seed 13)
  R1_ft_minilm/best.pt                  reranker (MiniLM-L6)
  PA_electra_fields/best.pt             reranker (ELECTRA-base)
```

`E16_rerank`(E31)의 test 점수는 최종 결합에서 가중치가 0이므로 결과에 기여하지 않는다. 저장소에 포함된 `ce_test.npy`를 그대로 쓴다. 이 모델은 학습용 hard negative pool을 만드는 데 쓰였고, `train` 모드에서 다시 학습된다.

실행 환경은 NVIDIA L4 24GB, CUDA 12, PyTorch 2.x, transformers 4.48 이상이다. bf16을 쓸 수 없는 GPU에서는 `--amp fp16`을 붙인다.

## 방법 개요

```
리뷰 5개 ─┬─ BM25 (k1 4.0, b 1.0, title ×3, store ×2)         ─┐
          └─ Bi-encoder ×3 (contriever-msmarco 미세조정)        ├─ query별 z-score 합 → 상위 200
               점수 = cos(리뷰 concat) + 1.0 × mean(리뷰별 cos) ─┘
                                   │ 상위 50
                                   ▼
          리뷰별 cross-encoder: [리뷰 r + 상품] 을 5번 채점해 평균
                                   │
                                   ▼
          최종 = 0.25·z(MiniLM) + 1.0·z(ELECTRA) + 0.5·z(1단계)  →  상위 10개 제출
```

자세한 설계 근거와 ablation은 보고서를 참고한다.

## 저장소 구조

| 경로 | 내용 |
|---|---|
| `src/` | 공통 모듈 (config, data, splits, bm25, dense, biencoder, crossencoder, fusion, rerank_utils, evaluate, stats, submission) |
| `scripts/` | 실행 스크립트 |
| `experiments/<실험ID>/` | 실험별 지표, 저장된 run, reranker 점수, 결합 설정 |
| `aws/`, `kaggle/` | 학습을 돌린 노트북 (SageMaker, Kaggle) |
| `eda/` | 데이터 탐색 노트북과 그림 |
| `run_all.sh` | 재현 스크립트 |

## 재현성에 대하여

- seed는 명세서가 요구한 대로 `random`, `numpy`, `torch`, `torch.cuda`를 모두 고정한다 (`src/config.py`의 `set_seed`, 기본값 42). 모든 실행 스크립트가 시작할 때 호출한다.
- holdout은 train의 10%인 1,995개이고, 리프 카테고리로 층화해 seed 42로 나눈다 (`data/splits/train_splits.csv`).
- 결합 가중치는 holdout을 반으로 나눈 2-fold 교차 평가로 골랐다.
- 저장된 reranker 점수로 최종 run이 행 단위까지 재현됨을 확인했다.

## 외부 LLM API 사용

**사용하지 않았다.** 외부 LLM API 호출 횟수는 0회이므로 제출할 prompt/output 파일이 없다. 리뷰 텍스트를 외부 서비스로 보낸 적도 없다.

## 사용한 공개 사전학습 모델

Amazon 상품 데이터로 downstream 학습된 checkpoint는 쓰지 않았다. 각 모델의 학습 데이터를 model card와 원 논문에서 확인했다.

| 모델 | 사전학습 | 이후 학습 |
|---|---|---|
| `facebook/contriever-msmarco` | 일반 웹·문서 코퍼스 | MS MARCO |
| `cross-encoder/ms-marco-MiniLM-L6-v2` | Wikipedia, BookCorpus, OpenWebText2, CC-News, Stories | MS MARCO passage ranking |
| `xpmir/cross-encoder-ELECTRA-DistillRankNET` | `google/electra-base-discriminator` (자기지도 학습) | MS MARCO passage ranking만 사용 (Morand et al., arXiv 2603.03010) |
