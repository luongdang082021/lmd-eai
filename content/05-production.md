---
title: Ứng dụng production - retry, batching, chi phí
week: 2
session: Session 2
official: yes
---
## Retry với exponential backoff
```python
import random, time
from openai import RateLimitError, APIConnectionError, InternalServerError

def with_retry(fn, attempts=5):
    for i in range(attempts):
        try:
            return fn()
        except (RateLimitError, APIConnectionError, InternalServerError):
            if i == attempts - 1:
                raise
            time.sleep(2 ** i + random.random())
```
SDK đã tự retry một số lỗi (`max_retries`). Đừng retry lỗi 400/401.

## Batching
Embeddings nhận cả list trong một request; kết quả giữ đúng thứ tự.

## Ước lượng chi phí
```python
import tiktoken
enc = tiktoken.encoding_for_model("text-embedding-3-small")
total = sum(len(enc.encode(d)) for d in documents)
print(total, total / 1000 * PRICE_PER_1K)   # xem giá hiện hành
```

## Checklist thiết kế production
- [ ] Timeout, retry, giới hạn tốc độ
- [ ] Secret để ngoài code, xoay vòng khi lộ
- [ ] Log request id, token, độ trễ (không log dữ liệu nhạy cảm)
- [ ] Cache câu hỏi lặp lại, có TTL
- [ ] Phương án dự phòng khi API lỗi

**Bài tập:** Assignment 04 - function calling, batching, retry.
