"""Lab: retry với exponential backoff + jitter, token bucket, circuit breaker.
Các lớp nhận `clock`/`sleep`/`rng` để kiểm thử được mà không phải chờ thật.
Chạy: python lab_resilience.py
"""

from __future__ import annotations

import random
import time
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")


class TransientError(Exception):
    """Lỗi tạm thời: đáng thử lại (429, 5xx, timeout)."""


class PermanentError(Exception):
    """Lỗi vĩnh viễn: thử lại vô ích (400, 401, 404)."""


def backoff_delay(
    attempt: int, base: float = 0.5, cap: float = 30.0, rng: random.Random | None = None
) -> float:
    """Full jitter: ngẫu nhiên trong [0, min(cap, base * 2**attempt)]. Tránh mọi client thử lại cùng lúc."""
    rng = rng or random.Random()
    return rng.uniform(0, min(cap, base * 2**attempt))


def retry(
    fn: Callable[[], T],
    retries: int = 4,
    base: float = 0.5,
    cap: float = 30.0,
    sleep: Callable[[float], None] = time.sleep,
    rng: random.Random | None = None,
) -> T:
    """Chỉ thử lại TransientError. PermanentError và lỗi lạ được ném ra ngay."""
    for attempt in range(retries + 1):
        try:
            return fn()
        except TransientError:
            if attempt == retries:
                raise
            sleep(backoff_delay(attempt, base, cap, rng))
    raise AssertionError("không tới được")


class TokenBucket:
    """Giới hạn tốc độ: `rate` token/giây, chứa tối đa `capacity` token (cho phép burst)."""

    def __init__(self, rate: float, capacity: float, clock: Callable[[], float] = time.monotonic):
        self.rate, self.capacity, self.clock = rate, capacity, clock
        self.tokens, self.updated = capacity, clock()

    def allow(self, cost: float = 1.0) -> bool:
        now = self.clock()
        self.tokens = min(self.capacity, self.tokens + (now - self.updated) * self.rate)
        self.updated = now
        if self.tokens >= cost:
            self.tokens -= cost
            return True
        return False


class CircuitBreaker:
    """Sau `threshold` lỗi liên tiếp thì 'mở mạch' trong `cooldown` giây: fail nhanh thay vì dồn thêm tải."""

    def __init__(
        self,
        threshold: int = 3,
        cooldown: float = 10.0,
        clock: Callable[[], float] = time.monotonic,
    ):
        self.threshold, self.cooldown, self.clock = threshold, cooldown, clock
        self.failures, self.opened_at = 0, None

    @property
    def state(self) -> str:
        if self.opened_at is None:
            return "closed"
        return "half-open" if self.clock() - self.opened_at >= self.cooldown else "open"

    def call(self, fn: Callable[[], T]) -> T:
        if self.state == "open":
            raise RuntimeError("circuit open: bỏ qua lời gọi")
        try:
            result = fn()
        except Exception:
            self.failures += 1
            if self.failures >= self.threshold or self.state == "half-open":
                self.opened_at = self.clock()
            raise
        self.failures, self.opened_at = 0, None
        return result


if __name__ == "__main__":
    rng = random.Random(7)
    print("Độ trễ chờ theo lần thử:", [round(backoff_delay(a, rng=rng), 2) for a in range(6)])
    calls = {"n": 0}

    def flaky() -> str:
        calls["n"] += 1
        if calls["n"] < 3:
            raise TransientError("429")
        return "ok"

    waits: list[float] = []
    print(retry(flaky, sleep=waits.append, rng=random.Random(1)), "sau", calls["n"], "lần gọi")
