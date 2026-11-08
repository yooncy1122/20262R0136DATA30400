#!/usr/bin/env bash
# 전체 파이프라인 재현 스크립트 (실험이 추가될 때마다 갱신)
# 사용법: bash run_all.sh  (학번은 src/submission.py의 STUDENT_ID에 지정)
set -euo pipefail
cd "$(dirname "$0")"
python3 scripts/make_splits.py           # 검증 split (data/splits/train_splits.csv)
python3 scripts/e01_bm25.py              # E01: BM25 baseline
python3 scripts/phase1_bm25_tuning.py    # E02~E06: BM25 튜닝 (최종 설정 = E06)
