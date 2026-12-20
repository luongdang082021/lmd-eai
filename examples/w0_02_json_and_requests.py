"""Tuần 0 - JSON và cấu trúc request/response. Không cần mạng, không cần API key."""

import json

request_body = {
    "model": "gpt-4o-mini",
    "messages": [{"role": "user", "content": "Xin chào"}],
    "temperature": 0,
}
print("Body của request (đây là thứ SDK gửi đi giúp bạn):")
print(json.dumps(request_body, ensure_ascii=False, indent=2))

fake_response = """{
  "id": "chatcmpl-demo",
  "choices": [{"index": 0,
               "message": {"role": "assistant", "content": "Chào bạn!"},
               "finish_reason": "stop"}],
  "usage": {"prompt_tokens": 9, "completion_tokens": 4, "total_tokens": 13}
}"""
data = json.loads(fake_response)
print("\nCâu trả lời:", data["choices"][0]["message"]["content"])
print("Tổng token:", data["usage"]["total_tokens"])

try:
    data["choices"][0]["text"]
except KeyError as error:
    print("\nKeyError:", error, "-> khóa không tồn tại, hãy in cả response để xem cấu trúc")
