---
title: Lần đầu gọi API - từ "hello" đến chatbot dòng lệnh
week: 0
session: Nền tảng
official: no
---
## Mục tiêu học tập
- Gọi thành công một mô hình, đọc đúng các trường của kết quả (nội dung, `finish_reason`, `usage`).
- Phân biệt Chat Completions (dùng trong khóa) và Responses API (hướng mới của OpenAI), biết cách dịch giữa hai bên.
- Xây chatbot dòng lệnh có lịch sử và giới hạn độ dài, có xử lý lỗi và đo chi phí.

Code: [w0_06_first_call.py](examples/w0_06_first_call.py) (cần key), [w0_03_mini_chatbot.py](examples/w0_03_mini_chatbot.py) (offline).

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **Responses API**: Cách gọi model hiện OpenAI khuyên dùng cho dự án mới.
- **Deployment (Azure)**: Tên bạn đặt cho một bản model đã cài trên Azure. Code gọi theo tên này.
- **Biến môi trường**: Nơi cất API key và tên model ngoài code.
- **Hạn mức**: Số tiền hoặc số lượt gọi tối đa tài khoản được dùng.

## Bối cảnh thực tế
Gọi API lần đầu thì dễ; điều phân biệt là bạn có biết khi nào câu trả lời **bị cắt**, mất bao nhiêu **token**, lỗi nào **nên thử lại**, và đã đặt **giới hạn chi tiêu** chưa. Phần lớn "sự cố đầu tiên" của dự án LLM là hóa đơn bất ngờ hoặc câu trả lời bị cắt cụt mà không ai biết.

## Bước 1: lấy key và đặt hàng rào chi phí
1. Tạo tài khoản trên nền tảng API (tách biệt với gói ChatGPT) và tạo API key; sao chép ngay.
2. Vào phần thanh toán/giới hạn, **đặt ngân sách tối đa và cảnh báo** thấp khi mới học.
3. Dùng Azure OpenAI thì lấy từ quản trị viên: endpoint, key, **tên triển khai (deployment)** và `api_version`. Với Azure, tham số `model` là **tên triển khai** bạn đặt, không phải tên model gốc.
4. Đặt key vào biến môi trường (xem bài cài môi trường), tuyệt đối không ghi vào code.

Giá và danh sách model thay đổi liên tục, hãy xem tài liệu chính thức; trong code, **đặt tên model qua biến môi trường** để đổi không phải sửa code.

## Bước 2: Chat Completions (API dùng trong khóa)
```python
import os

from openai import OpenAI

client = OpenAI(timeout=30.0, max_retries=2)          # đặt timeout rõ ràng
model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")        # đổi model không cần sửa code

res = client.chat.completions.create(
    model=model,
    temperature=0,
    messages=[
        {"role": "system", "content": "Bạn là trợ lý, trả lời ngắn gọn bằng tiếng Việt."},
        {"role": "user", "content": "Token trong AI là gì? Trả lời trong 2 câu."},
    ],
)
choice = res.choices[0]
print(choice.message.content)
print(choice.finish_reason, res.usage.prompt_tokens, res.usage.completion_tokens)
```
Đọc từng trường:
| Trường | Ý nghĩa | Việc cần làm |
|---|---|---|
| `choices[0].message.content` | Câu trả lời | Có thể là `None` nếu model gọi tool hoặc từ chối |
| `finish_reason` | Lý do dừng | `stop` bình thường; **`length` = bị cắt** (tăng giới hạn hoặc rút ngắn); `tool_calls` = model muốn gọi hàm; `content_filter` = bị bộ lọc nội dung chặn |
| `usage` | Token vào, ra, tổng | Đây là cơ sở tính tiền; log mọi lần gọi |

## Bước 3: Responses API (hướng mới)
OpenAI khuyến nghị **Responses API cho dự án mới**, còn Chat Completions vẫn được hỗ trợ. Sự khác biệt chính: đầu vào/đầu ra là các **item** có kiểu (không chỉ tin nhắn), có sẵn công cụ tích hợp, trạng thái hội thoại có thể được máy chủ giữ (`previous_response_id`), và có tiện ích `output_text`.
```python
import os

from openai import OpenAI

client = OpenAI()
response = client.responses.create(
    model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
    instructions="Bạn là trợ lý, trả lời ngắn gọn bằng tiếng Việt.",
    input="Token trong AI là gì? Trả lời trong 2 câu.",
)
print(response.output_text)
```
| Chat Completions | Responses |
|---|---|
| `messages=[{role, content}]` | `input=` (chuỗi hoặc danh sách item) và `instructions=` |
| `res.choices[0].message.content` | `response.output_text` |
| Quản lý lịch sử tự làm | Có thể nối bằng `previous_response_id` hoặc Conversations API |
| `response_format` | `text={"format": {...}}` |
Khóa học dùng Chat Completions vì đa số tài liệu, bài tập và thư viện (LangChain, nhiều nhà cung cấp tương thích) vẫn xoay quanh nó. Hãy hiểu cả hai, vì trong công việc bạn sẽ gặp cả hai. Lưu ý: tính **lưu trữ mặc định** của phản hồi khác nhau giữa các API và theo cấu hình tài khoản; với dữ liệu nhạy cảm hãy đọc tài liệu và đặt `store` phù hợp.

## Bước 4: Azure OpenAI
```python
import os

from openai import AzureOpenAI

client = AzureOpenAI(
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    api_version=os.environ["AZURE_OPENAI_API_VERSION"],
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
)
res = client.chat.completions.create(
    model=os.environ["AZURE_OPENAI_DEPLOYMENT"],       # tên TRIỂN KHAI
    messages=[{"role": "user", "content": "Xin chào"}],
)
```

## Bước 5: streaming
```python
stream = client.chat.completions.create(
    model=model, stream=True,
    messages=[{"role": "user", "content": "Giải thích RAG trong 3 câu."}],
)
parts = []
for chunk in stream:
    if chunk.choices and chunk.choices[0].delta.content:
        piece = chunk.choices[0].delta.content
        parts.append(piece)
        print(piece, end="", flush=True)
answer = "".join(parts)
```
Streaming cải thiện độ trễ cảm nhận. Lưu ý: số token dùng mặc định không có trong luồng trừ khi bạn yêu cầu (xem tùy chọn `stream_options` trong tài liệu).

## Bước 6: chatbot có lịch sử
Mô hình không nhớ; **bạn** gửi lại lịch sử. Vấn đề: lịch sử lớn dần, chi phí và độ trễ tăng, rồi vượt cửa sổ ngữ cảnh. Cách xử lý đơn giản nhất là **cửa sổ trượt**: giữ system + N lượt gần nhất.
```python
def trim_history(messages: list[dict], keep_last: int = 6) -> list[dict]:
    system = [m for m in messages if m["role"] == "system"]
    rest = [m for m in messages if m["role"] != "system"]
    return system + rest[-keep_last:]


def chat_turn(client, model: str, history: list[dict], user_text: str) -> str:
    history.append({"role": "user", "content": user_text})
    res = client.chat.completions.create(model=model, messages=trim_history(history))
    answer = res.choices[0].message.content or ""
    history.append({"role": "assistant", "content": answer})
    return answer
```
Các chiến lược nâng cao hơn: tóm tắt phần cũ thành một đoạn, lưu "sự kiện quan trọng" riêng, hoặc truy xuất lại bằng embeddings. Mỗi cách đều có đánh đổi giữa chi phí, độ trung thực và độ phức tạp.

## Vận hành: checklist cho mọi lời gọi
- Đặt `timeout`, hiểu `max_retries`; không bọc retry chồng retry.
- Log: model, token vào/ra, độ trễ, `finish_reason`, request id; không log key hay dữ liệu cá nhân.
- Kiểm tra `finish_reason == "length"` và xử lý (không im lặng trả câu cụt).
- Đặt giới hạn `max_tokens` hợp lý để chặn chi phí đầu ra bất ngờ.
- Tên model ở biến môi trường; cố định phiên bản (pin) model khi cần kết quả ổn định.

## Sai lầm thực tế
| Triệu chứng | Nguyên nhân thường gặp | Cách xử lý |
|---|---|---|
| "Chưa có OPENAI_API_KEY" | Đặt biến ở terminal khác hoặc quên kích hoạt venv | Đặt lại trong cùng terminal, in `bool(os.getenv(...))` để kiểm tra (không in giá trị) |
| 401 | Key sai, thừa khoảng trắng, đã thu hồi | Tạo key mới, dán lại |
| 404 model not found | Sai tên model hoặc, với Azure, sai tên triển khai | Dùng đúng tên trong tài khoản của bạn |
| 429 | Gọi quá nhanh **hoặc hết hạn mức** | Đọc nội dung lỗi, kiểm tra thanh toán |
| Câu trả lời cụt | `finish_reason == "length"` | Tăng giới hạn đầu ra hoặc yêu cầu ngắn gọn hơn |
| `content` là `None` | Model gọi tool hoặc từ chối | Kiểm tra `tool_calls` và trường refusal |

## Lab
1. Chạy `w0_06_first_call.py`; ghi lại token vào/ra và thời gian. Nếu chưa có key, chạy `w0_03_mini_chatbot.py --demo` và viết ra 3 điểm khác với chatbot dùng LLM thật.
2. Viết `ask(client, model, question) -> dict` trả `{"text", "finish_reason", "prompt_tokens", "completion_tokens", "seconds"}`. Viết test dùng đối tượng client giả (không gọi mạng).
3. Mở rộng thành chatbot dòng lệnh có `trim_history`, in tổng token và chi phí ước tính sau mỗi lượt (dùng `lab_cost_estimator.py` với giá giả định).
4. Cố ý đặt `max_tokens` rất nhỏ và xác nhận chương trình in cảnh báo bị cắt.

Tiêu chí đạt: không có key trong code hay lịch sử git; có test chạy không cần mạng; xử lý được `length` và lỗi 401/429.

## Câu hỏi phỏng vấn
- *"Khác biệt chính giữa Chat Completions và Responses?"* Responses dùng item có kiểu, hỗ trợ công cụ tích hợp và trạng thái do máy chủ giữ, là API được khuyến nghị cho dự án mới; Chat Completions vẫn được hỗ trợ và phổ biến trong hệ sinh thái.
- *"Làm sao chatbot 'nhớ' hội thoại và vấn đề là gì?"* Ứng dụng gửi lại lịch sử; chi phí, độ trễ và nguy cơ vượt ngữ cảnh tăng theo độ dài; cần cửa sổ trượt, tóm tắt hoặc truy xuất.

## Tự kiểm tra
- [ ] Đọc đúng `finish_reason` và `usage`
- [ ] Giải thích được tham số `model` khi dùng Azure
- [ ] Viết được vòng chat có lịch sử và giới hạn độ dài
