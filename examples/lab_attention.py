"""Lab: attention thu nhỏ bằng thư viện chuẩn.
Mỗi token có vector truy vấn (Q), khóa (K), giá trị (V). Trọng số = softmax(Q.K / sqrt(d)).
Đầu ra của token = tổng có trọng số của V. Có 'mặt nạ nhân quả' như model sinh văn bản:
token chỉ nhìn được token đứng trước nó. Chạy: python lab_attention.py
"""
from __future__ import annotations

import math


def softmax(xs: list[float]) -> list[float]:
    peak = max(xs)
    exps = [math.exp(x - peak) for x in xs]
    total = sum(exps)
    return [e / total for e in exps]


def dot(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def attention(q, k, v, causal: bool = True):
    """q, k, v: danh sách vector (mỗi token một vector). Trả (đầu ra, ma trận trọng số)."""
    d = len(q[0])
    outputs, weights = [], []
    for i, qi in enumerate(q):
        limit = i + 1 if causal else len(k)
        scores = [dot(qi, kj) / math.sqrt(d) for kj in k[:limit]]
        w = softmax(scores) + [0.0] * (len(k) - limit)
        weights.append(w)
        outputs.append([sum(w[j] * v[j][c] for j in range(len(v))) for c in range(len(v[0]))])
    return outputs, weights


TOKENS = ["Mèo", "đuổi", "chuột", "vì", "nó", "đói"]
# Vector minh họa do ta tự đặt (không phải model thật): chiều 0 ~ 'động vật', chiều 1 ~ 'hành động'.
EMB = {
    "Mèo": [1.0, 0.0], "đuổi": [0.0, 1.0], "chuột": [0.9, 0.1],
    "vì": [0.1, 0.1], "nó": [1.0, 0.2], "đói": [0.2, 0.8],
}


def show(causal: bool = True) -> None:
    x = [EMB[t] for t in TOKENS]
    _, w = attention(x, x, x, causal=causal)
    print("nhìn vào ->", " ".join(f"{t:>6}" for t in TOKENS))
    for t, row in zip(TOKENS, w):
        print(f"{t:>10}  ", " ".join(f"{p:6.2f}" for p in row))


if __name__ == "__main__":
    print("Có mặt nạ nhân quả (giống model sinh văn bản):")
    show(True)
    print("\nKhông mặt nạ (giống encoder):")
    show(False)
    print("\nLưu ý: ở đây Q=K=V=vector gốc (không có phép chiếu học được). 'nó' chú ý nhiều tới "
          "'Mèo', 'chuột' và chính nó vì vector gần nhau, ít tới 'đuổi', 'vì'. "
          "Model thật học các phép chiếu Q, K, V riêng nên mô hình hóa được quan hệ tinh vi hơn nhiều.")
