"""프로젝트 공통 경로와 설정."""
import random
from pathlib import Path

import numpy as np

PROJECT_DIR = Path(__file__).resolve().parents[1]
ZIP_PATH = PROJECT_DIR / "project_release.zip"
DATA_ROOT = PROJECT_DIR / "data"
DATA_DIR = DATA_ROOT / "project_release"
SPLIT_PATH = DATA_ROOT / "splits" / "train_splits.csv"
EXP_DIR = PROJECT_DIR / "experiments"
SUB_DIR = PROJECT_DIR / "submissions"

SEED = 42
TOP_K_SAVE = 200        # query마다 저장하는 후보 수
SUBMIT_K = 10           # 제출하는 ID 수
N_CATALOG = 50_000
N_TRAIN = 20_000
N_TEST = 19_858


def set_seed(seed: int = SEED) -> None:
    """명세서의 seed 고정 블록 (torch가 있으면 함께 고정)."""
    random.seed(seed)
    np.random.seed(seed)
    try:
        import torch
        torch.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)
    except ImportError:
        pass
