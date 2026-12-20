"""Tuần 0 - Python cho kỹ sư AI: dataclass, typing, generator, context manager, asyncio, logging.
Chạy: python w0_07_python_for_ai.py   (không cần mạng, không cần API key)
"""

from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from dataclasses import asdict, dataclass

log = logging.getLogger("w0")
ALLOWED_ROLES = {"system", "user", "assistant", "tool"}


@dataclass(frozen=True)
class Message:
    """Một tin nhắn trong hội thoại. frozen=True: tạo xong không sửa được -> ít lỗi bất ngờ."""

    role: str
    content: str

    def __post_init__(self) -> None:
        if self.role not in ALLOWED_ROLES:
            raise ValueError(f"role không hợp lệ: {self.role!r}")
        if not self.content.strip():
            raise ValueError("content rỗng")


def to_api_messages(messages: Iterable[Message]) -> list[dict[str, str]]:
    return [asdict(m) for m in messages]


def batched(items: list[str], size: int) -> Iterator[list[str]]:
    """Generator: chia danh sách thành lô, không tạo trước toàn bộ lô trong bộ nhớ."""
    if size <= 0:
        raise ValueError("size phải > 0")
    for start in range(0, len(items), size):
        yield items[start : start + size]


@contextmanager
def timer(label: str):
    """Context manager: đo thời gian một khối lệnh, luôn ghi log kể cả khi có lỗi."""
    start = time.perf_counter()
    try:
        yield
    finally:
        log.info("%s: %.1f ms", label, (time.perf_counter() - start) * 1000)


async def fake_embed(text: str, delay: float = 0.01) -> list[float]:
    """Giả lập một lời gọi API chậm (I/O bound)."""
    await asyncio.sleep(delay)
    return [float(len(text)), float(text.count(" "))]


async def embed_many(texts: list[str], concurrency: int = 4) -> list[list[float]]:
    """Gọi song song nhưng giới hạn số yêu cầu đồng thời bằng Semaphore (tránh 429)."""
    gate = asyncio.Semaphore(concurrency)

    async def one(text: str) -> list[float]:
        async with gate:
            return await fake_embed(text)

    return await asyncio.gather(*(one(t) for t in texts))  # giữ nguyên thứ tự đầu vào


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    msgs = [Message("system", "Bạn là trợ lý."), Message("user", "Xin chào")]
    print(to_api_messages(msgs))
    try:
        Message("robot", "x")
    except ValueError as error:
        print("Bắt lỗi sớm:", error)

    texts = [f"đoạn văn số {i}" for i in range(10)]
    print([len(b) for b in batched(texts, 4)])
    with timer("embed 10 đoạn, 4 luồng"):
        vectors = asyncio.run(embed_many(texts))
    print(len(vectors), "vector; đầu tiên:", vectors[0])


if __name__ == "__main__":
    main()
