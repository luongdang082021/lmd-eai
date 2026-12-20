---
title: API, HTTP và JSON
week: 0
session: Nền tảng
official: no
---
**Mục tiêu:** hiểu một lời gọi API là gì để không sợ khi gặp lỗi. Thử ở [w0_02_json_and_requests.py](examples/w0_02_json_and_requests.py) (không cần mạng).

## API là gì
API là "cửa giao tiếp" để chương trình này nhờ chương trình khác làm việc. Bạn **gửi yêu cầu (request)**, máy chủ **trả phản hồi (response)**.

Ví dụ ngoài đời: bạn (client) gọi món, bếp (server) nấu và mang ra. Bạn không cần biết bếp làm thế nào.

## Một request gồm gì
| Phần | Ý nghĩa | Ví dụ |
|---|---|---|
| URL / endpoint | Gửi đến đâu | địa chỉ của dịch vụ |
| Method | Làm gì | `POST` (gửi dữ liệu) |
| Header | Thông tin kèm | khóa xác thực, kiểu dữ liệu |
| Body | Nội dung chính | JSON chứa câu hỏi |

## JSON
JSON là định dạng văn bản để trao đổi dữ liệu, giống dict và list của Python:
```json
{
  "model": "gpt-4o-mini",
  "messages": [{"role": "user", "content": "Xin chào"}],
  "temperature": 0
}
```
```python
import json
text = json.dumps({"a": 1}, ensure_ascii=False)   # dict -> chuỗi JSON
obj = json.loads(text)                             # chuỗi JSON -> dict
```

## Mã trạng thái HTTP hay gặp
| Mã | Nghĩa | Bạn nên |
|---|---|---|
| 200 | Thành công | |
| 400 | Yêu cầu sai (thiếu/sai tham số) | đọc thông báo lỗi, sửa tham số |
| 401 | Xác thực thất bại | kiểm tra API key |
| 403 | Không có quyền | kiểm tra quyền truy cập |
| 404 | Không tìm thấy (sai model, sai địa chỉ) | kiểm tra tên |
| 429 | Quá nhiều yêu cầu, hoặc hết hạn mức | chờ rồi thử lại, kiểm tra credit |
| 500+ | Lỗi phía máy chủ | thử lại sau |

## SDK làm gì cho bạn
Thư viện `openai` gói toàn bộ việc dựng request, thêm header, gửi đi, đọc JSON trả về. Khi bạn viết `client.chat.completions.create(...)`, bên dưới là một request `POST` như trên.

## Đọc response
```python
data = {"choices": [{"message": {"role": "assistant", "content": "Chào bạn!"}}],
        "usage": {"total_tokens": 13}}
print(data["choices"][0]["message"]["content"])
```
Với SDK, bạn viết `res.choices[0].message.content` (truy cập thuộc tính thay vì khóa).
`KeyError` nghĩa là khóa bạn gọi không có trong dữ liệu. Hãy `print` cả response để xem cấu trúc thật.

## API key
Máy chủ biết bạn là ai nhờ key (tính phí theo key). Ai có key của bạn là dùng được tài khoản bạn. Vì vậy: biến môi trường, không commit, thu hồi ngay khi lộ.
