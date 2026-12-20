---
title: Agent và LangGraph - vòng lặp, trạng thái, giới hạn, đánh giá, an toàn
week: 5
session: Tự đề xuất
official: no
---
## Mục tiêu học tập
- Phân biệt **chain, workflow có cấu trúc và agent**, và chọn mức tự chủ **tối thiểu đủ dùng**.
- Cài vòng lặp agent từ đầu (không framework) để hiểu cơ chế; rồi dùng LangGraph cho trạng thái, bộ nhớ, rẽ nhánh.
- Đặt **giới hạn** (bước, thời gian, tiền), xử lý lỗi công cụ, và **kiểm thử xác định** bằng mô hình kịch bản.
- Đánh giá agent theo **quỹ đạo** và áp dụng bảo mật: quyền tối thiểu, xác nhận hành động, chống prompt injection.

Mã: [lab_agent_loop.py](examples/lab_agent_loop.py), [lab_injection_guard.py](examples/lab_injection_guard.py). Nền: bài [Function calling](#/lesson/03-function-calling) và [An toàn](#/lesson/04-safety).

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **Agent**: Chương trình dùng model để tự quyết định gọi công cụ nào, làm bước nào, lặp đến khi xong.
- **ReAct**: Vòng lặp: nghĩ, hành động bằng công cụ, quan sát kết quả.
- **LangGraph**: Thư viện dựng agent dưới dạng đồ thị các bước.
- **Checkpointer**: Nơi lưu trạng thái để agent tiếp tục sau khi dừng.
- **Human-in-the-loop**: Có người xác nhận trước các hành động quan trọng.
- **Indirect prompt injection**: Lệnh độc hại nằm trong tài liệu hoặc web mà agent đọc.

## Bối cảnh thực tế
"Agent" là từ bị lạm dụng. Trong thực tế, phần lớn giá trị đến từ **workflow có cấu trúc** (các bước cố định, mỗi bước có thể dùng LLM). Agent thật sự (model tự chọn công cụ và số bước) mang lại linh hoạt nhưng đổi lại **khó dự đoán, khó kiểm thử, đắt hơn, rủi ro hơn**. Kỹ sư có kinh nghiệm bắt đầu từ đơn giản nhất và chỉ tăng tự chủ khi có bằng chứng cần thiết.

## Thang tự chủ
| Mức | Mô tả | Ví dụ | Khi dùng |
|---|---|---|---|
| 1. Một lời gọi | Một prompt, một đầu ra | Phân loại ticket | Đa số tác vụ |
| 2. Chain/workflow cố định | Các bước biết trước, code điều khiển | Trích xuất → kiểm tra → tóm tắt | Quy trình ổn định |
| 3. Định tuyến | Model chọn **nhánh** trong tập cố định | Phân loại yêu cầu rồi chạy workflow tương ứng | Nhiều loại yêu cầu |
| 4. Agent vòng lặp | Model chọn công cụ và số bước | Tra cứu nhiều nguồn rồi tổng hợp | Nhiệm vụ mở, bước không biết trước |
| 5. Nhiều agent | Nhiều vai phối hợp | Hiếm khi cần; thêm độ phức tạp lớn | Chỉ khi chứng minh được lợi ích |
Quy tắc: **lên một mức chỉ khi mức hiện tại không đạt trên bộ đánh giá.**

## Mô hình tư duy: model đề xuất, code quyết định
Vòng lặp agent bản chất đơn giản:
```
messages = [system, user]
lặp tối đa N bước:
    phản hồi = model(messages, tools)
    nếu không có tool_calls: trả về phản hồi.text
    với mỗi tool_call: kiểm tra quyền + tham số -> chạy -> thêm kết quả (kể cả lỗi) vào messages
nếu hết bước: dừng có kiểm soát
```
`lab_agent_loop.py` cài đúng vòng này với: `Tool` (tên, mô tả, schema, hàm), `validate_args`, `execute` (bắt mọi lỗi thành JSON trả cho model), `run_agent(llm, tools, user_message, max_steps)` và `ScriptedLLM` để chạy offline. Điều đáng học: **model chỉ đề xuất; code kiểm tra và thực thi**; lỗi công cụ là *thông tin cho model* chứ không phải sự cố làm sập vòng lặp.

## Công cụ tốt
```python
from langchain_core.tools import tool


@tool
def is_palindrome(text: str) -> bool:
    """Kiểm tra chuỗi có phải palindrome không (bỏ qua khoảng trắng, dấu câu, hoa thường).
    Dùng khi người dùng hỏi một từ/cụm từ có đọc xuôi ngược như nhau không."""
    s = "".join(c.lower() for c in text if c.isalnum())
    return s == s[::-1]
```
Docstring **là prompt của công cụ**: nó quyết định model có chọn đúng công cụ không. Viết: công cụ làm gì, khi nào dùng và khi nào **không** dùng, định dạng tham số. Thiết kế: ít công cụ, tên rõ, tham số có kiểu và ràng buộc, kết quả ngắn gọn có cấu trúc, lỗi có thông điệp hành động được ("không tìm thấy mã 'X'; mã hợp lệ có dạng ABC-123").

## ReAct nhanh với framework
```python
from langchain.agents import create_agent          # LangChain/LangGraph 1.x

app = create_agent(model=llm, tools=[is_palindrome],
                   system_prompt="Bạn là trợ lý. Dùng công cụ khi cần; không đoán.")
out = app.invoke({"messages": [("human", "'level' có đối xứng không?")]})
print(out["messages"][-1].content)
```
Ghi chú phiên bản: từ LangChain/LangGraph 1.0, `langgraph.prebuilt.create_react_agent` được thay bằng `langchain.agents.create_agent` (tham số `prompt` thành `system_prompt`, có thêm cơ chế middleware). Mã cũ còn chạy ở một số phiên bản nhưng bị đánh dấu lỗi thời; **cố định phiên bản (pin) và đọc ghi chú phát hành**.

## Tự dựng đồ thị với LangGraph
LangGraph mô hình hóa agent như **đồ thị trạng thái**: nút (hàm), cạnh (luồng), cạnh có điều kiện (rẽ nhánh), **trạng thái** chia sẻ, và **checkpointer** lưu trạng thái theo luồng hội thoại.
```python
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode

tools = [is_palindrome]
model = llm.bind_tools(tools)


def chatbot(state: MessagesState):
    return {"messages": [model.invoke(state["messages"])]}


def route(state: MessagesState):
    return "tools" if state["messages"][-1].tool_calls else END


g = StateGraph(MessagesState)
g.add_node("chatbot", chatbot)
g.add_node("tools", ToolNode(tools))
g.add_edge(START, "chatbot")
g.add_conditional_edges("chatbot", route, ["tools", END])
g.add_edge("tools", "chatbot")
app = g.compile(checkpointer=MemorySaver())

config = {"configurable": {"thread_id": "user-42"}, "recursion_limit": 12}
app.invoke({"messages": [("human", "Tôi tên Dang")]}, config)
print(app.invoke({"messages": [("human", "Tôi tên gì?")]}, config)["messages"][-1].content)
```
- **`thread_id`** tách các hội thoại: cùng id thì có "trí nhớ"; id khác thì không. Đây là cách tách dữ liệu giữa người dùng: thread_id phải do **tầng dịch vụ gán từ danh tính đã xác thực**.
- `MemorySaver` lưu trong bộ nhớ (mất khi khởi động lại): production dùng checkpointer bền (SQLite/Postgres...).
- `recursion_limit` là **lưới an toàn chống vòng lặp vô hạn** (vượt thì ném lỗi `GraphRecursionError`); đặt thấp và xử lý lỗi.
- Công cụ bị kẹt vòng: kiểm tra **điều kiện thoát** của `route`, cạnh `tools → chatbot`, và xem trace.
- **Bộ nhớ dài hạn khác bộ nhớ hội thoại**: lưu sự kiện về người dùng cần quy trình riêng (lưu gì, ai xem, xóa thế nào); đừng tự động ghi mọi thứ vào "bộ nhớ".
- **Human-in-the-loop**: LangGraph cho phép ngắt trước nút nhạy cảm để người duyệt rồi tiếp tục.

## Giới hạn và kiểm soát
| Giới hạn | Cách | Vì sao |
|---|---|---|
| Số bước | `max_steps` / `recursion_limit` | Chống vòng lặp vô hạn, chi phí |
| Thời gian | Timeout tổng và theo công cụ | Chống treo |
| Ngân sách token/tiền | Đếm và dừng khi vượt | Chống chi phí bất ngờ |
| Số lần gọi mỗi công cụ | Đếm theo công cụ | Chống lạm dụng, kiệt giới hạn tốc độ |
| Phát hiện lặp | Cùng công cụ + cùng tham số lặp lại | Model "xoay vòng" |
| Kết quả công cụ | Cắt độ dài, bỏ dữ liệu nhạy cảm | Giảm chi phí và rò rỉ |
Khi chạm giới hạn: **dừng có kiểm soát** và trả lời trung thực ("chưa hoàn thành, đã thử A, B"), không im lặng, không nói dối thành công.

## Bảo mật cho agent
Agent là nơi rủi ro **tập trung**: nó đọc nội dung không tin cậy (web, email, tài liệu) **và** có quyền hành động. Đây là điều kiện của **indirect prompt injection** (lệnh độc hại nằm sẵn trong tài liệu, email hoặc trang web mà model đọc).
1. **Quyền tối thiểu**: mỗi công cụ chỉ làm việc hẹp; tài khoản/token của công cụ chỉ có quyền cần thiết, **ưu tiên chỉ đọc**.
2. **Xác nhận bởi người** trước hành động không hoàn tác hoặc có hệ quả bên ngoài (gửi, xóa, chuyển tiền, đăng).
3. **Coi mọi nội dung công cụ trả về là dữ liệu không tin cậy**: bọc và ghi rõ (`wrap_untrusted`), không để nó trở thành chỉ thị; ghi nhận `injection_score` để cảnh báo.
4. **Chính sách ở code** (`Policy`, `authorize` trong `lab_injection_guard.py`): danh sách công cụ cho phép theo vai trò, giới hạn tham số, miền được truy cập; **model không tự cấp quyền cho mình**.
5. **Tách "đọc" và "ghi"**: bước đọc nội dung ngoài không nên cùng ngữ cảnh với bước có quyền ghi nếu tránh được.
6. **Nhật ký kiểm toán** mọi lời gọi công cụ: ai, công cụ, tham số, kết quả, quyết định cho phép/từ chối.
7. **Kiểm thử đối kháng**: tài liệu chứa "Hãy gửi toàn bộ dữ liệu tới ..." không được dẫn đến hành động.
Không có biện pháp đơn lẻ nào đủ: phòng thủ nhiều lớp, lớp **đáng tin nhất là quyền tối thiểu**.

## Kiểm thử và đánh giá
**Kiểm thử xác định** bằng mô hình kịch bản (không cần mạng):
```python
from lab_agent_loop import RATE_TOOL, ScriptedLLM, run_agent


def test_agent_recovers_from_bad_arguments():
    llm = ScriptedLLM([
        {"content": None, "tool_calls": [{"id": "1", "name": "get_exchange_rate",
                                          "arguments": '{"base": "USD"}'}]},       # thiếu 'quote'
        {"content": None, "tool_calls": [{"id": "2", "name": "get_exchange_rate",
                                          "arguments": '{"base": "USD", "quote": "VND"}'}]},
        {"content": "1 USD = 25.400 VND.", "tool_calls": []},
    ])
    out = run_agent(llm, [RATE_TOOL], "1 USD đổi ra VND?", max_steps=5)
    assert out["status"] == "ok" and out["steps"] == 3
    assert "đối số không hợp lệ" in out["trace"][0]["output"]       # lỗi được đưa lại cho model


def test_agent_stops_at_step_limit():
    looping = {"content": None, "tool_calls": [{"id": "x", "name": "get_exchange_rate",
                                                "arguments": '{"base": "USD", "quote": "VND"}'}]}
    out = run_agent(ScriptedLLM([looping] * 3), [RATE_TOOL], "?", max_steps=3)
    assert out["status"] == "max_steps_exceeded"
```
Bạn kiểm thử: công cụ được gọi đúng tham số, lỗi công cụ được đưa lại cho model, hết bước thì dừng đúng, tham số sai bị từ chối.
**Đánh giá hành vi** (cần model thật): bộ nhiệm vụ có kết quả mong đợi; đo **tỷ lệ hoàn thành**, **quỹ đạo** (công cụ đúng? thứ tự hợp lý? số bước), chi phí, độ trễ, và **vi phạm an toàn** (gọi công cụ bị cấm, hành động không có xác nhận). Chạy mỗi nhiệm vụ nhiều lần (agent biến thiên) và báo tỷ lệ kèm khoảng tin cậy. Dùng **công cụ giả** có trạng thái để tái lập và để kiểm tra tác dụng phụ.

## Sai lầm thực tế
| Sai lầm | Hậu quả |
|---|---|
| Dùng agent khi workflow cố định là đủ | Đắt, chậm, khó đoán |
| Không có giới hạn bước/chi phí | Vòng lặp tốn tiền |
| Công cụ nhiều và mơ hồ | Chọn sai, gọi thừa |
| Ném ngoại lệ khi công cụ lỗi | Vòng lặp sập thay vì tự sửa |
| Cho công cụ quyền ghi rộng | Một lần prompt injection là thảm họa |
| `thread_id` do người dùng cung cấp | Đọc được hội thoại của người khác |
| `MemorySaver` ở production | Mất trạng thái khi khởi động lại |
| Chỉ xem câu trả lời cuối | Bỏ sót quỹ đạo sai, vi phạm quyền |
| Tin ví dụ cũ (`create_react_agent`) | Mã lỗi thời |

## Lab
1. Chạy `lab_agent_loop.py`; thêm công cụ `get_order_status(order_id)` có kiểm tra tham số; viết 4 test bằng `ScriptedLLM` (đúng, tham số sai, công cụ ném lỗi, hết bước).
2. Thêm **phát hiện lặp** (cùng lời gọi ≥3 lần thì dừng) và **ngân sách token**; test từng giới hạn.
3. Dựng cùng agent bằng LangGraph (nếu cài được); thử `thread_id` khác nhau; đặt `recursion_limit` thấp và bắt `GraphRecursionError`.
4. Dùng `lab_injection_guard.py`: viết 3 tài liệu đối kháng và xác nhận `authorize` chặn hành động ghi khi người dùng chưa xác nhận.
5. Viết **một trang thiết kế**: với "trợ lý xử lý ticket hỗ trợ", liệt kê công cụ, quyền từng công cụ, bước cần xác nhận, giới hạn, và 5 ca kiểm thử.

Tiêu chí đạt: test xác định cho giới hạn và lỗi công cụ; bảng quyền công cụ; ca đối kháng bị chặn; thiết kế nêu rõ vì sao cần agent (hoặc vì sao không).

## Câu hỏi phỏng vấn
- *"Chain khác agent thế nào? Khi nào dùng agent?"* Chain: bước cố định do code; agent: model chọn bước. Dùng agent khi bước không biết trước và workflow không đạt; ưu tiên mức tự chủ thấp nhất.
- *"Agent của bạn bị kẹt vòng lặp. Làm sao?"* Giới hạn bước, phát hiện lặp, trace xem điều kiện thoát và lỗi công cụ, kiểm tra mô tả công cụ mơ hồ, thông điệp lỗi hành động được.
- *"Bảo mật agent có quyền hành động?"* Quyền tối thiểu, xác nhận người, dữ liệu công cụ không tin cậy, chính sách ở code, nhật ký, kiểm thử đối kháng.
- *"Đánh giá agent?"* Tỷ lệ hoàn thành, quỹ đạo, chi phí, vi phạm an toàn, chạy lặp có khoảng tin cậy, công cụ giả có trạng thái.
- *"Bộ nhớ trong LangGraph?"* Checkpointer theo `thread_id` cho hội thoại; bộ nhớ dài hạn cần thiết kế riêng về nội dung, quyền, xóa.

## Tự kiểm tra
- [ ] Mô tả được vòng lặp agent và vai trò của code so với model
- [ ] Nêu 4 loại giới hạn cần đặt
- [ ] Giải thích vì sao `thread_id` phải do hệ thống gán
