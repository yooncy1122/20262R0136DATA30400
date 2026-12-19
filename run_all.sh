#!/usr/bin/env bash
# DATA304 Final Project — 재현 스크립트
#
#   bash run_all.sh                 (기본) 제출 CSV를 그대로 재현한다. CPU, 약 1분
#   bash run_all.sh inference       학습된 checkpoint로 추론부터 재현한다. GPU 약 8시간
#   bash run_all.sh train           전체 학습부터 재현한다. GPU 약 40시간
#
# 어느 모드든 저장소 루트에 project_release.zip이 있어야 한다 (첫 실행 때 data/ 아래로 풀린다).
# inference/train 모드는 checkpoint가 필요하다. README의 외부 링크 참고.
set -euo pipefail
cd "$(dirname "$0")"

MODE="${1:-submission}"
CAND=E16_fusion
CES=E16_rerank,R1_ft_minilm,PA_electra_fields
FINAL=PA_electra_fields_combo3
CKPT="${CKPT_DIR:-checkpoints}"
SEEDS="42 7 13"

echo "[run_all] mode=$MODE"
python3 scripts/make_splits.py

if [ "$MODE" = "train" ]; then
  echo "[1/6] BM25 튜닝 (E01~E06)"
  python3 scripts/e01_bm25.py
  python3 scripts/phase1_bm25_tuning.py
  python3 scripts/bm25_final.py --splits holdout test train
  python3 scripts/mine_hard_negatives.py --source bm25 --name bm25_e06

  echo "[2/6] Bi-encoder: 질의 길이 512 -> 자체 hard negative"
  python3 scripts/e11_finetune.py --exp_id E13a_qlen512 --q_len 512 --grad_ckpt
  python3 scripts/mine_hard_negatives.py --source dense --name dense_E13a_qlen512 \
    --from_exp E13a_qlen512 --ckpt "$CKPT/E13a_qlen512/best.pt"
  python3 scripts/e11_finetune.py --exp_id E13b_hn_e13a --copy_config_from E13a_qlen512 \
    --hard_neg dense_E13a_qlen512 --n_hard 1 --hn_lo 0 --hn_hi 30 --grad_ckpt

  echo "[3/6] Bi-encoder 최종: review dropout, seed 3개"
  for s in $SEEDS; do
    python3 scripts/e11_finetune.py --exp_id "E16_s$s" --copy_config_from E13b_hn_e13a \
      --seed "$s" --review_drop 0.5
  done

  echo "[4/6] 1단계 cross-encoder (오답 pool 생성용)"
  python3 scripts/e30_rerank.py --exp_id E30a_ce_e13b --init_biencoder "$CKPT/E13b_hn_e13a/best.pt"
  python3 scripts/e30_rerank.py --exp_id E31_ce_review --per_review \
    --init_crossencoder "$CKPT/E30a_ce_e13b/best.pt"

  echo "[5/6] N1 hard negatives (train 후보를 E31로 채점)"
  python3 scripts/e15_review_query.py --split train --models E16_s42,E16_s7,E16_s13 --out "$CAND"
  python3 scripts/build_n1.py --cand "$CAND" --rr E31_ce_review --name n1_e16_e31

  echo "[6/6] 최종 reranker 2개 학습"
  python3 scripts/e30_rerank.py --exp_id R1_ft_minilm --arch seqcls \
    --model cross-encoder/ms-marco-MiniLM-L6-v2 --per_review --cand "$CAND" --eval_bs 512 \
    --neg_n1 n1_e16_e31 --n1_mix 3,3,1 --epochs 2
  python3 scripts/e30_rerank.py --exp_id PA_electra_fields --arch seqcls \
    --model xpmir/cross-encoder-ELECTRA-DistillRankNET --per_review --cand "$CAND" \
    --doc_mode fields --max_len 512 --eval_bs 128 --neg_n1 n1_e16_e31 --n1_mix 3,3,1 --epochs 2
fi

if [ "$MODE" = "train" ] || [ "$MODE" = "inference" ]; then
  echo "[추론] 1단계 후보 생성 (BM25 + bi-encoder 3개 -> z-score 합)"
  python3 scripts/bm25_final.py --splits holdout test
  python3 scripts/e15_review_query.py --split holdout --models E16_s42,E16_s7,E16_s13 --out "$CAND"
  python3 scripts/e15_review_query.py --split test    --models E16_s42,E16_s7,E16_s13 --out "$CAND"

  echo "[추론] 2단계 reranker 점수 (test 전체, 약 5M쌍씩)"
  python3 scripts/e30_rerank.py --exp_id R1_ft_minilm      --predict_test --eval_bs 512
  python3 scripts/e30_rerank.py --exp_id PA_electra_fields --predict_test --eval_bs 128
  # E16_rerank (E31) has weight 0 in the final combination, so combine_ce.py does not load its scores.
fi

echo "[결합] 최종 점수 = 0.25*z(MiniLM) + 1.0*z(ELECTRA) + 0.5*z(1단계)"
python3 scripts/combine_ce.py --split test --cand "$CAND" --ce "$CES" --exp "$FINAL"

SID="$(python3 -c 'import sys;sys.path.insert(0,".");from src.submission import STUDENT_ID;print(STUDENT_ID)')"
cp "submissions/$FINAL/${SID}_final.csv" "submissions/${SID}_final.csv"
OUT="submissions/${SID}_final.csv"
echo "[done] $OUT"
(sha256sum "$OUT" 2>/dev/null || shasum -a 256 "$OUT") | awk '{print "sha256:", $1}'
