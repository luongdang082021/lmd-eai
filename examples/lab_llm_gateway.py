"""Lab: một 'cổng gọi LLM' mỏng gom các mối quan tâm production: cache, giới hạn tốc độ, retry,
circuit breaker, đo đạc. Hàm gọi thật được tiêm vào (`call`), nên chạy và test offline.
Chạy: python lab_llm_gateway.py
"""

from __future__ import annotations

import hashlib
import json
import random
import time
from collections import OrderedDict
from collections.abc import Callable
from typing import Any

from lab_resilience import CircuitBreaker, TokenBucket, TransientError, backoff_delay


class TTLCache:
    """Cache LRU có hạn dùng. Khóa nên gồm model, phiên bản prompt và đầu vào đã chuẩn hóa."""

    def __init__(
        self, max_items: int = 256, ttl: float = 3600.0, clock: Callable[[], float] = time.monotonic
    ):
        self.max_items, self.ttl, self.clock = max_items, ttl, clock
        self.data: OrderedDict[str, tuple[float, Any]] = OrderedDict()

    @staticmethod
    def key(*parts: Any) -> str:
        return hashlib.sha256(
            json.dumps(parts, ensure_ascii=False, sort_keys=True).encode()
        ).hexdigest()

    def get(self, key: str) -> Any | None:
        item = self.data.get(key)
        if item is None:
            return None
        stored_at, value = item
        if self.clock() - stored_at > self.ttl:
            del self.data[key]
            return None
        self.data.move_to_end(key)
        return value

    def put(self, key: str, value: Any) -> None:
        self.data[key] = (self.clock(), value)
        self.data.move_to_end(key)
        while len(self.data) > self.max_items:
            self.data.popitem(last=False)


class Metrics:
    def __init__(self) -> None:
        self.counters: dict[str, int] = {}
        self.latencies: list[float] = []

    def inc(self, name: str, n: int = 1) -> None:
        self.counters[name] = self.counters.get(name, 0) + n

    def percentile(self, q: float) -> float:
        if not self.latencies:
            return 0.0
        ordered = sorted(self.latencies)
        return ordered[min(len(ordered) - 1, int(q * len(ordered)))]

    def summary(self) -> dict[str, Any]:
        return {
            **self.counters,
            "p50": round(self.percentile(0.5), 4),
            "p95": round(self.percentile(0.95), 4),
        }


class Gateway:
    def __init__(
        self,
        call: Callable[[str], str],
        *,
        model: str = "m",
        prompt_version: str = "v1",
        cache: TTLCache | None = None,
        bucket: TokenBucket | None = None,
        breaker: CircuitBreaker | None = None,
        retries: int = 3,
        sleep: Callable[[float], None] = time.sleep,
        clock: Callable[[], float] = time.perf_counter,
        rng: random.Random | None = None,
        fallback: Callable[[str], str] | None = None,
    ):
        self.call, self.model, self.prompt_version = call, model, prompt_version
        self.cache, self.bucket, self.breaker = cache, bucket, breaker
        self.retries, self.sleep, self.clock, self.rng, self.fallback = (
            retries,
            sleep,
            clock,
            rng,
            fallback,
        )
        self.metrics = Metrics()

    def complete(self, prompt: str) -> dict[str, Any]:
        key = TTLCache.key(self.model, self.prompt_version, prompt.strip())
        if self.cache and (hit := self.cache.get(key)) is not None:
            self.metrics.inc("cache_hit")
            return {"text": hit, "cached": True, "attempts": 0}
        started = self.clock()
        attempts = 0
        try:
            while True:
                if self.bucket and not self.bucket.allow():
                    self.metrics.inc("rate_limited_local")
                    self.sleep(0.05)
                    continue
                attempts += 1
                try:
                    guarded = (
                        (lambda: self.breaker.call(lambda: self.call(prompt)))
                        if self.breaker
                        else (lambda: self.call(prompt))
                    )
                    text = guarded()
                    break
                except TransientError:
                    self.metrics.inc("transient_error")
                    if attempts > self.retries:
                        raise
                    self.sleep(backoff_delay(attempts - 1, rng=self.rng))
        except Exception:
            self.metrics.inc("failed")
            if self.fallback:
                self.metrics.inc("fallback_used")
                return {
                    "text": self.fallback(prompt),
                    "cached": False,
                    "attempts": attempts,
                    "fallback": True,
                }
            raise
        finally:
            self.metrics.latencies.append(self.clock() - started)
        if self.cache:
            self.cache.put(key, text)
        self.metrics.inc("success")
        return {"text": text, "cached": False, "attempts": attempts}


if __name__ == "__main__":
    calls = {"n": 0}

    def flaky(prompt: str) -> str:
        calls["n"] += 1
        if calls["n"] % 3 == 1:
            raise TransientError("503")
        return f"trả lời cho: {prompt}"

    gw = Gateway(flaky, cache=TTLCache(), sleep=lambda s: None, rng=random.Random(0))
    for q in ["A", "B", "A", "A"]:
        print(q, gw.complete(q))
    print(gw.metrics.summary(), "| số lần gọi thật:", calls["n"])
