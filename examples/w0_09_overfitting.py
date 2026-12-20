"""Minh họa overfitting bằng k-NN trên dữ liệu có nhiễu (chỉ dùng thư viện chuẩn).
k=1 'học thuộc' tập huấn luyện: điểm train gần tuyệt đối nhưng điểm test thấp hơn.
Chạy: python w0_09_overfitting.py
"""
from __future__ import annotations

import random


def make_data(n: int, rng: random.Random, noise: float = 0.2):
    """Hai lớp phân tách bởi đường x + y = 1; `noise` là tỷ lệ nhãn bị đảo (nhiễu thật)."""
    rows = []
    for _ in range(n):
        x, y = rng.random(), rng.random()
        label = int(x + y > 1)
        if rng.random() < noise:
            label = 1 - label
        rows.append(((x, y), label))
    return rows


def knn_predict(train, point, k: int) -> int:
    ranked = sorted(train, key=lambda r: (r[0][0] - point[0]) ** 2 + (r[0][1] - point[1]) ** 2)
    votes = sum(label for _, label in ranked[:k])
    return int(votes * 2 > k)


def accuracy(train, data, k: int) -> float:
    return sum(knn_predict(train, p, k) == y for p, y in data) / len(data)


def run(seed: int = 0, ks=(1, 3, 9, 25, 61)):
    rng = random.Random(seed)
    train, test = make_data(150, rng), make_data(600, rng)
    return {k: (accuracy(train, train, k), accuracy(train, test, k)) for k in ks}


if __name__ == "__main__":
    print(f"{'k':>3} {'train':>7} {'test':>7}  (k nhỏ = mô hình 'nhớ' cả nhiễu)")
    for k, (tr, te) in run().items():
        print(f"{k:>3} {tr:7.2f} {te:7.2f}  chênh {tr - te:+.2f}")
