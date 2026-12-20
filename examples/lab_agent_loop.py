"""Lab: vòng lặp agent tối giản, có kiểm tra đối số, giới hạn bước và trả lỗi tool về cho model.
`llm` là một hàm: llm(messages, tools) -> {"content": str | None, "tool_calls": [...]}
Thay hàm này bằng lời gọi API thật khi muốn dùng thật; phần còn lại không đổi.
Chạy: python lab_agent_loop.py
"""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

JSON_TYPES = {"string": str, "integer": int, "number": (int, float), "boolean": bool}


@dataclass
class Tool:
    name: str
    description: str
    parameters: dict[
        str, Any
    ]  # JSON Schema kiểu {"type":"object","properties":{...},"required":[...]}
    func: Callable[..., Any]

    def spec(self) -> dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            },
        }


def validate_args(schema: dict[str, Any], args: Any) -> list[str]:
    """Kiểm tra tối thiểu: object, required, type, enum, không có khóa lạ. Trả về danh sách lỗi."""
    if not isinstance(args, dict):
        return ["đối số phải là object"]
    errors = [f"thiếu '{k}'" for k in schema.get("required", []) if k not in args]
    props = schema.get("properties", {})
    for key, value in args.items():
        if key not in props:
            errors.append(f"khóa lạ '{key}'")
            continue
        expected = JSON_TYPES.get(props[key].get("type", ""))
        is_bool_for_number = isinstance(value, bool) and props[key].get("type") != "boolean"
        if expected and (not isinstance(value, expected) or is_bool_for_number):
            errors.append(f"'{key}' sai kiểu, cần {props[key]['type']}")
        if "enum" in props[key] and value not in props[key]["enum"]:
            errors.append(f"'{key}' phải thuộc {props[key]['enum']}")
    return errors


def _dump(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False)


def execute(tool_call: dict[str, Any], tools: dict[str, Tool]) -> str:
    """Chạy một tool call. Mọi lỗi trả về dạng chuỗi JSON để model tự sửa ở bước sau."""
    name = tool_call["name"]
    if name not in tools:
        return _dump({"error": f"không có tool '{name}'", "available": sorted(tools)})
    try:
        args = json.loads(tool_call.get("arguments") or "{}")
    except json.JSONDecodeError as error:
        return _dump({"error": f"arguments không phải JSON hợp lệ: {error}"})
    problems = validate_args(tools[name].parameters, args)
    if problems:
        return _dump({"error": "đối số không hợp lệ", "details": problems})
    try:
        return _dump({"result": tools[name].func(**args)})
    except Exception as error:  # noqa: BLE001 - lỗi của tool không được làm sập vòng lặp
        return _dump({"error": f"tool lỗi: {type(error).__name__}: {error}"})


def run_agent(
    llm: Callable[..., dict[str, Any]],
    tools: list[Tool],
    user_message: str,
    system: str = "Bạn là trợ lý.",
    max_steps: int = 6,
) -> dict[str, Any]:
    registry = {t.name: t for t in tools}
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": system},
        {"role": "user", "content": user_message},
    ]
    trace: list[dict[str, Any]] = []
    for step in range(1, max_steps + 1):
        reply = llm(messages, [t.spec() for t in tools])
        calls = reply.get("tool_calls") or []
        messages.append({"role": "assistant", "content": reply.get("content"), "tool_calls": calls})
        if not calls:
            return {"status": "ok", "answer": reply.get("content"), "steps": step, "trace": trace}
        for call in calls:
            output = execute(call, registry)
            trace.append(
                {
                    "step": step,
                    "tool": call["name"],
                    "arguments": call.get("arguments"),
                    "output": output,
                }
            )
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": output})
    return {"status": "max_steps_exceeded", "answer": None, "steps": max_steps, "trace": trace}


class ScriptedLLM:
    """LLM giả: trả lần lượt các phản hồi đã viết sẵn. Dùng để kiểm thử vòng lặp mà không tốn API."""

    def __init__(self, replies: list[dict[str, Any]]):
        self.replies = list(replies)
        self.seen: list[list[dict[str, Any]]] = []

    def __call__(
        self, messages: list[dict[str, Any]], tools: list[dict[str, Any]]
    ) -> dict[str, Any]:
        self.seen.append(list(messages))
        return self.replies.pop(0)


def get_exchange_rate(base: str, quote: str) -> float:
    rates = {("USD", "VND"): 25400.0, ("EUR", "USD"): 1.08}
    return rates[(base, quote)]


RATE_TOOL = Tool(
    "get_exchange_rate",
    "Lấy tỷ giá hối đoái",
    {
        "type": "object",
        "properties": {"base": {"type": "string"}, "quote": {"type": "string"}},
        "required": ["base", "quote"],
    },
    get_exchange_rate,
)

if __name__ == "__main__":
    llm = ScriptedLLM(
        [
            {
                "content": None,
                "tool_calls": [
                    {"id": "1", "name": "get_exchange_rate", "arguments": '{"base": "USD"}'}
                ],
            },  # thiếu 'quote'
            {
                "content": None,
                "tool_calls": [
                    {
                        "id": "2",
                        "name": "get_exchange_rate",
                        "arguments": '{"base": "USD", "quote": "VND"}',
                    }
                ],
            },
            {"content": "1 USD = 25.400 VND (số liệu minh họa).", "tool_calls": []},
        ]
    )
    out = run_agent(llm, [RATE_TOOL], "1 USD đổi ra bao nhiêu VND?")
    print(out["status"], out["steps"], "bước")
    for item in out["trace"]:
        print(" ", item["tool"], item["arguments"], "->", item["output"])
    print(out["answer"])
