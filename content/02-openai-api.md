---
title: Làm việc với OpenAI API và Prompt Engineering
week: 1
session: Session 1
official: yes
---
## Một lời gọi Chat Completions
```python
import os
from openai import OpenAI

client = OpenAI()  # đọc OPENAI_API_KEY từ biến môi trường
res = client.chat.completions.create(
    model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
    messages=[
        {"role": "system", "content": "Bạn là trợ lý kỹ thuật, trả lời ngắn gọn."},
        {"role": "user", "content": "Docker image khác container thế nào?"},
    ],
    temperature=0,
)
print(res.choices[0].message.content)
print(res.usage.total_tokens)
```

- `system`: vai trò và luật. `user`: câu hỏi. `assistant`: câu trả lời trước đó.
- `temperature=0`: ổn định hơn nhưng không đảm bảo giống hệt 100%.
- `max_tokens` / `max_completion_tokens`: chỉ giới hạn độ dài.

## Kỹ thuật prompt
| Kỹ thuật | Ý tưởng |
|---|---|
| Zero-shot | chỉ đưa yêu cầu |
| Few-shot | kèm vài cặp ví dụ user/assistant |
| Chain-of-thought | yêu cầu giải từng bước |
| Định dạng đầu ra | chỉ rõ JSON, bảng, số dòng |
| Phân tách dữ liệu | bọc dữ liệu trong thẻ, ví dụ `<notes>...</notes>` |

## Azure OpenAI
```python
from openai import AzureOpenAI
client = AzureOpenAI(
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    api_version=os.environ["AZURE_OPENAI_API_VERSION"],
)
# tham số model = TÊN DEPLOYMENT của bạn
```

> Với dự án mới, OpenAI khuyến nghị tìm hiểu thêm Responses API. Khóa học dùng Chat Completions.

**Bài tập:** Assignment 02 (work instruction cho mẫu xe mới) và 03 (tóm tắt họp bằng Azure OpenAI).
