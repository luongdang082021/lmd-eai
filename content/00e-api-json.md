---
title: HTTP, API và JSON
week: 0
session: Nền tảng
official: no
---
## Mục tiêu học tập
- Mô tả một lời gọi HTTP: URL, method, header, body, mã trạng thái, và đọc được response.
- Giải thích được SDK làm gì bên dưới, và cấu hình đúng **timeout** và **retry**.
- Biết các bẫy của JSON và cách đọc lỗi 4xx/5xx để quyết định hành động.

Thử offline: [w0_02_json_and_requests.py](examples/w0_02_json_and_requests.py).

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **API**: Cổng để chương trình này nhờ chương trình khác làm việc qua mạng.
- **JSON**: Định dạng chữ để trao đổi dữ liệu, ví dụ {"ten": "An", "tuoi": 20}.
- **HTTP status code**: Mã số trả về: 200 là thành công, 429 là gọi quá nhiều, 500 là lỗi phía máy chủ.
- **Timeout**: Thời gian tối đa chờ. Quá thì bỏ cuộc thay vì chờ mãi.
- **Idempotent**: Gọi một lần hay nhiều lần cũng cho kết quả như nhau, nên thử lại không gây hại. Tạo đơn hàng thì không idempotent.

## Bối cảnh thực tế
Mọi dịch vụ LLM, vector DB và công cụ bạn dùng trong khóa đều là **API qua HTTP**. Khi SDK ném một ngoại lệ khó hiểu, người hiểu HTTP đọc ra ngay: sai khóa, sai tên model, hết hạn mức hay máy chủ quá tải. Người không hiểu thì thử đổi code ngẫu nhiên.

## Một lời gọi HTTP gồm gì
| Phần | Ý nghĩa | Ví dụ |
|---|---|---|
| URL | Đích đến: giao thức, máy chủ, đường dẫn | `https://api.openai.com/v1/chat/completions` |
| Method | Hành động | `GET` (đọc), `POST` (tạo/gửi dữ liệu), `PUT`/`PATCH`, `DELETE` |
| Header | Siêu dữ liệu | `Authorization: Bearer <key>`, `Content-Type: application/json` |
| Body | Nội dung | JSON chứa model và messages |
| Status | Kết quả | `200`, `401`, `429`, `503` |

Một lời gọi thật bằng `curl` (đây là đúng những gì SDK gửi giúp bạn):
```text
curl https://api.openai.com/v1/chat/completions \
  -H "Authorization: Bearer $OPENAI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model": "<tên-model>", "messages": [{"role": "user", "content": "Xin chào"}]}'
```
Tên model và địa chỉ có thể khác theo nhà cung cấp (Azure dùng endpoint riêng theo tài nguyên và tên triển khai), nên luôn đối chiếu tài liệu.

## Mã trạng thái và quyết định xử lý
| Mã | Nghĩa | Thử lại? | Việc cần làm |
|---|---|---|---|
| 200 | Thành công | | Kiểm tra `finish_reason` (xem bài sau) |
| 400 | Yêu cầu sai: thiếu/sai tham số, vượt giới hạn ngữ cảnh | Không | Đọc thông báo lỗi, sửa tham số hoặc cắt bớt đầu vào |
| 401 | Xác thực thất bại | Không | Kiểm tra key, khoảng trắng thừa, key đã bị thu hồi |
| 403 | Không có quyền (tổ chức, khu vực, model) | Không | Kiểm tra quyền truy cập |
| 404 | Không tìm thấy: sai tên model hoặc tên triển khai | Không | Kiểm tra tên |
| 408 / timeout | Quá thời gian | Có | Thử lại có backoff |
| 429 | Quá nhiều yêu cầu **hoặc hết hạn mức** | Có (kèm chờ) | Đọc nội dung lỗi: nếu hết credit thì thử lại vô ích |
| 500-503 | Lỗi phía máy chủ | Có | Backoff; theo dõi trang trạng thái nhà cung cấp |

Lỗi 429 có hai nghĩa khác nhau dễ nhầm: **bị giới hạn tốc độ** (chờ rồi được) và **hết hạn mức/thanh toán** (chờ bao lâu cũng không được). Luôn đọc `error.message`.

## Timeout, retry và tính idempotent
- **Timeout**: đặt rõ cho mọi lời gọi mạng. Mặc định của nhiều SDK rất dài (tính theo phút); một yêu cầu treo có thể giữ cả luồng xử lý. Hãy kiểm tra giá trị mặc định trong tài liệu phiên bản bạn dùng và đặt giá trị phù hợp.
- **Retry**: SDK OpenAI mặc định tự thử lại một số lần với lỗi tạm thời (có thể chỉnh bằng `max_retries`). Biết điều này để **không bọc retry chồng retry** làm số lần gọi nhân lên.
- **Idempotent**: gọi lại không gây tác dụng phụ lặp. Lời gọi sinh văn bản thì an toàn để thử lại (chỉ tốn tiền); nhưng nếu bạn thử lại một thao tác **tạo đơn hàng** hay **gửi email** sau lỗi timeout, có thể tạo bản sao. Với tác dụng phụ, dùng khóa chống trùng (idempotency key) hoặc kiểm tra trước khi làm lại.

## Streaming
Thay vì chờ toàn bộ câu trả lời, máy chủ gửi từng phần (server-sent events). Người dùng thấy chữ xuất hiện ngay, **cảm giác nhanh hơn rất nhiều** dù tổng thời gian tương đương. Đánh đổi: khó hơn khi cần kiểm tra toàn bộ đầu ra trước khi hiển thị, và phải xử lý đứt kết nối giữa chừng.

## JSON và những bẫy thường gặp
```python
import json

body = {"model": "m", "messages": [{"role": "user", "content": "Xin chào"}], "temperature": 0}
text = json.dumps(body, ensure_ascii=False)       # dict -> chuỗi
back = json.loads(text)                            # chuỗi -> dict

raw = '{"a": 1, "a": 2}'
print(json.loads(raw))                             # {'a': 2}: khóa trùng, giá trị cuối thắng, không báo lỗi
print(json.dumps({"x": float("nan")}))             # 'NaN' không phải JSON chuẩn: nhiều hệ thống từ chối
```
- JSON chỉ có: object, array, string, number, boolean, null. **Không có** ngày giờ, tập hợp, tuple, chú thích hay dấu phẩy thừa cuối.
- Số lớn có thể mất độ chính xác ở một số ngôn ngữ (JavaScript chỉ chính xác đến 2^53). Với mã định danh lớn, dùng chuỗi.
- Đầu ra LLM "gần như JSON" hay có: bao bởi hàng rào markdown (ba dấu huyền kèm chữ json), dấu nháy đơn, dấu phẩy thừa, lời dẫn thừa. Đừng tự cắt chuỗi bằng regex ngẫu hứng; hãy dùng **Structured Outputs** (Tuần 1-2) và luôn `try/except json.JSONDecodeError`.

## Đọc response của một API sinh văn bản
```python
data = {
    "id": "resp_demo",
    "choices": [{"index": 0, "finish_reason": "stop",
                 "message": {"role": "assistant", "content": "Chào bạn!"}}],
    "usage": {"prompt_tokens": 9, "completion_tokens": 4, "total_tokens": 13},
}
choice = data["choices"][0]
print(choice["message"]["content"], choice["finish_reason"], data["usage"]["total_tokens"])
```
`KeyError` nghĩa là cấu trúc không như bạn tưởng: **in cả response ra xem trước khi đoán**. Với SDK, bạn truy cập thuộc tính (`res.choices[0].message.content`) thay vì khóa.

## Vận hành: những thứ cần ghi lại
Khi cần hỏi hỗ trợ nhà cung cấp hoặc điều tra sự cố, bạn cần: thời điểm, **request id** (thường có trong header hoặc đối tượng phản hồi), tên model, mã lỗi, nội dung lỗi (không kèm key). Hãy log chúng ngay từ đầu.

## Sai lầm thực tế
- Thử lại vô tận khi gặp 401 hoặc 400.
- Tưởng 429 luôn là "chờ chút": thực ra có thể do hết tiền.
- Không đặt timeout, một lời gọi treo làm nghẽn cả dịch vụ.
- Parse JSON từ model bằng cắt chuỗi, hỏng khi có thêm một câu dẫn.
- Log nguyên header `Authorization` khi gỡ lỗi rồi để lộ key trong log.

## Lab
1. Chạy `w0_02_json_and_requests.py`, rồi sửa nó để tự dựng body, "gửi" tới một hàm giả trả về response mẫu với `finish_reason` là `length`; in cảnh báo "câu trả lời bị cắt".
2. Viết hàm `should_retry(status: int, message: str) -> bool` theo bảng trên, trong đó 429 với nội dung chứa từ "quota" hoặc "billing" thì **không** thử lại. Viết test cho 8 trường hợp.
3. Viết `safe_loads(text)` thử parse JSON, nếu lỗi thì thử bóc hàng rào markdown một lần; ngoài ra ném lỗi rõ ràng. Test với 5 chuỗi.

Tiêu chí đạt: mọi test đạt; không có `except:` trần; hàm trả kết quả xác định.

## Câu hỏi phỏng vấn
- *"Vì sao thử lại thao tác gửi email sau timeout có thể nguy hiểm?"* Yêu cầu có thể đã được xử lý nhưng phản hồi bị mất; thử lại tạo bản sao. Cần idempotency key hoặc kiểm tra trạng thái trước.
- *"429 có luôn đồng nghĩa với việc chỉ cần chờ?"* Không: có thể là hết hạn mức; phải đọc nội dung lỗi.

## Tự kiểm tra
- [ ] Giải thích được SDK thực chất gửi gì khi bạn gọi một hàm
- [ ] Phân loại được các mã lỗi thành nên/không nên thử lại
- [ ] Biết đặt timeout và hiểu `max_retries` mặc định của SDK
