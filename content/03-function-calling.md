---
title: Function Calling và kết nối API ngoài
week: 2
session: Session 2
official: yes
---
Model **không tự chạy hàm**. Nó trả về tên hàm và tham số; code của bạn chạy hàm.

## Luồng đầy đủ
1. Khai báo `tools` (tên, mô tả, JSON Schema).
2. Model trả `tool_calls`.
3. Parse `arguments` bằng `json.loads`, kiểm tra, chạy hàm.
4. Gửi kết quả lại với role `tool` để model viết câu trả lời.

```python
import json
tools = [{"type": "function", "function": {
    "name": "get_exchange_rate",
    "description": "Lấy tỉ giá theo mã tiền tệ ISO 4217",
    "parameters": {"type": "object",
        "properties": {"currency_code": {"type": "string"}},
        "required": ["currency_code"]},
}}]

messages = [{"role": "user", "content": "Tỉ giá đồng Euro hiện tại?"}]
res = client.chat.completions.create(model=MODEL, messages=messages, tools=tools)
msg = res.choices[0].message

if msg.tool_calls:
    messages.append(msg)
    for call in msg.tool_calls:
        args = json.loads(call.function.arguments)
        data = get_exchange_rate(args["currency_code"])   # hàm của bạn
        messages.append({"role": "tool", "tool_call_id": call.id,
                         "content": json.dumps(data)})
    res = client.chat.completions.create(model=MODEL, messages=messages, tools=tools)
print(res.choices[0].message.content)
```

## Lỗi thường gặp
- Tên trong `tools` không khớp tên hàm trong code.
- Tin rằng `arguments` luôn đúng: hãy validate trước khi gọi hệ thống thật.
- `result` không phải trường chuẩn của định nghĩa hàm (dù một số bài tập yêu cầu).
- Trích thông tin có cấu trúc từ email: dùng function calling với schema rõ ràng.
