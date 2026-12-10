"""Cross-encoder reranker: [CLS] 리뷰 [SEP] 상품 [SEP]를 한 번에 읽고 관련도 점수 하나를 낸다.

강의 Search 3: bi-encoder는 리뷰와 상품을 따로 벡터로 만들지만, cross-encoder는 둘을 함께 읽어
단어끼리 직접 비교(attention)할 수 있다. 느려서 전체 catalog에는 못 쓰고 후보 K개에만 쓴다.
"""
import numpy as np
import torch
from torch import nn


class CrossEncoder(nn.Module):
    def __init__(self, model_name: str, init_biencoder: str = "", grad_ckpt: bool = False, dropout: float = 0.1):
        super().__init__()
        from transformers import AutoModel
        self.enc = AutoModel.from_pretrained(model_name)
        if init_biencoder:   # bi-encoder(E13b 등)에서 학습된 인코더 가중치로 시작
            sd = torch.load(init_biencoder, map_location="cpu")
            sd = {k[len("enc."):]: v for k, v in sd.items() if k.startswith("enc.")}
            missing, unexpected = self.enc.load_state_dict(sd, strict=False)
            print(f"init encoder from {init_biencoder} (missing {len(missing)}, unexpected {len(unexpected)})", flush=True)
        if grad_ckpt:
            self.enc.gradient_checkpointing_enable()
        self.drop = nn.Dropout(dropout)
        self.head = nn.Linear(self.enc.config.hidden_size, 1)

    def forward(self, input_ids, attention_mask, token_type_ids=None):
        h = self.enc(input_ids=input_ids, attention_mask=attention_mask,
                     token_type_ids=token_type_ids).last_hidden_state[:, 0]
        return self.head(self.drop(h)).squeeze(-1).float()


class SeqClsCE(nn.Module):
    """ranking용으로 미리 학습된 cross-encoder(예: cross-encoder/ms-marco-MiniLM-L6-v2)를 head까지 그대로 쓴다.

    CrossEncoder 클래스는 AutoModel + 새 Linear라서 이런 checkpoint를 불러오면 학습된 head(pooler + classifier)가
    버려진다. 여기서는 AutoModelForSequenceClassification(num_labels=1)으로 head를 유지한다.
    """
    def __init__(self, model_name: str, grad_ckpt: bool = False):
        super().__init__()
        from transformers import AutoModelForSequenceClassification
        self.model = AutoModelForSequenceClassification.from_pretrained(model_name, num_labels=1)
        if grad_ckpt:
            self.model.gradient_checkpointing_enable()

    def forward(self, input_ids, attention_mask, token_type_ids=None):
        kw = {"input_ids": input_ids, "attention_mask": attention_mask}
        if token_type_ids is not None:     # ModernBERT/Ettin 계열은 token_type_ids를 받지 않는다
            kw["token_type_ids"] = token_type_ids
        return self.model(**kw).logits.squeeze(-1).float()


def make_ce(arch: str, model_name: str, init_biencoder: str = "", grad_ckpt: bool = False):
    """arch: clshead (E30/E31 방식, 새 head) | seqcls (미리 학습된 ranking head 유지)."""
    if arch == "seqcls":
        assert not init_biencoder, "seqcls는 bi-encoder 가중치로 시작하지 않는다"
        return SeqClsCE(model_name, grad_ckpt)
    return CrossEncoder(model_name, init_biencoder, grad_ckpt)


def cut_words(text: str, n: int) -> str:
    """상품 설명은 앞쪽(title, 브랜드)에 핵심이 있으므로 앞 n단어만 쓴다 (E13c 결과). n <= 0이면 자르지 않는다."""
    return text if n <= 0 else " ".join(text.split()[:n])


FIELD_ORDER = ("title", "store", "features", "description")
FIELD_LABEL = {"title": "title", "store": "brand", "features": "features", "description": "description"}


def field_doc_texts(catalog, tok, budgets=(48, 12, 160, 96)):
    """P-A0/P-A: 상품을 '앞 120단어' 대신 필드별 토큰 예산으로 구성한다 (ESCI 해법의 필드 구분 입력, P0 진단 대응).

    각 필드를 tokenizer 기준 budgets개 토큰까지 자르고(offset으로 원문 위치에서 자름) 'title: … | brand: … | …'로 잇는다.
    빈 필드는 뺀다. 기본 예산 합계 316토큰 + 필드 표시 약 12토큰 -> 리뷰 1개(max_len 512 중 나머지)와 함께 들어간다.
    """
    from .dense import norm_space
    out = [[] for _ in catalog]
    for f, b in zip(FIELD_ORDER, budgets):
        texts = [norm_space(c.get(f) or "") for c in catalog]
        idx = [i for i, t in enumerate(texts) if t]
        for s in range(0, len(idx), 4096):
            chunk = idx[s:s + 4096]
            enc = tok([texts[i] for i in chunk], add_special_tokens=False, truncation=True, max_length=b,
                      return_offsets_mapping=True)
            for i, offs in zip(chunk, enc["offset_mapping"]):
                if offs:
                    out[i].append(f"{FIELD_LABEL[f]}: {texts[i][:offs[-1][1]]}")
    return [" | ".join(parts) for parts in out]


def pick_amp(mode: str, device: str):
    """auto: L4/A100 등은 bf16, T4/P100(Kaggle)은 fp16, CPU는 끔. fp16이면 학습 때 GradScaler를 쓴다."""
    import torch as _t
    if device != "cuda" or mode == "fp32":
        return None
    if mode == "bf16" or (mode == "auto" and _t.cuda.is_bf16_supported()):
        return _t.bfloat16
    return _t.float16


def tokenize_pairs(tok, queries, docs, max_len: int, d_words: int, device):
    """리뷰를 첫 문장, 상품을 둘째 문장으로. 길면 긴 쪽(대개 리뷰)부터 잘린다."""
    t = tok(queries, [cut_words(d, d_words) for d in docs], max_length=max_len,
            truncation="longest_first", padding=True, return_tensors="pt")
    return {k: v.to(device) for k, v in t.items()}


@torch.no_grad()
def score_candidates(model, tok, q_texts, cand_rows, d_texts, K: int, max_len: int, d_words: int,
                     bs: int, device: str, amp=None, log_every: int = 200):
    """query i의 후보 cand_rows[i, :K]마다 점수를 매겨 (n, K) 배열로 돌려준다."""
    import time
    model.eval()
    n = len(q_texts)
    out = np.zeros((n, K), dtype=np.float32)
    pairs = [(i, j) for i in range(n) for j in range(K)]
    t0 = time.time()
    for s in range(0, len(pairs), bs):
        chunk = pairs[s:s + bs]
        enc = tokenize_pairs(tok, [q_texts[i] for i, _ in chunk],
                             [d_texts[cand_rows[i, j]] for i, j in chunk], max_len, d_words, device)
        with torch.autocast(device_type="cuda", dtype=amp, enabled=amp is not None and device == "cuda"):
            sc = model(**enc)
        for (i, j), v in zip(chunk, sc.float().cpu().numpy()):
            out[i, j] = v
        step = s // bs + 1
        if log_every and step % log_every == 0:
            done = s + len(chunk)
            print(f"    scored {done:,}/{len(pairs):,} pairs ({time.time() - t0:.0f}s, "
                  f"eta {(time.time() - t0) / done * (len(pairs) - done):.0f}s)", flush=True)
    return out


@torch.no_grad()
def score_candidates_per_review(model, tok, reviews, cand_rows, d_texts, K: int, max_len: int, d_words: int,
                                bs: int, device: str, amp=None, log_every: int = 500):
    """리뷰별 점수: query i의 후보 j와 리뷰 r마다 [리뷰 r + 상품 j]를 점수 매겨 (n, K, R) 배열로 돌려준다.

    reviews: query마다 리뷰 텍스트 R개(=5)의 리스트. 모든 쌍을 미리 만들지 않고 bs개씩 흘려보낸다.
    """
    import time
    model.eval()
    n, R = len(reviews), len(reviews[0])
    out = np.zeros((n, K, R), dtype=np.float32)
    buf, done, step, t0 = [], 0, 0, time.time()
    total = n * K * R

    def flush():
        nonlocal buf, done, step
        if not buf:
            return
        enc = tokenize_pairs(tok, [b[3] for b in buf], [b[4] for b in buf], max_len, d_words, device)
        with torch.autocast(device_type="cuda", dtype=amp, enabled=amp is not None and device == "cuda"):
            sc = model(**enc).float().cpu().numpy()
        for (i, j, r, _, _), v in zip(buf, sc):
            out[i, j, r] = v
        done += len(buf); step += 1; buf = []
        if log_every and step % log_every == 0:
            print(f"    scored {done:,}/{total:,} pairs ({time.time() - t0:.0f}s, "
                  f"eta {(time.time() - t0) / done * (total - done):.0f}s)", flush=True)

    for i in range(n):
        for j in range(K):
            d = d_texts[cand_rows[i, j]]
            for r in range(R):
                buf.append((i, j, r, reviews[i][r], d))
            if len(buf) >= bs:
                flush()
    flush()
    return out


@torch.no_grad()
def score_pairs(model, tok, pairs, max_len: int, d_words: int, bs: int, device: str, amp=None, log_every: int = 1000):
    """pairs: [(리뷰 텍스트, 상품 텍스트)] -> 점수 배열. 진행 상황은 개수만 출력한다 (텍스트 출력 없음)."""
    import time
    model.eval()
    out = np.zeros(len(pairs), dtype=np.float32)
    t0 = time.time()
    for s in range(0, len(pairs), bs):
        chunk = pairs[s:s + bs]
        enc = tokenize_pairs(tok, [c[0] for c in chunk], [c[1] for c in chunk], max_len, d_words, device)
        with torch.autocast(device_type="cuda", dtype=amp, enabled=amp is not None and device == "cuda"):
            out[s:s + len(chunk)] = model(**enc).float().cpu().numpy()
        if log_every and (s // bs + 1) % log_every == 0:
            done = s + len(chunk)
            print(f"    scored {done:,}/{len(pairs):,} pairs ({time.time() - t0:.0f}s, "
                  f"eta {(time.time() - t0) / done * (len(pairs) - done):.0f}s)", flush=True)
    return out
