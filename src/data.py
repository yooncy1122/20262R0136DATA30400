"""데이터 로딩, 텍스트 정제, query/문서 텍스트 구성."""
import html
import json
import re
import zipfile
from functools import lru_cache

import pandas as pd

from .config import (DATA_DIR, DATA_ROOT, N_CATALOG, N_TEST, N_TRAIN,
                     SPLIT_PATH, ZIP_PATH)

FIELDS = ["title", "store", "features", "description"]


def ensure_data() -> None:
    files = ["catalog.json", "train_gold.json", "test_queries.json", "category_taxonomy.txt"]
    if not all((DATA_DIR / f).exists() for f in files):
        with zipfile.ZipFile(ZIP_PATH) as zf:
            zf.extractall(DATA_ROOT)


def _load_json(name):
    with open(DATA_DIR / name, "r", encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=1)
def load_all():
    """catalog, train, test, taxonomy를 읽고 기본 무결성을 확인한다."""
    ensure_data()
    catalog = _load_json("catalog.json")
    train = _load_json("train_gold.json")
    test = _load_json("test_queries.json")
    with open(DATA_DIR / "category_taxonomy.txt", encoding="utf-8") as f:
        taxonomy = [l.strip() for l in f if l.strip()]
    assert len(catalog) == N_CATALOG and len(train) == N_TRAIN and len(test) == N_TEST
    assert all(len(x["reviews"]) == 5 for x in train + test)
    for c in catalog:
        for f in FIELDS:
            c[f] = c.get(f) or ""
    return catalog, train, test, taxonomy


def load_splits() -> pd.DataFrame:
    return pd.read_csv(SPLIT_PATH)


# ---------- 텍스트 정제 ----------
NOISE_RE = re.compile(r"<br\s*/?>|<[^>]+>|\[\[VIDEOID:[^\]]*\]\]", re.I)
TOKEN_RE = re.compile(r"[a-z0-9]+(?:\.[0-9]+)?")
STOPWORDS = frozenset("""a an the and or but if then else of to in on at for from by with without about as is are was were be been being
this that these those it its i me my we our you your he she they them their his her
do does did done have has had not no so too very can could would should will just than also
there here what which who when where why how all any some more most other such only own same
don doesn didn isn wasn aren won wouldn couldn get got one two
br product item amazon buy bought purchase purchased great good nice love like well really""".split())


def clean_text(s: str) -> str:
    """HTML 태그, <br />, [[VIDEOID:..]] 제거 + HTML entity 복원 + 소문자화."""
    s = html.unescape(s or "")
    return NOISE_RE.sub(" ", s).lower()


UNIT_MAP = {"inches": "inch", "inch": "inch", "in": "inch", '"': "inch", "''": "inch",
            "ounces": "oz", "ounce": "oz", "oz": "oz", "quarts": "qt", "quart": "qt", "qt": "qt",
            "cm": "cm", "mm": "mm", "feet": "ft", "foot": "ft", "ft": "ft",
            "pounds": "lb", "pound": "lb", "lbs": "lb", "lb": "lb",
            "pieces": "pc", "piece": "pc", "pcs": "pc", "pc": "pc", "pack": "pack",
            "ml": "ml", "gallons": "gal", "gallon": "gal", "cups": "cup", "cup": "cup",
            "watts": "w", "watt": "w"}
UNIT_JOIN_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(inches|inch|ounces|ounce|quarts|quart|pounds|pound|pieces|piece|gallons|gallon|watts|watt|cups|cup|feet|foot|lbs|pcs|oz|qt|cm|mm|ft|lb|pc|pack|ml|in\b|\"|'')")
DIM_RE = re.compile(r"(\d+(?:\.\d+)?)\s*[x\u00d7]\s*(\d+(?:\.\d+)?)")


def _join_units(s: str) -> str:
    """'12 inch' -> '12inch', '70 x 72' -> '70x72' (숫자+단위를 한 토큰으로)."""
    s = DIM_RE.sub(lambda m: f"{m.group(1)}x{m.group(2)}", s)
    return UNIT_JOIN_RE.sub(lambda m: f"{m.group(1)}{UNIT_MAP[m.group(2)]} ", s)


def _stem(w: str) -> str:
    """가벼운 복수형 제거: cups->cup, boxes->box, berries->berry."""
    if len(w) > 4 and w.endswith("ies"):
        return w[:-3] + "y"
    if len(w) > 4 and w.endswith(("ches", "shes", "xes", "sses", "zes")):
        return w[:-2]
    if len(w) > 3 and w.endswith("s") and not w.endswith(("ss", "us", "is")):
        return w[:-1]
    return w


def tokenize(s: str, stopwords=STOPWORDS, stem: bool = False, join_units: bool = False):
    s = clean_text(s)
    if join_units:
        s = _join_units(s)
    toks = [w for w in TOKEN_RE.findall(s) if len(w) > 1]
    if stem:
        toks = [_stem(w) for w in toks]
        if stopwords:
            stopwords = stopwords | {_stem(w) for w in stopwords}
    return [w for w in toks if w not in stopwords] if stopwords else toks


def make_tokenizer(stop: bool = True, stem: bool = False, join_units: bool = False):
    sw = STOPWORDS if stop else frozenset()
    return lambda s: tokenize(s, stopwords=sw, stem=stem, join_units=join_units)


def query_text(instance) -> str:
    """리뷰 5개를 하나의 query로 이어 붙인다 (E01 기본 방식)."""
    return " ".join(r["text"] for r in instance["reviews"])


def doc_text(item, fields=FIELDS) -> str:
    return " ".join(item[f] for f in fields)
