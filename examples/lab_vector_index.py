"""Lab: chỉ mục vector từ đầu. Tìm chính xác (brute force) và tìm gần đúng kiểu IVF
(chia vector vào các cụm, chỉ tìm ở vài cụm gần nhất). Cho thấy đánh đổi recall - tốc độ của ANN.
Chạy: python lab_vector_index.py   (stdlib, vài giây)
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field

NOISE = 1.6  # dữ liệu "nhiễu": cụm chồng lấn nhau, giống embedding thật hơn


def normalize(v: list[float]) -> list[float]:
    n = math.sqrt(sum(x * x for x in v))
    return [x / n for x in v] if n else v


def dot(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


@dataclass
class FlatIndex:
    """Chính xác: so sánh với MỌI vector. O(N*d) mỗi truy vấn. Metric: tích vô hướng trên vector đã chuẩn hóa = cosine."""

    vectors: list[list[float]] = field(default_factory=list)
    ids: list[str] = field(default_factory=list)
    comparisons: int = 0

    def add(self, item_id: str, vector: list[float]) -> None:
        self.ids.append(item_id)
        self.vectors.append(normalize(vector))

    def search(self, query: list[float], k: int = 5) -> list[tuple[str, float]]:
        q = normalize(query)
        self.comparisons += len(self.vectors)
        scored = sorted(((dot(q, v), i) for i, v in enumerate(self.vectors)), reverse=True)[:k]
        return [(self.ids[i], round(s, 4)) for s, i in scored]


class IVFIndex:
    """Gần đúng: k-means chia thành `n_lists` cụm; truy vấn chỉ xét `nprobe` cụm có tâm gần nhất."""

    def __init__(self, n_lists: int = 16, seed: int = 0):
        self.n_lists, self.rng = n_lists, random.Random(seed)
        self.centroids: list[list[float]] = []
        self.lists: list[list[int]] = []
        self.vectors: list[list[float]] = []
        self.ids: list[str] = []
        self.comparisons = 0

    def build(self, items: list[tuple[str, list[float]]], iterations: int = 8) -> None:
        self.ids = [i for i, _ in items]
        self.vectors = [normalize(v) for _, v in items]
        self.centroids = [list(c) for c in self.rng.sample(self.vectors, self.n_lists)]
        for _ in range(iterations):
            groups: list[list[int]] = [[] for _ in self.centroids]
            for idx, v in enumerate(self.vectors):
                groups[
                    max(range(len(self.centroids)), key=lambda c: dot(v, self.centroids[c]))
                ].append(idx)
            for c, members in enumerate(groups):
                if members:
                    self.centroids[c] = normalize(
                        [
                            sum(self.vectors[m][d] for m in members) / len(members)
                            for d in range(len(self.vectors[0]))
                        ]
                    )
        self.lists = groups

    def search(self, query: list[float], k: int = 5, nprobe: int = 2) -> list[tuple[str, float]]:
        q = normalize(query)
        order = sorted(range(len(self.centroids)), key=lambda c: -dot(q, self.centroids[c]))[
            :nprobe
        ]
        candidates = [m for c in order for m in self.lists[c]]
        self.comparisons += len(self.centroids) + len(candidates)
        scored = sorted(((dot(q, self.vectors[m]), m) for m in candidates), reverse=True)[:k]
        return [(self.ids[m], round(s, 4)) for s, m in scored]


def make_data(n: int = 2000, dim: int = 16, clusters: int = 20, seed: int = 1):
    rng = random.Random(seed)
    centers = [[rng.gauss(0, 1) for _ in range(dim)] for _ in range(clusters)]
    return (
        [(f"d{i}", [x + rng.gauss(0, NOISE) for x in centers[i % clusters]]) for i in range(n)],
        rng,
        centers,
    )


def recall_at_k(exact: list[str], approx: list[str]) -> float:
    return len(set(exact) & set(approx)) / len(exact)


if __name__ == "__main__":
    items, rng, centers = make_data()
    flat = FlatIndex()
    for item_id, vec in items:
        flat.add(item_id, vec)
    ivf = IVFIndex(n_lists=20)
    ivf.build(items)
    queries = [
        [x + rng.gauss(0, NOISE) for x in centers[rng.randrange(len(centers))]] for _ in range(50)
    ]
    truth = [[i for i, _ in flat.search(q, 10)] for q in queries]
    flat_cost = flat.comparisons / len(queries)
    print(f"Chính xác: {flat_cost:.0f} phép so sánh/truy vấn")
    for nprobe in (1, 2, 4, 8):
        ivf.comparisons = 0
        recalls = [
            recall_at_k(t, [i for i, _ in ivf.search(q, 10, nprobe)])
            for t, q in zip(truth, queries)
        ]
        cost = ivf.comparisons / len(queries)
        print(
            f"IVF nprobe={nprobe}: recall@10 = {sum(recalls) / len(recalls):.2f}, "
            f"{cost:.0f} phép so sánh/truy vấn ({cost / flat_cost:.0%} của chính xác)"
        )
