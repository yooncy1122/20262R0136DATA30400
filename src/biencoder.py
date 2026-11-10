"""Bi-encoder (리뷰 인코더 = 상품 인코더, 가중치 공유) + InfoNCE 학습용 유틸.

- 문장 벡터: 토큰 벡터의 masked mean pooling (contriever 방식) 후 L2 정규화
- 점수: 코사인 유사도 / temperature
"""
import numpy as np
import torch
import torch.nn.functional as F
from torch import nn


def pick_device():
    if torch.cuda.is_available():
        return "cuda"
    if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        return "mps"
    return "cpu"


class BiEncoder(nn.Module):
    def __init__(self, model_name_or_path: str, grad_ckpt: bool = False):
        super().__init__()
        from transformers import AutoModel
        self.enc = AutoModel.from_pretrained(model_name_or_path)
        if grad_ckpt:
            self.enc.gradient_checkpointing_enable()

    def forward(self, input_ids, attention_mask):
        h = self.enc(input_ids=input_ids, attention_mask=attention_mask).last_hidden_state
        m = attention_mask.unsqueeze(-1).to(h.dtype)
        v = (h * m).sum(1) / m.sum(1).clamp(min=1e-9)
        return F.normalize(v.float(), dim=-1)


def info_nce(q, d, tau: float, symmetric: bool = False):
    """q: (B, H), d: (B + B*n_hard, H) 정규화 벡터.

    i번째 query의 정답은 i번째 doc. 나머지 doc(다른 query의 정답 + hard negative)은 모두 오답.
    """
    B = len(q)
    logits = q @ d.T / tau
    labels = torch.arange(B, device=q.device)
    loss = F.cross_entropy(logits, labels)
    if symmetric:   # 상품 -> 리뷰 방향은 정답 상품 B개만 사용
        loss = (loss + F.cross_entropy(logits[:, :B].T, labels)) / 2
    return loss


@torch.no_grad()
def encode(model, tokenizer, texts, max_len: int, batch_size: int, device: str, amp_dtype=None):
    """길이순으로 정렬해 배치 패딩을 줄인 뒤 원래 순서로 되돌린다."""
    model.eval()
    order = np.argsort([-len(t) for t in texts], kind="stable")
    out = np.zeros((len(texts), model.enc.config.hidden_size), dtype=np.float32)
    for s in range(0, len(texts), batch_size):
        idx = order[s:s + batch_size]
        tok = tokenizer([texts[i] for i in idx], max_length=max_len, truncation=True,
                        padding=True, return_tensors="pt").to(device)
        with torch.autocast(device_type="cuda", dtype=amp_dtype, enabled=amp_dtype is not None and device == "cuda"):
            v = model(tok["input_ids"], tok["attention_mask"])
        out[idx] = v.float().cpu().numpy()
    return out
