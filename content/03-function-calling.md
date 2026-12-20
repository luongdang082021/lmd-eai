---
title: Function calling - để model đề xuất, code của bạn quyết định
week: 2
session: Session 2
official: yes
---
## Mục tiêu học tập
- Mô tả đúng giao thức: khai báo tool → model trả `tool_calls` → code chạy → gửi kết quả `tool` → model trả lời.
- Thiết kế schema và mô tả tool để model chọn đúng tool, đúng tham số.
- Viết vòng lặp tool **an toàn**: validate, giới hạn bước, trả lỗi cho model, phân quyền, idempotency.
- Chọn giữa function calling và Structured Outputs cho đúng việc.

Mã: [lab_agent_loop.py](examples/lab_agent_loop.py) (chạy offline với LLM giả), [a04_tools_batch_retry.py](examples/a04_tools_batch_retry.py) (Assignment 04).

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **Function calling / tool**: Model không tự chạy hàm; nó yêu cầu 'hãy chạy hàm X với tham số này', code của bạn chạy rồi trả kết quả.
- **Idempotency**: Gọi lại nhiều lần không gây tác dụng phụ lặp, ví dụ không tạo hai đơn.
- **Quyền tối thiểu**: Chỉ cấp đúng quyền cần thiết, không hơn.
- **Human-in-the-loop**: Có người xác nhận trước các hành động quan trọng.
- **Validate**: Kiểm tra tham số model đưa ra trước khi chạy.

## Bối cảnh thực tế
Model không có dữ liệu thời gian thực của bạn và không thể thực hiện hành động. Function calling là cầu nối: "tra tỷ giá", "kiểm tra tồn kho", "tạo ticket". Nó cũng là nơi **rủi ro bảo mật tập trung**: model, vốn bị ảnh hưởng bởi mọi văn bản nó đọc, đang đề xuất hành động trong hệ thống của bạn. Thiết kế tool đúng nghĩa là thiết kế **ranh giới quyền hạn**.

## Mô hình tư duy
> **Model chỉ đề xuất. Code của bạn mới là bên quyết định, thực thi và chịu trách nhiệm.**

Mỗi `tool_call` là một **đầu vào không tin cậy**, giống tham số trong request từ internet: tên có thể sai, tham số có thể thiếu hoặc bị chèn, hành động có thể không được phép với người dùng này.

## Giao thức từng bước
```text
1) Bạn gửi:   messages + tools[]
2) Model trả: assistant {content: null, tool_calls: [{id, function: {name, arguments(JSON dạng CHUỖI)}}]}
3) Bạn:       parse + validate + kiểm quyền + chạy hàm
4) Bạn gửi:   messages + assistant(tool_calls) + {role:"tool", tool_call_id:<id>, content:<kết quả dạng chuỗi>}
5) Model trả: câu trả lời cuối (hoặc đề xuất tool_call tiếp)
```
Hai chi tiết hay làm hỏng bài tập: `arguments` là **chuỗi JSON** (phải `json.loads`), và mỗi tin nhắn `tool` phải mang đúng `tool_call_id` của lời gọi tương ứng; bạn phải **thêm tin nhắn assistant chứa `tool_calls` vào lịch sử** trước các tin `tool`.
```python
import json

TOOLS = [{
    "type": "function",
    "function": {
        "name": "get_exchange_rate",
        "description": "Lấy tỷ giá hối đoái hiện tại giữa hai loại tiền theo mã ISO 4217 (ví dụ USD, VND).",
        "parameters": {
            "type": "object",
            "properties": {
                "base": {"type": "string", "description": "Mã tiền gốc, ví dụ USD"},
                "quote": {"type": "string", "description": "Mã tiền đích, ví dụ VND"},
            },
            "required": ["base", "quote"],
            "additionalProperties": False,
        },
        "strict": True,
    },
}]


def run_with_tools(client, model, user_text, registry, max_steps=5):
    messages = [{"role": "user", "content": user_text}]
    for _ in range(max_steps):
        res = client.chat.completions.create(model=model, messages=messages, tools=TOOLS)
        msg = res.choices[0].message
        if not msg.tool_calls:
            return msg.content
        messages.append(msg)                                   # giữ assistant(tool_calls) trong lịch sử
        for call in msg.tool_calls:
            try:
                args = json.loads(call.function.arguments)
                result = registry[call.function.name](**args)
                content = json.dumps({"result": result}, ensure_ascii=False)
            except Exception as error:                         # lỗi trả về cho model, không làm sập vòng lặp
                content = json.dumps({"error": f"{type(error).__name__}: {error}"})
            messages.append({"role": "tool", "tool_call_id": call.id, "content": content})
    return "Dừng: vượt số bước tối đa."
```
Lỗi hay gặp ở bài tập: tên trong `tools` không khớp tên hàm bạn đã nạp sẵn (ví dụ `get_exchange_rate`); thiếu `"type": "function"`; quên tin nhắn `assistant` chứa `tool_calls`; đưa kết quả không phải chuỗi vào `content`.

Với **Responses API**, các khái niệm giống nhau nhưng hình dạng khác: model trả các item loại `function_call`, bạn gửi lại item `function_call_output` theo `call_id`. Hãy đọc hướng dẫn function calling của đúng API bạn dùng.

## Thiết kế tool tốt
| Nguyên tắc | Vì sao | Ví dụ |
|---|---|---|
| **Mô tả viết cho model đọc**: khi nào dùng, khi nào không | Mô tả chính là "prompt" để chọn tool | "Tra tồn kho theo SKU. Không dùng để tra giá" |
| Tên động từ rõ nghĩa, ít tool trùng chức năng | Tool giống nhau gây chọn nhầm | `get_stock`, không phải `check`, `lookup`, `stock_info` cùng tồn tại |
| Tham số **hẹp và có ràng buộc**: `enum`, kiểu, `required` | Giảm không gian sai | `"unit": {"enum": ["C","F"]}` |
| `strict: true` + `additionalProperties: false` | Đầu ra khớp schema | Xem bài API |
| Ít tool (vài đến vài chục), nhóm theo ngữ cảnh | Quá nhiều tool làm chọn kém và tốn token | Chỉ nạp tool liên quan đến tác vụ hiện tại |
| Kết quả **gọn, có cấu trúc**, kèm đơn vị | Token tốn và gây nhiễu | Trả 5 trường cần, không đổ cả bản ghi |
| Tách **đọc** và **ghi** | Ghi cần kiểm soát chặt hơn | `get_order` và `cancel_order` là hai tool |
| Trả **lỗi có thể hành động** | Model tự sửa ở bước sau | `{"error": "thiếu 'quote'", "hint": "dùng mã ISO"}` |

## Điều khiển hành vi gọi tool
- `tool_choice`: `"auto"` (model tự quyết), `"required"` (bắt buộc gọi một tool), `"none"` (không gọi), hoặc chỉ định tên tool. Dùng `required` hoặc chỉ định tên khi bạn dùng function calling để **trích xuất dữ liệu** có cấu trúc.
- **Gọi song song**: model có thể trả nhiều `tool_calls` trong một lượt; bạn phải trả đủ kết quả cho **mọi** id. Có thể chạy đồng thời nếu độc lập. Tham số `parallel_tool_calls=False` tắt hành vi này; một số chế độ chặt (strict) có hạn chế liên quan, nên kiểm tra tài liệu.
- **Vòng lặp nhiều lượt**: model có thể gọi tool, nhận kết quả, rồi gọi tiếp. **Luôn có số bước tối đa** (cuối bài có lý do).

## An toàn: tham số là đầu vào không tin cậy
Hãy coi mỗi tham số như dữ liệu từ internet:
1. **Validate theo schema, rồi theo nghiệp vụ.** `sku` phải khớp mẫu và tồn tại; số lượng nằm trong khoảng; ngày hợp lệ.
2. **Chống chèn**: không ghép tham số vào câu SQL, lệnh shell, đường dẫn file hay URL. Dùng truy vấn tham số hóa, danh sách cho phép (allowlist) thư mục và tên miền; chặn đường dẫn kiểu `../../`; với tool tải URL, chặn địa chỉ nội bộ (SSRF).
3. **Phân quyền theo người dùng**, không theo model: tool chạy với **quyền của người dùng đang hỏi**, kiểm tra ở backend ("người này có xem được đơn hàng này không?"). Đừng để model quyết định `user_id` làm tham số; lấy từ phiên đăng nhập.
4. **Nguyên tắc quyền tối thiểu**: tài khoản dịch vụ cho tool chỉ có quyền cần thiết (đọc thì chỉ đọc).
5. **Hành động ghi/không đảo ngược cần duyệt**: gửi email, hoàn tiền, xóa dữ liệu phải qua xác nhận của người dùng hoặc người có thẩm quyền, kèm hạn mức.
6. **Idempotency**: tool ghi nhận khóa chống trùng; vì vòng lặp, retry hoặc model có thể gọi lặp.
7. **Kết quả tool cũng là đầu vào không tin cậy**: một trang web hay email mà tool đọc về có thể chứa chỉ dẫn độc hại (prompt injection gián tiếp), xem bài tiếp theo.
8. **Đừng đưa bí mật vào kết quả tool** hay mô tả tool: model có thể lặp lại chúng cho người dùng.

`authorize()` trong [lab_injection_guard.py](examples/lab_injection_guard.py) minh họa một lớp chính sách chạy **ở phía code của bạn** với allowlist tool, miền email, hạn mức và duyệt tay.

## Function calling hay Structured Outputs?
| Mục đích | Chọn |
|---|---|
| Model cần **hành động hoặc lấy dữ liệu ngoài** trong quá trình trả lời | Function calling |
| Chỉ cần **định dạng đầu ra** cho người dùng/hệ thống (trích xuất, phân loại) | Structured Outputs (`response_format`) |
| Trích xuất từ email, nhiều lựa chọn tool để chọn hành động | Function calling với `tool_choice` ép buộc |

Trích xuất có cấu trúc từ email là ca điển hình: định nghĩa một "tool" mô tả schema (người gửi, mức khẩn, việc cần làm), ép `tool_choice` tới nó, đọc `arguments`, validate bằng Pydantic. Nhưng nếu không có hành động nào được thực hiện, dùng thẳng Structured Outputs đơn giản hơn.

## Vòng lặp có kiểm thử: lab_agent_loop.py
`lab_agent_loop.py` cài vòng lặp bằng stdlib với: kiểm tra đối số (`validate_args`), xử lý tool không tồn tại, JSON hỏng, ngoại lệ trong tool (đều thành thông báo lỗi trả cho model), và giới hạn `max_steps`. `ScriptedLLM` cho phép bạn **viết sẵn kịch bản** model gọi sai rồi sửa, và kiểm tra vòng lặp xử lý đúng mà không tốn API:
```python
from lab_agent_loop import RATE_TOOL, ScriptedLLM, run_agent

llm = ScriptedLLM([
    {"content": None, "tool_calls": [{"id": "1", "name": "get_exchange_rate", "arguments": '{"base": "USD"}'}]},
    {"content": None, "tool_calls": [{"id": "2", "name": "get_exchange_rate",
                                      "arguments": '{"base": "USD", "quote": "VND"}'}]},
    {"content": "1 USD = 25.400 VND (minh họa).", "tool_calls": []},
])
out = run_agent(llm, [RATE_TOOL], "1 USD đổi ra bao nhiêu VND?")
assert out["status"] == "ok" and "error" in out["trace"][0]["output"]
```
Kịch bản kiểm thử nên bao gồm: tham số thiếu, kiểu sai, tool lạ, tool ném lỗi, model lặp mãi một lời gọi (kỳ vọng `max_steps_exceeded`).

## Sai lầm thực tế
| Sai lầm | Hậu quả | Cách tránh |
|---|---|---|
| Tin `arguments` luôn đúng | Lỗi dữ liệu, lỗ hổng bảo mật | Validate schema + nghiệp vụ |
| Cho model truyền `user_id` | Người dùng này xem dữ liệu người khác | Lấy từ phiên, không từ model |
| Không có số bước tối đa | Vòng lặp vô hạn, hóa đơn lớn | `max_steps`, ngân sách token |
| Nuốt lỗi tool (`except: pass`) | Model nhận kết quả rỗng và bịa | Trả lỗi có thông tin cho model |
| Quá nhiều tool mô tả giống nhau | Chọn nhầm | Gộp, mô tả rõ ranh giới |
| Tool ghi không có xác nhận hoặc idempotency | Thao tác trùng, mất kiểm soát | Duyệt tay + khóa chống trùng |
| Trả cả bản ghi lớn từ DB | Tốn token, lộ thông tin | Chỉ trả trường cần |

## Vận hành
- Log mỗi lần gọi tool: tên, đối số (che dữ liệu nhạy cảm), thời gian, kết quả/lỗi, người dùng, id lượt.
- Theo dõi: tỷ lệ gọi tool sai tên/sai tham số, số bước trung bình, tỷ lệ chạm `max_steps`, token mỗi hội thoại.
- Timeout riêng cho từng tool; tool chậm kéo cả hội thoại.

## Lab (Assignment 04 phần function calling)
1. Cài tool `get_stock(sku)` và `get_exchange_rate(base, quote)` bằng dữ liệu giả; chạy với client thật hoặc `ScriptedLLM`.
2. Viết 6 test cho vòng lặp bằng `ScriptedLLM`: thành công; tham số thiếu rồi sửa; tool lạ; tool ném lỗi; JSON hỏng; vượt `max_steps`.
3. Thêm tool ghi `reserve_stock(sku, qty)` với: hạn mức tối đa mỗi lần, khóa chống trùng, **bắt buộc xác nhận** (trả `needs_approval`) trước khi thực hiện.
4. Thử một sku chứa chuỗi tấn công (`"A100'; DROP TABLE"`, `"../../etc/passwd"`) và chứng minh code của bạn từ chối.

Tiêu chí đạt: mọi test đạt; không tin `arguments`; tool ghi có xác nhận + idempotency; nhật ký không chứa dữ liệu nhạy cảm.

## Câu hỏi phỏng vấn
- *"Function calling hoạt động thế nào và ai thực sự chạy hàm?"* Model sinh tên hàm và tham số theo schema; ứng dụng validate và chạy; kết quả gửi lại để model viết câu trả lời. Model không bao giờ tự thực thi.
- *"Làm sao đảm bảo model không làm được điều người dùng không có quyền?"* Quyền kiểm tra ở backend theo danh tính người dùng; model không quyết định danh tính; quyền tối thiểu cho tài khoản dịch vụ; duyệt tay hành động rủi ro.
- *"Vì sao cần giới hạn số vòng gọi tool?"* Tránh vòng lặp vô hạn, kiểm soát chi phí và độ trễ, ngăn model bị dẫn dắt vào chuỗi hành động dài.

## Tự kiểm tra
- [ ] Vẽ lại được dãy tin nhắn của một lượt function calling với `tool_call_id`
- [ ] Liệt kê được ít nhất 5 biện pháp an toàn cho tham số tool
- [ ] Biết khi nào dùng function calling, khi nào dùng Structured Outputs
