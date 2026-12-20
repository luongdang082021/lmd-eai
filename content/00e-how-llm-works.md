---
title: LLM hoạt động thế nào (đủ để dùng tốt)
week: 0
session: Nền tảng
official: no
---
**Mục tiêu:** hiểu token, context window, temperature và vì sao mô hình đôi khi bịa. Thử ở [w0_05_tokens.py](examples/w0_05_tokens.py).

## Token
Mô hình không đọc từng chữ cái hay từng từ, mà đọc **token**: mẩu văn bản, thường ngắn hơn một từ. Từ ngắn thường là 1 token, từ dài hoặc hiếm bị tách thành nhiều token. Tiếng Việt thường tốn nhiều token hơn tiếng Anh cho cùng nội dung.

Vì sao quan trọng:
- **Chi phí** tính theo token (đầu vào + đầu ra).
- **Giới hạn độ dài** tính theo token.

## Context window
Là số token tối đa mô hình xử lý trong **một lượt**, gồm cả prompt, lịch sử hội thoại và câu trả lời. Hội thoại quá dài thì phải cắt hoặc tóm tắt. Mô hình **không nhớ** các lượt trước nếu bạn không gửi lại.

## Ba vai trong messages
| Vai | Dùng để |
|---|---|
| `system` | đặt vai trò, luật, giọng điệu |
| `user` | câu hỏi/yêu cầu của người dùng |
| `assistant` | câu trả lời trước đó (để mô hình hiểu mạch hội thoại) |

```python
messages = [
    {"role": "system", "content": "Bạn là trợ lý, trả lời ngắn gọn."},
    {"role": "user", "content": "Xin chào"},
    {"role": "assistant", "content": "Chào bạn, mình giúp gì được?"},
    {"role": "user", "content": "Token là gì?"},
]
```
Muốn chatbot "nhớ", bạn tự giữ danh sách này và gửi lại mỗi lượt. Xem [w0_03_mini_chatbot.py](examples/w0_03_mini_chatbot.py).

## Temperature
Mô hình tính xác suất cho từng token kế tiếp rồi chọn.
- `temperature` thấp (gần 0): chọn token khả dĩ nhất, ổn định, hợp cho trích xuất và phân loại.
- `temperature` cao: ngẫu nhiên hơn, hợp cho sáng tạo.
- Đặt 0 làm kết quả **ổn định hơn**, không cam kết giống hệt tuyệt đối.

## Vì sao mô hình bịa
Nó sinh ra văn bản **nghe hợp lý**, không tra cứu sự thật. Khi thiếu thông tin, nó vẫn có thể lấp đầy chỗ trống. Giảm bịa bằng cách:
1. Đưa thông tin vào prompt và dặn "chỉ dùng thông tin dưới đây, không biết thì nói không biết".
2. Dùng RAG để tự động đưa đúng tài liệu vào prompt (Tuần 4).
3. Kiểm chứng số liệu và trích dẫn.

## Tham số hay gặp
| Tham số | Tác dụng |
|---|---|
| `temperature` | độ ngẫu nhiên |
| `max_tokens` (hoặc tên tương tự tùy API) | giới hạn độ dài đầu ra |
| `top_p` | chỉ chọn trong nhóm token có xác suất cao nhất |
| `stop` | chuỗi để dừng sinh |

## Mô hình đóng và mô hình mở
- **Đóng** (OpenAI): gọi qua API, trả phí theo token.
- **Mở trọng số** (Llama 3): tải về chạy trên máy của bạn, dữ liệu không rời máy, tự tùy biến (Tuần 2).
