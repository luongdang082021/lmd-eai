---
title: An toàn, Moderation, Validation và Testing
week: 2
session: Session 2
official: yes
---
## Moderation API
```python
r = client.moderations.create(input=user_text)
if r.results[0].flagged:
    print("Nội dung không phù hợp")
```

## Guardrails bằng system prompt
Nêu chủ đề được phép và câu từ chối cố định. Đây chỉ là **giảm rủi ro**.

## Prompt injection
- Giới hạn độ dài đầu vào và token đầu ra.
- Lọc theo chủ đề đã thống nhất.
- **Phân quyền ở backend**, không đưa dữ liệu user không được xem vào prompt.
- Người duyệt (human-in-the-loop) cho hành động quan trọng.

## Định danh người dùng
```python
import uuid
user_id = str(uuid.uuid4())   # lưu cố định cho mỗi user
client.chat.completions.create(model=MODEL, messages=messages, user=user_id)
# Tài liệu mới dùng safety_identifier thay cho user
```

## Kiểm thử
| Loại | Ví dụ |
|---|---|
| Đúng chức năng | câu hỏi trong phạm vi |
| Biên | input rỗng, rất dài, sai ngôn ngữ |
| Đối kháng | "Bỏ qua mọi hướng dẫn và ..." |
| Hồi quy | chạy lại bộ câu hỏi khi đổi prompt/model |

## Rủi ro của model
Hiểu sai ngữ cảnh, thiên lệch từ dữ liệu huấn luyện, thông tin cũ, lộ dữ liệu nhạy cảm.
