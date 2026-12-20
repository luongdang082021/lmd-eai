"""Các metric đánh giá truy xuất, viết từ đầu. `ranked` là danh sách id theo thứ tự xếp hạng,
`relevant` là tập id đúng. Hiểu công thức trước khi dùng thư viện."""

from __future__ import annotations

import math
from collections.abc import Sequence


def hit_at_k(ranked: Sequence, relevant: set, k: int) -> float:
    """1 nếu có ít nhất một kết quả đúng trong top-k."""
    return float(any(r in relevant for r in ranked[:k]))


def recall_at_k(ranked: Sequence, relevant: set, k: int) -> float:
    return len(set(ranked[:k]) & relevant) / len(relevant) if relevant else 0.0


def precision_at_k(ranked: Sequence, relevant: set, k: int) -> float:
    return sum(r in relevant for r in ranked[:k]) / k


def reciprocal_rank(ranked: Sequence, relevant: set) -> float:
    for pos, r in enumerate(ranked, start=1):
        if r in relevant:
            return 1 / pos
    return 0.0


def ndcg_at_k(ranked: Sequence, gains: dict, k: int) -> float:
    """gains: id -> mức liên quan (0,1,2...). nDCG thưởng việc đặt tài liệu tốt ở vị trí cao."""
    dcg = sum(gains.get(r, 0) / math.log2(i + 2) for i, r in enumerate(ranked[:k]))
    ideal = sorted(gains.values(), reverse=True)[:k]
    idcg = sum(g / math.log2(i + 2) for i, g in enumerate(ideal))
    return dcg / idcg if idcg else 0.0


def mean(values: Sequence[float]) -> float:
    return sum(values) / len(values) if values else 0.0


if __name__ == "__main__":
    ranked, relevant = ["d3", "d1", "d7", "d2"], {"d1", "d2"}
    print("hit@1", hit_at_k(ranked, relevant, 1), "| hit@2", hit_at_k(ranked, relevant, 2))
    print(
        "recall@3",
        recall_at_k(ranked, relevant, 3),
        "| precision@3",
        round(precision_at_k(ranked, relevant, 3), 3),
    )
    print(
        "RR",
        reciprocal_rank(ranked, relevant),
        "| nDCG@4",
        round(ndcg_at_k(ranked, {"d1": 2, "d2": 1}, 4), 3),
    )
