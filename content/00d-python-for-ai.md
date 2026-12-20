---
title: Python cho kỹ sư AI - kiểu dữ liệu, bất đồng bộ, test, log
week: 0
session: Nền tảng
official: no
---
## Mục tiêu học tập
- Mô hình hóa dữ liệu bằng `dataclass` và Pydantic để lỗi dữ liệu bị bắt **sớm và rõ**.
- Dùng generator, context manager, `asyncio` đúng chỗ, đặc biệt khi gọi API nhiều lần.
- Thay `print` bằng `logging`; viết test với `pytest` và giả lập API bằng `monkeypatch`.
- Phân loại lỗi tạm thời và lỗi vĩnh viễn, nền tảng cho retry ở Tuần 2.

Code chạy được: [w0_07_python_for_ai.py](examples/w0_07_python_for_ai.py) và [lab_resilience.py](examples/lab_resilience.py).

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **Context manager**: Cú pháp `with` tự mở và tự đóng tài nguyên (file, kết nối) kể cả khi lỗi.
- **Generator**: Hàm trả về từng phần một thay vì cả danh sách, tiết kiệm bộ nhớ.
- **Pydantic**: Thư viện kiểm tra dữ liệu có đúng dạng mô tả không (ví dụ trường `age` phải là số).
- **Async**: Cách chờ nhiều việc cùng lúc (ví dụ nhiều lần gọi API) mà không đứng chờ từng việc.
- **Retry / jitter**: Retry là thử lại khi lỗi. Jitter là cộng thêm thời gian chờ ngẫu nhiên để nhiều máy không thử lại cùng lúc.

## Bối cảnh thực tế
Đầu ra của LLM là chuỗi ký tự. Từ chuỗi đó đến một quyết định trong hệ thống (tạo ticket, ghi database) có cả một quãng đường **kiểm tra dữ liệu**. Đội nào bỏ qua quãng đường này sẽ gặp lỗi lúc 2 giờ sáng, khi mô hình trả về `"urgency": "cao"` thay vì một số. Kỹ năng cốt lõi ở đây: **không tin dữ liệu từ bên ngoài, kể cả từ model của bạn**.

## Mô hình hóa dữ liệu: dataclass và Pydantic
`dataclass` đủ cho dữ liệu nội bộ đã đáng tin; **Pydantic** dùng cho dữ liệu đến từ bên ngoài (JSON của model, request người dùng) vì nó kiểm tra và ép kiểu khi tạo đối tượng. SDK OpenAI và LangChain cũng dùng Pydantic cho đầu ra có cấu trúc.
```python
from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, Field, ValidationError


@dataclass(frozen=True)
class Message:
    role: str
    content: str


class Ticket(BaseModel):
    category: Literal["billing", "technical", "account", "other"]
    urgency: int = Field(ge=1, le=5)
    summary: str = Field(min_length=5, max_length=200)


raw = '{"category": "billing", "urgency": 4, "summary": "Bị trừ tiền hai lần"}'
ticket = Ticket.model_validate_json(raw)           # ném ValidationError nếu sai
schema = Ticket.model_json_schema()                 # sinh JSON Schema để đưa cho model

try:
    Ticket.model_validate_json('{"category": "cao", "urgency": 9, "summary": "x"}')
except ValidationError as error:
    print(error.error_count(), "lỗi:", [e["loc"] for e in error.errors()])
```
Khuôn mẫu then chốt: **Schema → đưa cho model → validate đầu ra → nếu sai thì thử lại có phản hồi lỗi, hoặc chuyển người xử lý.** Bạn sẽ dùng khuôn này suốt khóa. Lưu ý: kể cả khi nhà cung cấp đảm bảo đầu ra khớp schema, **ràng buộc nghiệp vụ** (ví dụ ngày không ở quá khứ) vẫn do code của bạn kiểm tra.

## Generator và context manager
- **Generator** (`yield`) tạo dữ liệu theo nhu cầu, không nạp tất cả vào bộ nhớ: dùng để chia lô tài liệu, đọc file lớn, stream token.
- **Context manager** (`with`) đảm bảo dọn dẹp: đóng file, giải phóng kết nối, ghi log thời gian kể cả khi có lỗi.
```python
from collections.abc import Iterator
from contextlib import contextmanager
import time


def batched(items: list[str], size: int) -> Iterator[list[str]]:
    for start in range(0, len(items), size):
        yield items[start:start + size]


@contextmanager
def timer(label: str):
    start = time.perf_counter()
    try:
        yield
    finally:
        print(f"{label}: {(time.perf_counter() - start) * 1000:.1f} ms")
```

## Bất đồng bộ (asyncio) và khi nào dùng
Gọi API là tác vụ **I/O bound**: phần lớn thời gian là chờ mạng. Chạy 100 lời gọi tuần tự mất 100 lần độ trễ; chạy đồng thời mất gần bằng 1 lần, nhưng bị **giới hạn tốc độ** (rate limit) chặn. Vì vậy luôn kèm `Semaphore` để khống chế số yêu cầu đồng thời:
```python
import asyncio


async def call_api(item: str) -> str:
    await asyncio.sleep(0.01)          # thay bằng lời gọi API bất đồng bộ thật
    return item.upper()


async def run_all(items: list[str], concurrency: int = 5) -> list[str]:
    gate = asyncio.Semaphore(concurrency)

    async def one(item: str) -> str:
        async with gate:
            return await call_api(item)

    return await asyncio.gather(*(one(i) for i in items))   # kết quả giữ đúng thứ tự đầu vào


results = asyncio.run(run_all(["a", "b", "c"]))
```
Điểm cần nhớ: `async` không làm code CPU nhanh hơn; nó chỉ giúp **chờ nhiều thứ cùng lúc**. Đừng gọi hàm chặn (như `time.sleep`, `requests.get`) bên trong coroutine vì sẽ chặn cả vòng lặp sự kiện.

## Log thay vì print
```python
import logging

log = logging.getLogger("app")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

log.info("gọi model=%s tokens_in=%d", "m", 812)       # dùng %s, không f-string: tránh format khi bị tắt mức
log.warning("429, thử lại sau %.1fs", 2.0)
log.exception("lỗi gọi API")                           # trong khối except: tự kèm traceback
```
Với ứng dụng LLM, hãy log: tên model, số token vào/ra, độ trễ, mã trạng thái, **request id** của nhà cung cấp, phiên bản prompt. **Không log API key, dữ liệu cá nhân, hay toàn bộ nội dung khách hàng** nếu không có lý do và biện pháp bảo vệ.

## Lỗi tạm thời và lỗi vĩnh viễn
| Loại | Ví dụ | Hành động |
|---|---|---|
| Tạm thời | 429, 500-503, timeout, mất kết nối | Thử lại có backoff và jitter, tối đa N lần |
| Vĩnh viễn | 400 sai tham số, 401 sai key, 404 sai model | **Không** thử lại; sửa code hoặc cấu hình |
| Đầu ra sai định dạng | JSON hỏng, thiếu trường | Thử lại có kèm thông báo lỗi, rồi chuyển phương án dự phòng |

Cài đặt đầy đủ trong `lab_resilience.py`: `retry` (chỉ thử lại `TransientError`), `TokenBucket` (giới hạn tốc độ) và `CircuitBreaker` (ngừng gọi khi dịch vụ đang hỏng). Chú ý **jitter**: nếu 1.000 client cùng chờ đúng 2 giây rồi thử lại, bạn tạo ra một đợt tải đồng loạt mới.

## Test với pytest và giả lập API
Không bao giờ để test phụ thuộc vào API thật: chậm, tốn tiền, không ổn định, kết quả thay đổi.
```python
import os

import pytest


def classify(client, text: str) -> str:
    reply = client.complete(f"Phân loại: {text}")
    return reply.strip().lower()


class FakeClient:
    def __init__(self, reply: str):
        self.reply, self.calls = reply, []

    def complete(self, prompt: str) -> str:
        self.calls.append(prompt)
        return self.reply


@pytest.mark.parametrize("raw, expected", [(" Billing \n", "billing"), ("TECHNICAL", "technical")])
def test_classify_normalizes_output(raw, expected):
    client = FakeClient(raw)
    assert classify(client, "x") == expected
    assert len(client.calls) == 1


def get_api_key() -> str:
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        raise RuntimeError("Thiếu biến môi trường OPENAI_API_KEY")
    return key


def test_missing_key_message(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="OPENAI_API_KEY"):
        get_api_key()


def test_key_is_read_from_environment(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "khoa-gia-de-test")
    assert get_api_key() == "khoa-gia-de-test"
```
Nguyên tắc: **tiêm phụ thuộc** (truyền `client` vào hàm) để thay bằng đối tượng giả khi test. Vòng lặp agent ở Tuần 2 và 5 được test đúng bằng cách này (`ScriptedLLM` trong `lab_agent_loop.py`).

## Sai lầm thực tế
- Dùng `dict` thô xuyên suốt chương trình rồi `KeyError` ở chỗ không ngờ: hãy validate ngay tại biên (nơi dữ liệu vào).
- `asyncio.gather` không giới hạn đồng thời rồi bị 429 hàng loạt.
- `except Exception: pass` nuốt lỗi: hệ thống "chạy" nhưng kết quả sai và không ai biết.
- Test gọi API thật: kết quả flaky, tốn tiền, chạy CI chậm.
- Log toàn bộ prompt có dữ liệu cá nhân vào hệ thống log dùng chung.

## Lab
1. Định nghĩa `Ticket` bằng Pydantic như trên. Viết 6 chuỗi JSON (3 đúng, 3 sai theo cách khác nhau) và test `model_validate_json` cho từng trường hợp.
2. Chạy `lab_resilience.py`; sửa để `retry` **không** thử lại `PermanentError`, rồi viết test chứng minh (đếm số lần gọi).
3. Viết `embed_many` bất đồng bộ giống `w0_07` nhưng ném `TransientError` ngẫu nhiên 20% số lần; bọc `retry`; xác nhận kết quả vẫn đủ và đúng thứ tự.
4. Đo thời gian chạy tuần tự so với đồng thời (concurrency 1, 4, 16) và nhận xét.

Tiêu chí đạt: mọi test đạt, không `sleep` thật trong test (tiêm `sleep` giả), có log thời gian từng pha.

## Câu hỏi phỏng vấn
- *"Vì sao validate đầu ra của LLM kể cả khi dùng Structured Outputs?"* Schema đảm bảo hình dạng, không đảm bảo **tính đúng nghiệp vụ** (ngày hợp lệ, id tồn tại, hạn mức); và vẫn phải xử lý refusal, đầu ra bị cắt.
- *"Khi nào dùng asyncio, khi nào dùng thread/process?"* I/O bound nhiều kết nối thì asyncio hoặc thread; CPU bound (xử lý ảnh, embedding cục bộ) thì process hoặc GPU.

## Tự kiểm tra
- [ ] Viết được model Pydantic và bắt `ValidationError`
- [ ] Giải thích được vì sao cần `Semaphore` khi gọi API đồng thời
- [ ] Phân biệt được lỗi nên thử lại với lỗi không nên thử lại
