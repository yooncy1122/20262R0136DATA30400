# DATA304 Final Project — Matching Reviews to Products

리뷰 5개로 50,000개 catalog에서 정답 상품 Top-10을 찾는 과제 (Recall@10).

## 구조
```
src/            공통 모듈 (config, data, splits, bm25, evaluate, analyze, submission)
scripts/        실행 스크립트 (make_splits.py, 실험별 스크립트)
experiments/    실험별 지표(metrics_*.json)와 사후 분석용 파일(analysis.md)
eda/            EDA 노트북(dataset_eda.ipynb)과 그림(outputs/) - 분석 용도
run_all.sh      전체 재현 스크립트
```

## 재현 방법
1. `project_release.zip`을 저장소 루트에 둔다 (첫 실행 시 `data/`에 자동으로 풀림).
2. `pip install -r requirements.txt`
3. `bash run_all.sh` 실행 → 검증 split(`data/splits/train_splits.csv`) 생성 후 `submissions/<실험ID>/<학번>_final.csv` 생성