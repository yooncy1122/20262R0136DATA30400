"""numpy 역색인 기반 BM25 (scipy 없이 동작)."""
import collections

import numpy as np


class BM25:
    def __init__(self, docs_tokens, k1: float = 1.2, b: float = 0.75):
        self.k1, self.b = k1, b
        self.vocab = {}
        term_ids, doc_ids, tfs = [], [], []
        dl = np.zeros(len(docs_tokens), dtype=np.float32)
        for d, toks in enumerate(docs_tokens):
            dl[d] = len(toks)
            for w, c in collections.Counter(toks).items():
                term_ids.append(self.vocab.setdefault(w, len(self.vocab)))
                doc_ids.append(d)
                tfs.append(c)
        term_ids = np.asarray(term_ids, dtype=np.int64)
        order = np.argsort(term_ids, kind="stable")
        self.post_docs = np.asarray(doc_ids, dtype=np.int64)[order]
        tf = np.asarray(tfs, dtype=np.float32)[order]
        V, N = len(self.vocab), len(docs_tokens)
        self.ptr = np.concatenate([[0], np.cumsum(np.bincount(term_ids, minlength=V))]).astype(np.int64)
        df = np.diff(self.ptr).astype(np.float32)
        self.idf = np.log(1 + (N - df + 0.5) / (df + 0.5)).astype(np.float32)
        norm = k1 * (1 - b + b * dl[self.post_docs] / max(dl.mean(), 1e-9))
        self.post_w = (tf * (k1 + 1) / (tf + norm)).astype(np.float32)
        self.N = N

    def score(self, query_tokens, qtf_mode: str = "raw") -> np.ndarray:
        """catalog 전체에 대한 점수 벡터 (길이 N).

        qtf_mode: query 안에서 같은 단어가 여러 번 나올 때의 가중치
          raw = 등장 횟수 그대로, binary = 1, log = 1 + log(횟수)
        """
        qc = collections.Counter(w for w in query_tokens if w in self.vocab)
        if not qc:
            return np.zeros(self.N, dtype=np.float32)
        tids = np.fromiter((self.vocab[w] for w in qc), dtype=np.int64)
        qtf = np.fromiter(qc.values(), dtype=np.float32)
        if qtf_mode == "binary":
            qtf = np.ones_like(qtf)
        elif qtf_mode == "log":
            qtf = 1 + np.log(qtf)
        starts, ends = self.ptr[tids], self.ptr[tids + 1]
        idx = np.concatenate([np.arange(s, e) for s, e in zip(starts, ends)])
        wts = np.repeat(self.idf[tids] * qtf, ends - starts)
        return np.bincount(self.post_docs[idx], weights=self.post_w[idx] * wts,
                           minlength=self.N).astype(np.float32)
