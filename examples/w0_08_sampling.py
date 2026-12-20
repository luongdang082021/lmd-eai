"""Tuần 0 - Mô phỏng bước chọn token kế tiếp: softmax, temperature, top-p.
Logit dưới đây là số giả lập cho 5 token ứng viên, không lấy từ model thật.
Chạy: python w0_08_sampling.py
"""

from __future__ import annotations

import math
import random
from collections import Counter

TOKENS = ["Hà", "Sài", "Đà", "Huế", "Cần"]
LOGITS = [3.0, 2.5, 1.0, 0.2, -1.0]


def softmax(logits: list[float], temperature: float = 1.0) -> list[float]:
    """p_i = exp(z_i / T) / sum_j exp(z_j / T). Trừ max để tránh tràn số."""
    if temperature <= 0:
        raise ValueError("temperature phải > 0 (T -> 0 tương đương chọn token lớn nhất)")
    scaled = [z / temperature for z in logits]
    peak = max(scaled)
    exps = [math.exp(z - peak) for z in scaled]
    total = sum(exps)
    return [e / total for e in exps]


def top_p_filter(probs: list[float], p: float) -> list[float]:
    """Giữ nhóm token nhỏ nhất có tổng xác suất >= p rồi chuẩn hóa lại."""
    order = sorted(range(len(probs)), key=lambda i: -probs[i])
    keep, cumulative = set(), 0.0
    for i in order:
        keep.add(i)
        cumulative += probs[i]
        if cumulative >= p:
            break
    mass = sum(probs[i] for i in keep)
    return [probs[i] / mass if i in keep else 0.0 for i in range(len(probs))]


def sample(probs: list[float], rng: random.Random) -> int:
    return rng.choices(range(len(probs)), weights=probs, k=1)[0]


def entropy(probs: list[float]) -> float:
    """Entropy (bit): càng cao thì phân bố càng 'phân vân'."""
    return -sum(p * math.log2(p) for p in probs if p > 0)


def histogram(probs: list[float], n: int = 2000, seed: int = 0) -> dict[str, float]:
    rng = random.Random(seed)
    counts = Counter(TOKENS[sample(probs, rng)] for _ in range(n))
    return {t: round(counts[t] / n, 3) for t in TOKENS}


if __name__ == "__main__":
    for t in (0.2, 1.0, 2.0):
        probs = softmax(LOGITS, t)
        print(
            f"T={t}: " + ", ".join(f"{tok}={p:.2f}" for tok, p in zip(TOKENS, probs)),
            f"| entropy={entropy(probs):.2f} bit",
        )
    base = softmax(LOGITS, 1.0)
    print("top_p=0.8:", [round(p, 2) for p in top_p_filter(base, 0.8)])
    print("Lấy mẫu 2000 lần với T=1:", histogram(base))
