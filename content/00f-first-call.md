---
title: Lần đầu gọi API - từng bước
week: 0
session: Nền tảng
official: no
---
**Mục tiêu:** chạy thành công [w0_06_first_call.py](examples/w0_06_first_call.py) và hiểu mọi dòng.

## Bước 1: lấy key
1. Tạo tài khoản trên trang nền tảng API của OpenAI (khác với ChatGPT).
2. Vào phần API keys, tạo key mới, **sao chép ngay** (thường chỉ hiện một lần).
3. Vào phần thanh toán để xem tín dụng/hạn mức và **đặt giới hạn chi tiêu** thấp khi mới học.
4. Công ty bạn dùng Azure OpenAI thì lấy endpoint, key, tên deployment và api version từ quản trị viên Azure.

Giá thay đổi theo thời gian, hãy xem bảng giá chính thức.

## Bước 2: đặt biến môi trường
```bash
# macOS / Linux
export OPENAI_API_KEY="dán-key-của-bạn-vào-đây"

# Windows PowerShell
$env:OPENAI_API_KEY="dán-key-của-bạn-vào-đây"
```
Đặt xong trong **cùng cửa sổ terminal** rồi mới chạy Python. Mở terminal mới thì phải đặt lại (trừ khi bạn lưu vĩnh viễn).

## Bước 3: chạy
```bash
pip install openai
python examples/w0_06_first_call.py
```

## Đọc từng dòng
```python
client = OpenAI()                     # tự đọc OPENAI_API_KEY
res = client.chat.completions.create(
    model="gpt-4o-mini",              # tên mô hình
    messages=[...],                   # hội thoại (system/user)
    temperature=0,
)
print(res.choices[0].message.content)  # câu trả lời
print(res.usage.total_tokens)          # số token đã dùng
```
Tên mô hình có thể đổi theo thời gian. Nếu báo không tìm thấy model, đặt biến `OPENAI_MODEL` sang tên mô hình hiện có trong tài khoản của bạn.

## Khi lỗi
| Triệu chứng | Nguyên nhân thường gặp | Cách xử lý |
|---|---|---|
| Chưa có OPENAI_API_KEY | chưa đặt biến, hoặc đặt ở terminal khác | đặt lại trong cùng terminal |
| 401 / AuthenticationError | key sai, thừa dấu cách, đã thu hồi | tạo key mới, dán lại |
| 429 / RateLimitError | gọi quá nhanh, **hoặc hết credit/hạn mức** | kiểm tra phần thanh toán, chờ rồi thử lại |
| 404 / NotFoundError | sai tên mô hình | đổi `OPENAI_MODEL` |
| ConnectionError | mất mạng, VPN, proxy | kiểm tra kết nối |

## Chưa có key thì sao
Bạn vẫn học tiếp được: các ví dụ `w0_01` đến `w0_05` không cần API key. Tuần 2 có Llama 3 chạy trên máy, cũng không cần key.

## Checklist
- [ ] Gọi thành công và thấy câu trả lời
- [ ] Hiểu `messages`, `model`, `temperature`
- [ ] Xem được số token đã dùng
- [ ] Key không nằm trong code hay trong git
