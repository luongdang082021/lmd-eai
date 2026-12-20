---
title: Lỗi thường gặp và cách tự gỡ lỗi
week: 0
session: Nền tảng
official: no
---
## Mục tiêu học tập
- Có **quy trình** gỡ lỗi thay vì thử ngẫu nhiên.
- Nhận ra ngay các lỗi cài đặt, Python và API hay gặp nhất, và xử lý đúng.
- Biết cách đặt câu hỏi để người khác (hoặc trợ lý AI) giúp được nhanh.

## Quy trình 6 bước
1. **Đọc thông báo lỗi tới dòng cuối**, rồi tìm dòng chỉ file và số dòng của **code của bạn** (không phải thư viện).
2. **Tái hiện** lỗi ổn định. Lỗi không tái hiện được thì chưa sửa được.
3. **Thu nhỏ** ví dụ: xóa dần đến khi còn đoạn ngắn nhất vẫn lỗi.
4. **Đặt giả thuyết** ("tôi nghĩ biến này là None") và **kiểm chứng** bằng `print`, `breakpoint()` hoặc test, không đoán.
5. **Sửa nguyên nhân gốc**, không sửa triệu chứng (ví dụ đừng bọc `try/except` để im lỗi).
6. **Ghi lại** vào nhật ký lỗi và thêm test để không tái phát.

## Cài đặt và môi trường
| Triệu chứng | Nguyên nhân | Cách xử lý |
|---|---|---|
| `python` không được nhận diện | Chưa thêm vào PATH | Cài lại với "Add to PATH", hoặc dùng `py` (Windows) / `python3` (macOS, Linux) |
| `ModuleNotFoundError: No module named 'openai'` | Chưa cài, hoặc chưa kích hoạt `.venv`, hoặc cài vào Python khác | Kích hoạt venv rồi `python -m pip install openai` |
| `pip install` báo từ chối quyền hoặc "externally managed" | Cài vào Python hệ thống | Dùng môi trường ảo |
| PowerShell không cho kích hoạt venv | Chính sách thực thi script | `Set-ExecutionPolicy -Scope Process RemoteSigned` |
| `No such file or directory` | Đang đứng sai thư mục, sai đường dẫn tương đối | `pwd`, `ls`, dùng `Path(__file__).parent` |
| Lỗi chứng chỉ SSL, kết nối bị chặn | Proxy, VPN, tường lửa công ty | Hỏi quản trị mạng; không tắt xác minh chứng chỉ để "cho qua" |
| `UnicodeDecodeError` / chữ Việt hỏng | Không chỉ rõ UTF-8 | Luôn `encoding="utf-8"` khi mở file |
| Chạy được ở máy bạn, hỏng ở CI | Khác phiên bản/thiếu thư viện | Cài từ `requirements.txt` trong môi trường sạch |

## Python
| Lỗi | Ý nghĩa | Hướng xử lý |
|---|---|---|
| `IndentationError` | Thụt dòng sai, lẫn tab và dấu cách | Dùng 4 dấu cách, bật hiển thị khoảng trắng |
| `NameError` | Dùng tên chưa tạo hoặc gõ sai | Kiểm tra chính tả và thứ tự khai báo |
| `TypeError` | Sai kiểu (cộng chuỗi với số, gọi hàm thiếu đối số) | In `type(x)`; đọc kỹ chữ ký hàm |
| `KeyError: 'abc'` | Khóa không có trong dict | In dict ra; dùng `.get` nếu tùy chọn |
| `IndexError` | Chỉ số vượt độ dài | Kiểm tra độ dài; trường hợp rỗng |
| `AttributeError: 'NoneType'...` | Một hàm trả `None` mà bạn tưởng có giá trị | Truy ngược xem giá trị `None` đến từ đâu |
| `json.JSONDecodeError` | Chuỗi không phải JSON hợp lệ | In `repr(text)` để thấy ký tự thừa |
| `RecursionError` | Đệ quy không có điểm dừng | Kiểm tra điều kiện dừng |

## API và LLM
| Lỗi hoặc triệu chứng | Nguyên nhân thường gặp | Xử lý |
|---|---|---|
| Thiếu `OPENAI_API_KEY` | Đặt biến ở cửa sổ khác | Đặt lại trong cùng terminal; kiểm tra `bool(os.getenv("..."))` |
| 401 | Key sai, thừa khoảng trắng, đã bị thu hồi | Tạo key mới |
| 404 / model not found | Sai tên model hoặc sai tên triển khai Azure | Dùng đúng tên trong tài khoản |
| 400 vượt độ dài ngữ cảnh | Prompt + lịch sử quá dài | Cắt bớt, tóm tắt, giảm số đoạn truy xuất |
| 429 | Giới hạn tốc độ **hoặc** hết hạn mức | Đọc nội dung lỗi; backoff; kiểm tra thanh toán |
| Câu trả lời bị cắt | `finish_reason == "length"` | Tăng giới hạn đầu ra hoặc yêu cầu ngắn hơn |
| Đầu ra JSON hỏng | Model thêm lời dẫn, hàng rào markdown | Dùng Structured Outputs; validate; thử lại có thông báo lỗi |
| Kết quả mỗi lần một khác | Tính ngẫu nhiên | Hạ temperature, đánh giá trên tập mẫu, thiết kế chịu dao động |
| Mô hình "không nghe lời" | Prompt mơ hồ, mâu thuẫn, hoặc dữ liệu chứa chỉ dẫn | Đơn giản hóa luật, tách dữ liệu, thêm ví dụ, đo |
| Hóa đơn tăng bất thường | Lịch sử dài, đầu ra dài, vòng lặp agent, gọi lặp | Log token từng lời gọi, đặt giới hạn bước và ngân sách |

## Cách đặt câu hỏi tốt
Câu hỏi tốt được trả lời nhanh gấp nhiều lần. Một "ví dụ tối thiểu tái hiện được" gồm:
1. **Mục tiêu**: bạn muốn làm gì (một câu).
2. **Điều đã xảy ra**: thông báo lỗi **đầy đủ**, không chụp mờ.
3. **Điều bạn mong đợi**.
4. **Đoạn code ngắn nhất** vẫn gây lỗi, cùng dữ liệu mẫu (đã xóa bí mật).
5. **Môi trường**: hệ điều hành, phiên bản Python và thư viện (`python --version`, `pip show openai`).
6. **Điều đã thử**.

**Không bao giờ dán API key, dữ liệu khách hàng hay tài liệu mật** khi hỏi người khác hoặc trợ lý AI.

## Lab: nhật ký lỗi
Tạo file `nhat-ky-loi.md` với mẫu sau và điền ít nhất 5 lỗi thật trong 5 tuần học:
```text
## <ngày> - <tên lỗi ngắn>
- Triệu chứng:
- Nguyên nhân gốc:
- Cách xác minh:
- Cách sửa:
- Cách phòng (test, kiểm tra, thói quen):
```
Tiêu chí đạt: mỗi mục có "nguyên nhân gốc" chứ không chỉ "đã sửa"; ít nhất 2 mục kèm test mới.

## Câu hỏi phỏng vấn
- *"Bạn gỡ lỗi một hệ thống LLM trả lời sai thế nào?"* Tái hiện bằng đầu vào cụ thể; xem log prompt thực tế và ngữ cảnh truy xuất; tách lỗi theo tầng (dữ liệu, truy xuất, prompt, model, hậu xử lý); thay một biến mỗi lần; thêm ca vào bộ đánh giá để không tái phát.

## Tự kiểm tra
- [ ] Nêu được 6 bước gỡ lỗi
- [ ] Phân biệt được 429 do giới hạn tốc độ với 429 do hết hạn mức
- [ ] Viết được một "ví dụ tối thiểu tái hiện" cho lỗi của bạn
