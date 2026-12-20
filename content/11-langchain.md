---
title: LangChain - LCEL, Runnable, đầu ra có cấu trúc, khi nào dùng và không dùng
week: 4
session: Tự đề xuất
official: no
---
## Mục tiêu học tập
- Hiểu **Runnable** và biểu thức `|` (LCEL): mỗi mảnh có cùng giao diện `invoke/batch/stream`.
- Dựng chain: prompt → model → parser; chain tuần tự; few-shot; đầu ra có cấu trúc.
- Kiểm thử chain **không gọi mạng** bằng model giả.
- Quyết định **có nên dùng LangChain** hay gọi SDK trực tiếp, và quản lý rủi ro đổi phiên bản.

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **LangChain**: Thư viện Python nối model, prompt, công cụ thành một quy trình.
- **Chain**: Chuỗi các bước nối nhau.
- **Runnable**: Mỗi khối trong LangChain, ghép được bằng dấu |.
- **Parser**: Phần chuyển câu trả lời của model thành dữ liệu có cấu trúc.
- **SDK**: Bộ thư viện chính thức của nhà cung cấp để gọi dịch vụ của họ.

## Bối cảnh thực tế
LangChain là bộ khung ghép các thành phần LLM (prompt, model, retriever, tool, parser) và tích hợp nhiều nhà cung cấp. Nó **tăng tốc** khi bạn cần đổi nhà cung cấp, ghép retriever/tool, theo dõi bằng LangSmith. Nó **gây phiền** khi trừu tượng che mất điều đang xảy ra, và API thay đổi nhanh (đặc biệt giữa các bản lớn). Kỹ sư giỏi dùng nó có chủ đích, **cố định phiên bản (pin)**, và vẫn hiểu lời gọi API bên dưới.

## Mô hình tư duy
Mọi thành phần là một **Runnable**: nhận đầu vào, trả đầu ra, và có `invoke` (một lần), `batch` (nhiều), `stream` (từng phần), cùng biến thể bất đồng bộ (`ainvoke`...). Toán tử `a | b` tạo chuỗi: đầu ra của `a` thành đầu vào của `b`. Điều này cho bạn **tính ghép nối** và **cách kiểm thử từng mảnh**.
Luồng điển hình: `dict đầu vào → prompt (tạo messages) → model (AIMessage) → parser (str/obj)`.

## Kiến thức cốt lõi
```python
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, timeout=30, max_retries=2)   # tên model: lấy từ cấu hình
prompt = ChatPromptTemplate.from_messages([
    ("system", "Bạn là chuyên gia địa lý. Trả lời ngắn gọn bằng tiếng Việt."),
    ("human", "Thủ đô của {country} là gì?"),
])
chain = prompt | llm | StrOutputParser()
print(chain.invoke({"country": "Nhật Bản"}))
print(chain.batch([{"country": "Pháp"}, {"country": "Ý"}], config={"max_concurrency": 4}))
for piece in chain.stream({"country": "Đức"}):
    print(piece, end="", flush=True)
```
Điểm cần nhớ: biến trong `{...}` phải có trong dict đầu vào (thiếu là lỗi); `max_concurrency` giới hạn song song để không chạm giới hạn tốc độ; ký tự `{` `}` thật trong prompt phải viết `{{ }}`; đặt tên model/khóa qua cấu hình và biến môi trường, **không** cứng trong mã.

### Chain tuần tự và ghép nhiều đầu vào
```python
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough

plan = PromptTemplate.from_template("Lập lộ trình học {activity} trong 4 tuần.")
shorten = PromptTemplate.from_template("Rút gọn lộ trình sau còn 1 tuần:\n{plan}")
seq = {"plan": plan | llm | StrOutputParser()} | shorten | llm | StrOutputParser()

# Giữ cả đầu vào ban đầu lẫn kết quả trung gian:
chain2 = RunnablePassthrough.assign(plan=plan | llm | StrOutputParser())
```
`RunnablePassthrough` chuyển đầu vào đi tiếp; `.assign(...)` thêm khóa mới vào dict. Mỗi bước LLM thêm độ trễ và chi phí: **ghép chain không miễn phí**; cân nhắc gộp nếu một prompt tốt làm được.

### Few-shot
```python
from langchain_core.prompts import FewShotPromptTemplate

few = FewShotPromptTemplate(
    examples=[{"q": "2+2", "a": "4"}, {"q": "10/5", "a": "2"}],
    example_prompt=PromptTemplate.from_template("Q: {q}\nA: {a}"),
    suffix="Q: {input}\nA:",
    input_variables=["input"],                 # đúng là input_variables
)
print(few.format(input="3*3"))
```
Few-shot tốt khi: định dạng khó mô tả bằng lời, hoặc phân loại biên mơ hồ. Chọn ví dụ **đại diện, đa dạng, bao gồm ca khó và ca ngoài phạm vi**; đo trước-sau (bài Prompt). `FewShotChatMessagePromptTemplate` dành cho dạng tin nhắn.

### Đầu ra có cấu trúc
```python
from pydantic import BaseModel, Field


class Ticket(BaseModel):
    category: str = Field(description="billing | technical | account | other")
    urgent: bool


structured = llm.with_structured_output(Ticket)
result = structured.invoke("Tôi bị trừ tiền hai lần và cần xử lý ngay hôm nay!")
print(result)      # Ticket(category='billing', urgent=True)
```
`with_structured_output` dùng cơ chế gốc của nhà cung cấp (tool calling/JSON schema) khi có. Nhưng nguyên tắc cũ không đổi: **vẫn kiểm tra nghiệp vụ**, xử lý lỗi phân tích, và đo độ chính xác (bài API). Với nhãn cố định, ràng buộc bằng `Literal[...]`.

## Kiểm thử không cần mạng
```python
from langchain_core.language_models.fake_chat_models import FakeListChatModel


def test_chain_formats_and_parses():
    fake = FakeListChatModel(responses=["Hà Nội"])
    chain = prompt | fake | StrOutputParser()
    assert chain.invoke({"country": "Việt Nam"}) == "Hà Nội"
```
Mô hình giả cho phép test **prompt, parser, nối chain** nhanh và miễn phí. Phần chất lượng của model cần **bộ đánh giá riêng** (không thể test đơn vị).

## Dùng LangChain khi nào, và khi nào gọi SDK trực tiếp
| Tình huống | Gợi ý |
|---|---|
| Một lời gọi đơn giản, một nhà cung cấp | **SDK trực tiếp**: ít phụ thuộc, dễ gỡ lỗi |
| Cần đổi/so sánh nhiều nhà cung cấp, ghép retriever/tool/parser | LangChain có lợi |
| Cần theo dõi chi tiết từng bước (LangSmith) | LangChain/LangGraph có lợi |
| Luồng điều khiển phức tạp, vòng lặp, trạng thái | LangGraph (bài Agent) |
| Đội chưa quen, tài liệu cũ lệch phiên bản | Cẩn trọng: ví dụ trên mạng thường cho bản cũ |

## Phiên bản và vận hành
- **Cố định phiên bản (pin)** trong `requirements.txt` (`langchain-core`, `langchain-openai`, `langgraph`, ...) và có test chạy trong CI để bắt thay đổi phá vỡ.
- Gói được tách (`langchain-core`, `langchain-community`, `langchain-openai`, `langchain-text-splitters`, ...); import cũ từ `langchain.*` có thể đã bị chuyển/bỏ. Khi gặp `ImportError`/cảnh báo deprecation, **đọc ghi chú phát hành**, đừng đoán.
- Đặt `timeout`, `max_retries`, giới hạn `max_tokens`; ghi nhật ký số token.
- Bí mật: khóa lấy từ biến môi trường; bật/tắt theo dõi (tracing) có chủ đích vì nó gửi nội dung lời gọi tới dịch vụ ngoài: **kiểm tra dữ liệu nhạy cảm** trước khi bật.

## Sai lầm thực tế
| Sai lầm | Hậu quả |
|---|---|
| Sao chép ví dụ cũ (API đã đổi) | Lỗi import/hành vi khác |
| Không cố định phiên bản (pin) | CI hỏng sau một lần cập nhật |
| Chain nhiều bước không cần thiết | Chậm, đắt, khó gỡ lỗi |
| Quên `{{ }}` với JSON trong prompt | Lỗi thiếu biến |
| Tin `with_structured_output` hơn mức cần | Vẫn có giá trị sai nghĩa; thiếu kiểm tra nghiệp vụ |
| Bật tracing với dữ liệu nhạy cảm | Rò rỉ dữ liệu |
| Không có timeout/retry | Treo hoặc thất bại mong manh |

## Lab
1. Dựng chain phân loại ticket (prompt → model → `with_structured_output(Ticket)` với `Literal`). Viết 3 test với `FakeListChatModel` hoặc mô hình giả tự viết.
2. Thêm few-shot: so độ chính xác trước-sau trên 13 ticket của `lab_prompt_eval.py` (dùng khóa thật hoặc giả lập).
3. Viết cùng chức năng bằng SDK `openai` trực tiếp; so sánh số dòng, độ dễ gỡ lỗi, độ trễ; viết 5 dòng kết luận khi nào bạn chọn cách nào.
4. Chạy `pip list | grep -i lang`, cố định phiên bản (pin) vào `requirements.txt`, thêm bước kiểm tra import trong CI.

Tiêu chí đạt: có test không cần mạng; số liệu trước-sau; kết luận rõ ràng; phiên bản được ghim.

## Câu hỏi phỏng vấn
- *"LCEL là gì? Lợi ích?"* Cách ghép Runnable bằng `|`; đồng nhất `invoke/batch/stream/async`; dễ ghép và theo dõi; nhược: trừu tượng có thể che lỗi.
- *"Bạn kiểm thử chain thế nào?"* Mô hình giả cho định dạng/parser/nối; bộ đánh giá riêng cho chất lượng; test trong CI với phiên bản ghim.
- *"Khi nào không dùng LangChain?"* Trường hợp đơn giản, một nhà cung cấp, cần kiểm soát chặt và ít phụ thuộc.

## Tự kiểm tra
- [ ] Giải thích được Runnable và `|`
- [ ] Viết được test chain không cần mạng
- [ ] Nêu được 3 lý do cố định phiên bản (pin)
