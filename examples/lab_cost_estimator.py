"""Lab: ước tính chi phí và độ trễ cho ứng dụng LLM/RAG.
GIÁ TRONG VÍ DỤ LÀ SỐ GIẢ ĐỊNH để minh họa cách tính. Luôn lấy giá hiện hành từ trang giá chính thức.
Chạy: python lab_cost_estimator.py
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Price:
    """Giá theo 1 triệu token (đơn vị tiền tùy bạn, miễn nhất quán)."""

    input: float
    output: float
    cached_input: float | None = None  # giá token đầu vào trúng cache (nếu nhà cung cấp có)


def request_cost(
    prompt_tokens: int, completion_tokens: int, price: Price, cached_tokens: int = 0
) -> float:
    if cached_tokens > prompt_tokens:
        raise ValueError("cached_tokens không thể lớn hơn prompt_tokens")
    cached_rate = price.cached_input if price.cached_input is not None else price.input
    fresh = prompt_tokens - cached_tokens
    return (
        fresh * price.input + cached_tokens * cached_rate + completion_tokens * price.output
    ) / 1e6


def rag_prompt_tokens(
    question: int, system: int, k: int, chunk_tokens: int, history: int = 0
) -> int:
    """Token đầu vào của một lượt RAG: câu hỏi + system + k đoạn + lịch sử hội thoại."""
    return question + system + k * chunk_tokens + history


def monthly(
    requests_per_day: int,
    prompt_tokens: int,
    completion_tokens: int,
    price: Price,
    cache_share: float = 0.0,
    days: int = 30,
) -> float:
    """cache_share: tỷ lệ token đầu vào trúng cache (0..1)."""
    cached = int(prompt_tokens * cache_share)
    return requests_per_day * days * request_cost(prompt_tokens, completion_tokens, price, cached)


def latency_estimate(
    prompt_tokens: int,
    completion_tokens: int,
    ttft_base: float = 0.4,
    prefill_tps: float = 5000.0,
    decode_tps: float = 60.0,
) -> dict[str, float]:
    """Mô hình thô: TTFT ~ nền + prefill; tổng ~ TTFT + sinh token. Số liệu là giả định, hãy đo thật."""
    ttft = ttft_base + prompt_tokens / prefill_tps
    return {"ttft_s": round(ttft, 2), "total_s": round(ttft + completion_tokens / decode_tps, 2)}


if __name__ == "__main__":
    demo = Price(input=0.50, output=2.00, cached_input=0.25)  # GIẢ ĐỊNH
    for k, chunk in [(3, 300), (5, 300), (10, 500)]:
        pt = rag_prompt_tokens(question=40, system=300, k=k, chunk_tokens=chunk, history=400)
        per_request = request_cost(pt, 300, demo)
        print(
            f"k={k:>2}, chunk={chunk}: {pt:>5} token vào | {per_request:.5f}/request | "
            f"{monthly(2000, pt, 300, demo):.1f}/tháng | {latency_estimate(pt, 300)}"
        )
    print(
        "Cache 60% đầu vào (k=10):",
        round(monthly(2000, 5700, 300, demo, cache_share=0.6), 1),
        "/tháng",
    )
