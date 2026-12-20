"""Assignment 04: function calling + xử lý theo lô + retry.
Đặt AZURE_OPENAI_* để dùng Azure, nếu không sẽ dùng OpenAI.
"""

import json
import os
import random
import time

from openai import APIConnectionError, AzureOpenAI, InternalServerError, OpenAI, RateLimitError

STOCK = {"A100": 12, "B200": 0}
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_stock",
            "description": "Tra số lượng tồn kho theo mã hàng",
            "parameters": {
                "type": "object",
                "properties": {"sku": {"type": "string"}},
                "required": ["sku"],
            },
        },
    }
]


def make_client():
    if os.getenv("AZURE_OPENAI_ENDPOINT"):
        client = AzureOpenAI(
            azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
            api_key=os.environ["AZURE_OPENAI_API_KEY"],
            api_version=os.environ["AZURE_OPENAI_API_VERSION"],
            max_retries=0,
        )
        return client, os.environ["AZURE_OPENAI_DEPLOYMENT"]
    return OpenAI(max_retries=0), os.getenv("OPENAI_MODEL", "gpt-4o-mini")


def with_retry(fn, attempts=5, base=1.0):
    for i in range(attempts):
        try:
            return fn()
        except (RateLimitError, APIConnectionError, InternalServerError):
            if i == attempts - 1:
                raise
            time.sleep(base * 2**i + random.random() * base)


def get_stock(sku: str) -> dict:
    return {"sku": sku, "quantity": STOCK.get(sku)}


def answer(client, model: str, question: str) -> str:
    messages = [{"role": "user", "content": question}]

    def call():
        return client.chat.completions.create(model=model, messages=messages, tools=TOOLS)

    for _ in range(3):
        msg = with_retry(call).choices[0].message
        if not msg.tool_calls:
            return msg.content
        messages.append(msg)
        for tc in msg.tool_calls:
            try:
                result = get_stock(json.loads(tc.function.arguments)["sku"])
            except (ValueError, KeyError) as e:
                result = {"error": str(e)}
            messages.append({"role": "tool", "tool_call_id": tc.id, "content": json.dumps(result)})
    return "Dừng: quá số vòng gọi tool."


def main() -> None:
    client, model = make_client()
    questions = ["A100 còn bao nhiêu?", "B200 còn hàng không?"]
    for start in range(0, len(questions), 2):
        for q in questions[start : start + 2]:
            print(q, "->", answer(client, model, q))


if __name__ == "__main__":
    main()
