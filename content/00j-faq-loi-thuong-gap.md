---
title: Lỗi thường gặp và cách xử lý
week: 0
session: Nền tảng
official: no
---
Quy tắc: đọc **dòng cuối** của thông báo lỗi trước, rồi tìm dòng chỉ file và số dòng.

## Cài đặt và môi trường
| Lỗi | Nguyên nhân | Cách xử lý |
|---|---|---|
| `python` không được nhận diện | Chưa thêm Python vào PATH | cài lại và tick Add to PATH, hoặc dùng `py` (Windows), `python3` (macOS/Linux) |
| `ModuleNotFoundError: No module named 'openai'` | chưa cài, hoặc chưa kích hoạt `.venv` | kích hoạt `.venv`, chạy `pip install openai` |
| `pip install` báo quyền truy cập | cài ngoài môi trường ảo | kích hoạt `.venv` rồi cài lại |
| PowerShell không cho kích hoạt `.venv` | chính sách chạy script | `Set-ExecutionPolicy -Scope Process RemoteSigned` |
| `No such file or directory` | đang đứng sai thư mục | `pwd` để xem, `cd` đến đúng nơi |

## Python
| Lỗi | Ý nghĩa |
|---|---|
| `IndentationError` | thụt đầu dòng sai |
| `NameError` | dùng biến chưa tạo, hoặc gõ sai tên |
| `KeyError: 'abc'` | khóa không có trong dict, hãy in dict ra |
| `IndexError: list index out of range` | chỉ số vượt độ dài list |
| `TypeError` | sai kiểu, ví dụ cộng chuỗi với số |
| `JSONDecodeError` | chuỗi không phải JSON hợp lệ |

## API
| Lỗi | Cách xử lý |
|---|---|
| Chưa có OPENAI_API_KEY | đặt biến môi trường trong cùng terminal |
| 401 AuthenticationError | tạo key mới, kiểm tra thừa khoảng trắng |
| 429 RateLimitError | chờ, giảm tốc độ; nếu liên tục thì kiểm tra credit và hạn mức |
| 404 / model not found | sai tên model hoặc tên deployment (Azure) |
| Lỗi kết nối | kiểm tra mạng, VPN, proxy |

## Lúc bí
1. Đọc dòng cuối, tra từ khóa lỗi.
2. In giá trị trung gian bằng `print`.
3. Thu nhỏ vấn đề: chạy riêng đoạn code nhỏ nhất vẫn gây lỗi.
4. Khi hỏi người khác hoặc hỏi AI, dán **toàn bộ** thông báo lỗi, đoạn code liên quan và nói rõ bạn muốn gì. Đừng dán API key.
