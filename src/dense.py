"""Dense retrieval 공통 모듈: 텍스트 인코딩, 임베딩 캐시, 행렬곱 검색.

인코더는 sentence-transformers를 쓰며 torch는 필요할 때만 import한다.
(--dummy 인코더는 numpy만으로 파이프라인을 점검하기 위한 것)
"""
import hashlib
import re
import time

import numpy as np

from .config import DATA_ROOT
from .data import FIELDS, clean_text

EMB_DIR = DATA_ROOT / "cache" / "emb"
SPACE_RE = re.compile(r"\s+")

# 규정 확인을 마친 checkpoint만 등록한다.
# 기준(교수님 답변): Amazon 데이터를 MLM 같은 일반 사전학습에 쓴 것은 허용,
# QA/retrieval 같은 downstream 학습에 쓴 checkpoint는 혼합 데이터의 일부라도 불가. 공식 model card/논문으로 확인.
MODELS = {
    "bert": {"name": "bert-base-uncased", "normalize": True,
             "provenance": "BookCorpus + English Wikipedia MLM/NSP 사전학습만 (Devlin et al., 2019). retrieval 학습 없음 -> mean pooling"},
    "msmarco_minilm": {"name": "sentence-transformers/msmarco-MiniLM-L6-cos-v5", "normalize": True,
                       "provenance": "model card: MS MARCO Passages (query, answer) 50만 쌍으로 학습. Amazon 데이터 언급 없음"},
    "contriever": {"name": "facebook/contriever-msmarco", "normalize": False,
                   "provenance": "Wikipedia + CCNet 비지도 contrastive 사전학습 후 MS MARCO fine-tuning (Izacard et al., 2021)"},
}
# 제외: sentence-transformers all-* (학습 데이터 표의 합계가 총합과 약 250만 쌍 차이가 나고,
# 같은 계열 학습 데이터 모음에 Amazon QA가 포함되어 있어 불명확 -> 조교 확인 전 사용 안 함), BGE/E5/GTE (학습 데이터 불명확)


def norm_space(s: str) -> str:
    return SPACE_RE.sub(" ", clean_text(s)).strip()


def doc_texts(catalog):
    """상품 문서: title. store. features. description (인코더 max_len에서 잘림)."""
    return [" . ".join(norm_space(c[f]) for f in FIELDS if c[f].strip()) for c in catalog]


def review_texts(instances):
    """instance마다 리뷰 5개 (평탄화)."""
    return [norm_space(r["text"]) for x in instances for r in x["reviews"]]


def concat_texts(instances):
    return [" ".join(norm_space(r["text"]) for r in x["reviews"]) for x in instances]


def pick_device():
    import torch
    if torch.cuda.is_available():
        return "cuda"
    if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        return "mps"
    return "cpu"


class Encoder:
    def __init__(self, key: str, max_len: int = 256, batch_size: int = 64, dummy: bool = False):
        self.key, self.max_len, self.bs, self.dummy = key, max_len, batch_size, dummy
        self.normalize = MODELS[key]["normalize"] if key in MODELS else True
        if dummy:
            self.dim = 256
            return
        from sentence_transformers import SentenceTransformer
        self.device = pick_device()
        self.model = SentenceTransformer(MODELS[key]["name"], device=self.device)
        self.model.max_seq_length = max_len
        if self.device == "cuda":
            self.model.half()
        self.dim = self.model.get_sentence_embedding_dimension()

    def _dummy(self, texts):
        out = np.zeros((len(texts), self.dim), dtype=np.float32)
        for i, t in enumerate(texts):
            for w in t.split()[: self.max_len]:
                out[i, int(hashlib.md5(w.encode()).hexdigest()[:6], 16) % self.dim] += 1.0
        return out

    def encode(self, texts):
        if self.dummy:
            e = self._dummy(texts)
        else:
            e = self.model.encode(texts, batch_size=self.bs, convert_to_numpy=True,
                                  show_progress_bar=True, normalize_embeddings=False)
        e = e.astype(np.float32)
        if self.normalize:
            e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9)
        return e


def cached_encode(enc: Encoder, texts, tag: str):
    """임베딩을 data/cache/emb/<model>_<tag>_<len>.npy로 캐싱 (float16 저장)."""
    EMB_DIR.mkdir(parents=True, exist_ok=True)
    name = f"{enc.key}{'_dummy' if enc.dummy else ''}_{tag}_L{enc.max_len}_n{len(texts)}.npy"
    path = EMB_DIR / name
    if path.exists():
        return np.load(path).astype(np.float32)
    t0 = time.time()
    e = enc.encode(texts)
    np.save(path, e.astype(np.float16))
    print(f"  encoded {tag}: {len(texts):,} texts in {time.time() - t0:.0f}s -> {path.name}", flush=True)
    return e


def search(Q: np.ndarray, D: np.ndarray, gold_rows=None, k: int = 200, chunk: int = 512):
    """Q·D^T 점수로 query마다 상위 k개와 정답 순위를 계산 (evaluate.save_run 형식)."""
    n = len(Q)
    top_idx = np.zeros((n, k), dtype=np.int32)
    top_sc = np.zeros((n, k), dtype=np.float32)
    ranks = np.zeros(n, dtype=np.int32) if gold_rows is not None else None
    for s in range(0, n, chunk):
        S = Q[s:s + chunk] @ D.T
        part = np.argpartition(-S, k, axis=1)[:, :k]
        psc = np.take_along_axis(S, part, axis=1)
        order = np.lexsort((part, -psc), axis=1)
        top_idx[s:s + chunk] = np.take_along_axis(part, order, axis=1)
        top_sc[s:s + chunk] = np.take_along_axis(psc, order, axis=1)
        if gold_rows is not None:
            g = np.asarray(gold_rows[s:s + chunk])
            gs = S[np.arange(len(g)), g][:, None]
            ranks[s:s + chunk] = (S > gs).sum(axis=1) + 1
    return {"top_idx": top_idx, "top_scores": top_sc, "gold_rank": ranks}


def catalog_fingerprint(catalog) -> str:
    """Hash of item IDs and document texts, used to detect a changed catalog."""
    import hashlib
    h = hashlib.sha256()
    for c, d in zip(catalog, doc_texts(catalog)):
        h.update(c["item_id"].encode()); h.update(b"\t"); h.update(d.encode()); h.update(b"\n")
    return h.hexdigest()[:16]
