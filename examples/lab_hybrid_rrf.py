"""Lab: hybrid search = BM25 (từ khóa) + 'dense' (ngữ nghĩa) hợp nhất bằng Reciprocal Rank Fusion.
LƯU Ý: 'dense' ở đây là MÔ PHỎNG bằng từ điển khái niệm để chạy offline, không phải embedding thật.
Mục đích: thấy vì sao hai cách truy xuất mắc lỗi khác nhau và vì sao hợp nhất có ích.
Chạy: python lab_hybrid_rrf.py
"""

from __future__ import annotations

import math

from lab_bm25 import BM25
from lab_retrieval_metrics import hit_at_k, mean, reciprocal_rank

DOCS = [
    "Hướng dẫn đặt lại mật khẩu khi quên thông tin đăng nhập",
    "Mã lỗi ERR-4021 nghĩa là phiên đăng nhập hết hạn, cần đăng nhập lại",
    "Mã lỗi ERR-5090 xảy ra khi máy chủ thanh toán không phản hồi",
    "Chính sách hoàn tiền trong vòng 14 ngày kể từ ngày mua",
    "Cách xuất hóa đơn điện tử cho đơn hàng đã thanh toán",
    "Quy trình xóa vĩnh viễn tài khoản và dữ liệu cá nhân",
    "Cài đặt xác thực hai lớp để bảo vệ tài khoản",
    "Thời gian giao hàng dự kiến từ 2 đến 5 ngày làm việc",
]
# (câu hỏi, tập id tài liệu đúng)
QUERIES = [
    ("ERR-4021 là gì", {1}),
    ("lấy lại quyền truy cập khi mất thông tin xác thực", {0}),
    ("xin tiền lại nếu không hài lòng", {3}),
    ("xóa dữ liệu của tôi", {5}),
    ("hóa đơn VAT cho đơn hàng", {4}),
    ("mã ERR-5090", {2}),
]
CONCEPTS = {
    "CRED": [
        "mật khẩu",
        "thông tin đăng nhập",
        "quyền truy cập",
        "thông tin xác thực",
        "mã bí mật",
    ],
    "RESET": ["đặt lại", "lấy lại", "khôi phục"],
    "REFUND": ["hoàn tiền", "xin tiền lại", "trả lại tiền"],
    "DELETE": ["xóa"],
    "DATA": ["dữ liệu"],
    "INVOICE": ["hóa đơn"],
    "DELIVERY": ["giao hàng", "vận chuyển"],
    "SECURITY": ["xác thực hai lớp", "bảo vệ"],
}
NAMES = sorted(CONCEPTS)


def concept_vector(text: str) -> list[float]:
    t = text.lower()
    return [float(sum(t.count(p) for p in CONCEPTS[c])) for c in NAMES]


def cosine(a: list[float], b: list[float]) -> float:
    na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(x * x for x in b))
    return sum(x * y for x, y in zip(a, b)) / (na * nb) if na and nb else 0.0


def dense_rank(query: str, docs: list[str]) -> list[int]:
    q = concept_vector(query)
    scored = [(i, cosine(q, concept_vector(d))) for i, d in enumerate(docs)]
    return [i for i, s in sorted(scored, key=lambda x: (-x[1], x[0])) if s > 0]


def bm25_rank(query: str, docs: list[str]) -> list[int]:
    return [i for i, _ in BM25(docs, fold_accents=True).search(query, len(docs))]


def rrf(rankings: list[list[int]], k: int = 60) -> list[int]:
    """Reciprocal Rank Fusion: không cần chuẩn hóa điểm của các hệ khác thang đo, chỉ dùng thứ hạng."""
    scores: dict[int, float] = {}
    for ranking in rankings:
        for pos, doc in enumerate(ranking, start=1):
            scores[doc] = scores.get(doc, 0.0) + 1.0 / (k + pos)
    return [d for d, _ in sorted(scores.items(), key=lambda x: (-x[1], x[0]))]


def report() -> dict[str, dict[str, float]]:
    systems = {
        "bm25": bm25_rank,
        "dense": dense_rank,
        "hybrid": lambda q, d: rrf([bm25_rank(q, d), dense_rank(q, d)]),
    }
    out = {}
    for name, fn in systems.items():
        ranks = [fn(q, DOCS) for q, _ in QUERIES]
        out[name] = {
            "hit@1": mean([hit_at_k(r, rel, 1) for r, (_, rel) in zip(ranks, QUERIES)]),
            "mrr": round(mean([reciprocal_rank(r, rel) for r, (_, rel) in zip(ranks, QUERIES)]), 3),
        }
    return out


if __name__ == "__main__":
    for name, metrics in report().items():
        print(f"{name:<7}", metrics)
    for q, rel in QUERIES:
        print(
            f"\n{q!r} đúng={sorted(rel)}  bm25={bm25_rank(q, DOCS)[:3]}  "
            f"dense={dense_rank(q, DOCS)[:3]}  hybrid={rrf([bm25_rank(q, DOCS), dense_rank(q, DOCS)])[:3]}"
        )
