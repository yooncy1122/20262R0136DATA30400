"""검증 split을 data/splits/train_splits.csv로 저장한다."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.config import SPLIT_PATH, set_seed
from src.splits import make_splits

if __name__ == "__main__":
    set_seed()   # 명세서의 seed 고정 (random, numpy, torch)
    split = make_splits()
    print(f"saved -> {SPLIT_PATH}")
    print("holdout:", int(split["holdout"].sum()), "| fold5 sizes:",
          split["fold5"].value_counts().sort_index().to_dict())
