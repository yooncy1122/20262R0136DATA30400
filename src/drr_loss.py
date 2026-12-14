"""Discriminative review-aware ranking objective."""

import torch
import torch.nn.functional as F


def drr_loss(
    logits,
    margins=None,
    mode="control",
    alpha=0.5,
    rho=0.5,
    tau=0.1,
):
    """
    logits: [batch, candidates, reviews]
    margins: [batch, reviews]
    Candidate index 0 is always the gold item.
    """

    assert logits.ndim == 3
    assert mode in {"control", "uniform", "information"}
    assert alpha >= 0
    assert 0 <= rho <= 1
    assert tau > 0

    logits = logits.float()

    B, G, R = logits.shape

    target = torch.zeros(
        B,
        dtype=torch.long,
        device=logits.device,
    )

    # 기존 query-level ranking loss
    query_logits = logits.mean(dim=2)

    loss_q = F.cross_entropy(
        query_logits,
        target,
    )

    if mode == "control":
        return loss_q, {
            "query_loss": loss_q.detach(),
            "review_loss": loss_q.detach().new_zeros(()),
        }

    # [B, G, R] -> [B, R, G]
    review_logits = logits.transpose(1, 2)

    # 각 리뷰에서 gold candidate의 negative log probability
    individual_losses = -F.log_softmax(
        review_logits,
        dim=-1,
    )[:, :, 0]

    if mode == "uniform":

        weights = torch.full(
            (B, R),
            1.0 / R,
            dtype=logits.dtype,
            device=logits.device,
        )

    else:

        assert margins is not None
        assert margins.shape == (B, R)
        assert torch.isfinite(margins).all()

        margins = margins.detach().float()

        weights = (
            (1.0 - rho) / R
            + rho * F.softmax(
                margins / tau,
                dim=1,
            )
        )

    loss_r = (
        weights * individual_losses
    ).sum(dim=1).mean()

    total = loss_q + alpha * loss_r

    return total, {
        "query_loss": loss_q.detach(),
        "review_loss": loss_r.detach(),
        "max_weight": weights.max(dim=1).values.mean(),
        "effective_reviews": (
            1.0 / weights.square().sum(dim=1)
        ).mean(),
    }
