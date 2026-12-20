"""BM25 viết từ đầu (stdlib) - dùng cho các lab chunking và hybrid search."""

from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter


def tokenize(text: str, fold_accents: bool = False) -> list[str]:
    """Tách từ đơn giản. fold_accents=True bỏ dấu tiếng Việt để chịu được lỗi gõ thiếu dấu."""
    text = text.lower()
    if fold_accents:
        text = unicodedata.normalize("NFD", text).replace("đ", "d")
        text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return re.findall(r"\w+", text)


class BM25:
    def __init__(
        self, docs: list[str], k1: float = 1.5, b: float = 0.75, fold_accents: bool = False
    ):
        self.k1, self.b, self.fold = k1, b, fold_accents
        self.tokens = [tokenize(d, fold_accents) for d in docs]
        self.tf = [Counter(t) for t in self.tokens]
        self.lengths = [len(t) for t in self.tokens]
        self.avg = sum(self.lengths) / max(len(docs), 1)
        df: Counter[str] = Counter()
        for t in self.tokens:
            df.update(set(t))
        n = len(docs)
        # IDF dạng Lucene/BM25+ (luôn >= 0) để từ rất phổ biến không cho điểm âm
        self.idf = {w: math.log(1 + (n - c + 0.5) / (c + 0.5)) for w, c in df.items()}

    def score(self, query: str, i: int) -> float:
        total = 0.0
        for w in tokenize(query, self.fold):
            f = self.tf[i].get(w, 0)
            if not f:
                continue
            norm = f + self.k1 * (1 - self.b + self.b * self.lengths[i] / (self.avg or 1))
            total += self.idf[w] * f * (self.k1 + 1) / norm
        return total

    def search(self, query: str, k: int = 3) -> list[tuple[int, float]]:
        scored = [(i, self.score(query, i)) for i in range(len(self.tokens))]
        ranked = sorted((s for s in scored if s[1] > 0), key=lambda x: (-x[1], x[0]))
        return ranked[:k]


if __name__ == "__main__":
    docs = [
        "nghỉ phép năm có lương 12 ngày",
        "quy định công tác phí và hoàn ứng",
        "làm việc từ xa tối đa hai ngày mỗi tuần",
    ]
    print(BM25(docs).search("bao nhiêu ngày nghỉ phép", 2))
