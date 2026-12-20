"""Trích xuất dữ liệu có cấu trúc từ LLM: schema -> gọi -> validate -> sửa có phản hồi lỗi.
Dùng được với OpenAI, Azure OpenAI hoặc bất kỳ client nào có `chat.completions.create` cùng hình dạng
(kể cả client giả khi test). Cần pydantic v2.
"""

from __future__ import annotations

import json
from typing import Any, TypeVar

from pydantic import BaseModel, ValidationError

T = TypeVar("T", bound=BaseModel)


class ExtractionError(Exception):
    """Không lấy được dữ liệu hợp lệ sau số lần sửa cho phép."""


def strict_response_format(name: str, schema: dict[str, Any]) -> dict[str, Any]:
    """Định dạng Structured Outputs (json_schema, strict). Schema phải thuộc tập con được hỗ trợ:
    mọi trường nằm trong `required` và `additionalProperties: false`."""
    return {"type": "json_schema", "json_schema": {"name": name, "strict": True, "schema": schema}}


def extract(
    client: Any,
    model: str,
    system: str,
    user: str,
    model_cls: type[T],
    *,
    response_format: dict[str, Any] | None = None,
    max_repairs: int = 1,
    **create_kwargs: Any,
) -> T:
    """Gọi model, validate bằng Pydantic. Nếu sai, gửi lại lỗi cho model sửa tối đa `max_repairs` lần."""
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]
    fmt = response_format or {"type": "json_object"}
    last_error = "không rõ"
    for attempt in range(max_repairs + 1):
        res = client.chat.completions.create(
            model=model, messages=messages, response_format=fmt, **create_kwargs
        )
        message = res.choices[0].message
        if getattr(message, "refusal", None):
            raise ExtractionError(f"Model từ chối: {message.refusal}")
        if res.choices[0].finish_reason == "length":
            raise ExtractionError(
                "Đầu ra bị cắt do giới hạn độ dài; tăng giới hạn hoặc rút gọn đầu vào"
            )
        raw = message.content or ""
        try:
            return model_cls.model_validate_json(raw)
        except ValidationError as error:
            last_error = "; ".join(
                f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in error.errors()
            )
        except json.JSONDecodeError as error:
            last_error = f"JSON không hợp lệ: {error}"
        if attempt < max_repairs:
            messages += [
                {"role": "assistant", "content": raw},
                {
                    "role": "user",
                    "content": f"Đầu ra chưa hợp lệ ({last_error}). "
                    "Trả lại JSON đã sửa, không thêm lời giải thích.",
                },
            ]
    raise ExtractionError(f"Sau {max_repairs + 1} lần gọi vẫn không hợp lệ: {last_error}")
