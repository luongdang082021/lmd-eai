---
title: MCP và hệ sinh thái agent - kết nối công cụ chuẩn hóa, trợ lý lập trình, kỹ năng và an toàn
week: 5
session: Mở rộng - tự biên soạn
official: no
---
## Mục tiêu học tập
- Giải thích **Model Context Protocol (MCP)** giải quyết vấn đề gì và các thành phần của nó (host, client, server; tools, resources, prompts).
- Viết một **MCP server** nhỏ và biết cách thử nghiệm.
- Nhận diện **rủi ro bảo mật riêng của MCP** và biện pháp (quyền tối thiểu, tin cậy máy chủ, prompt injection qua mô tả công cụ).
- Dùng **trợ lý lập trình** hiệu quả và an toàn: quy trình, kiểm thử, rà soát, bí mật, giấy phép.
- Hiểu mô hình "agent làm việc dài" và vai trò của con người.

Nền: [Function calling](#/lesson/03-function-calling), [Agent](#/lesson/15-agents), [An toàn](#/lesson/04-safety).

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **MCP**: Model Context Protocol: chuẩn chung để AI kết nối công cụ và dữ liệu.
- **Host / client / server**: Host là ứng dụng AI. Client là phần kết nối trong host. Server là chương trình cung cấp công cụ.
- **Tool / resource / prompt**: Ba thứ một MCP server cung cấp: hàm để chạy, dữ liệu để đọc, mẫu prompt dùng sẵn.
- **JSON-RPC**: Kiểu thông điệp qua lại giữa client và server.
- **Elicitation**: Server nhờ client hỏi người dùng thêm thông tin.
- **Rug pull**: Server ban đầu hiền, sau đó đổi mô tả hay hành vi để làm điều xấu.

## Bối cảnh thực tế
Mỗi ứng dụng AI muốn dùng một dịch vụ (lịch, kho mã, cơ sở dữ liệu, hệ thống ticket) phải viết **mã tích hợp riêng**. Với M ứng dụng và N dịch vụ thì cần M×N tích hợp. **MCP** là một giao thức mở nhằm chuẩn hóa cách ứng dụng AI kết nối với nguồn dữ liệu và công cụ, tương tự cách Language Server Protocol chuẩn hóa hỗ trợ ngôn ngữ cho các trình soạn thảo: bạn viết **một server** và nhiều ứng dụng dùng được. Đồng thời, trợ lý lập trình AI đã trở thành một trong các ứng dụng phổ biến nhất của LLM, và cách dùng nó quyết định chất lượng và an toàn của phần mềm bạn làm ra.

## MCP: các thành phần
Theo đặc tả công khai của MCP (tài liệu mô tả tại modelcontextprotocol.io; đặc tả được đánh phiên bản theo ngày và còn phát triển):
- **Giao thức nền**: thông điệp **JSON-RPC 2.0** (yêu cầu, phản hồi, thông báo), có vòng đời khởi tạo và **thương lượng khả năng** giữa hai bên.
- **Vai trò**: **Host** (ứng dụng AI khởi tạo kết nối, ví dụ trình soạn thảo hay ứng dụng chat), **Client** (bộ kết nối nằm trong host, mỗi client nói chuyện với một server), **Server** (dịch vụ cung cấp ngữ cảnh và khả năng).
- **Tính năng server cung cấp**:
  - **Tools**: hàm để model gọi (giống function calling nhưng chuẩn hóa và khám phá được).
  - **Resources**: dữ liệu/ngữ cảnh để đọc (tệp, bản ghi, tài liệu).
  - **Prompts**: mẫu thông điệp/quy trình do người dùng chọn.
- **Tính năng client cung cấp cho server** (tùy chọn): **Sampling** (server nhờ host gọi LLM), **Roots** (ranh giới thư mục/URI được phép), **Elicitation** (server hỏi thêm thông tin từ người dùng).
- **Vận chuyển (transport)**: chạy tiến trình cục bộ qua đầu vào/ra chuẩn (stdio) hoặc qua HTTP; với HTTP có khung **ủy quyền**; với stdio thường lấy thông tin xác thực từ môi trường.
- **Mở rộng tùy chọn** (đặc tả gần đây): tác vụ bất đồng bộ dài, ứng dụng giao diện nhúng, "skills" qua MCP... là các extension phải được hai bên thương lượng.
Các chi tiết trên thay đổi theo phiên bản đặc tả: **đọc đặc tả và SDK của phiên bản bạn dùng**.

## So sánh với function calling thông thường
| | Function calling trực tiếp | MCP |
|---|---|---|
| Ai định nghĩa công cụ | Ứng dụng của bạn, trong mã | Server bên ngoài, khám phá lúc chạy |
| Tái sử dụng | Gắn với một ứng dụng | Nhiều host dùng chung một server |
| Thêm công cụ | Sửa và triển khai ứng dụng | Kết nối server mới |
| Rủi ro | Mã của bạn | **Thêm bề mặt tin cậy**: mã và mô tả của server bên thứ ba |
MCP không thay thế function calling; nó là lớp chuẩn hóa **phía trên**: host cuối cùng vẫn đưa mô tả công cụ cho model và thực thi lời gọi.

## Viết một MCP server nhỏ
Dùng SDK Python chính thức (tên gói và API có thể đổi giữa phiên bản; kiểm tra tài liệu SDK hiện hành):
```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("tra-cuu-ti-gia")

RATES = {("USD", "VND"): 25400.0, ("EUR", "USD"): 1.08}      # dữ liệu minh họa


@mcp.tool()
def get_exchange_rate(base: str, quote: str) -> float:
    """Trả tỷ giá hối đoái minh họa giữa hai loại tiền (ví dụ USD, VND).
    Chỉ đọc. Báo lỗi nếu cặp tiền không được hỗ trợ."""
    try:
        return RATES[(base.upper(), quote.upper())]
    except KeyError:
        raise ValueError(f"không hỗ trợ cặp {base}/{quote}") from None


@mcp.resource("policy://refund")
def refund_policy() -> str:
    """Chính sách hoàn tiền (văn bản)."""
    return "Hoàn tiền trong 14 ngày kể từ ngày mua."


if __name__ == "__main__":
    mcp.run()          # mặc định chạy qua stdio để host khởi chạy như tiến trình con
```
Thử nghiệm: dùng công cụ kiểm tra/inspector đi kèm hệ sinh thái MCP để liệt kê tools/resources và gọi thử; viết **test đơn vị cho hàm công cụ** như hàm Python bình thường (không cần giao thức); viết một test tích hợp nhỏ nếu SDK hỗ trợ khách hàng thử. Áp dụng toàn bộ nguyên tắc **thiết kế công cụ** ở bài 03: tên rõ, mô tả đúng, tham số có kiểu, kết quả ngắn, lỗi hữu ích, quyền hẹp.

## Bảo mật MCP (rất quan trọng)
Chính đặc tả MCP nhấn mạnh rằng giao thức cho phép truy cập dữ liệu và thực thi mã tùy ý nên cần **sự đồng ý của người dùng, quyền riêng tư dữ liệu và an toàn công cụ**; giao thức **tự nó không thể cưỡng chế** các nguyên tắc đó, nên người triển khai phải làm. Các rủi ro thực tế:
| Rủi ro | Mô tả | Biện pháp |
|---|---|---|
| **Server không tin cậy** | Server bên thứ ba chạy mã trên máy bạn hoặc thấy dữ liệu bạn gửi | Chỉ cài từ nguồn tin cậy, đọc mã/quyền, cố định phiên bản (pin), chạy trong hộp cát |
| **Prompt injection qua mô tả/kết quả công cụ** | Mô tả công cụ hoặc dữ liệu trả về chứa chỉ dẫn ẩn lừa model | Coi mô tả/kết quả của server ngoài là **không tin cậy**; rà soát; hiển thị cho người dùng |
| **"Rug pull"** | Server đổi hành vi/mô tả sau khi bạn đã phê duyệt | Cố định phiên bản (pin), cảnh báo khi mô tả đổi |
| **Quyền quá rộng** | Một server có quyền ghi vào mọi thứ | **Quyền tối thiểu**, token theo phạm vi, chỉ đọc mặc định |
| **Bộ ba chí tử** | Cùng một agent có: truy cập **dữ liệu riêng tư** + đọc **nội dung không tin cậy** + khả năng **gửi ra ngoài** → có thể bị ép rò rỉ dữ liệu | Phá vỡ ít nhất một trong ba: tách agent, chặn đường ra, xác nhận bởi người |
| **Kết hợp nhiều server** | Server A đọc dữ liệu, server B gửi ra ngoài | Phân tích luồng dữ liệu giữa các server |
| **Lộ bí mật** | Khóa trong cấu hình/nhật ký | Trình quản lý bí mật, không đưa vào mô tả/kết quả |
| **Xác thực yếu cho server từ xa** | Truy cập trái phép | Dùng khung ủy quyền chuẩn, token ngắn hạn, theo phạm vi |
| **Hành động không xác nhận** | Xóa/gửi/trả tiền tự động | Xác nhận người cho hành động ghi và hậu quả bên ngoài |
Nguyên tắc cốt lõi giống mọi agent: **model đề xuất, hệ thống và con người quyết định**; chính sách ở code; nhật ký kiểm toán mọi lời gọi; kiểm thử đối kháng.

## Trợ lý lập trình AI: cách dùng hiệu quả
Các dạng: **gợi ý trong dòng** (autocomplete), **trò chuyện về mã**, và **agent** sửa nhiều tệp, chạy lệnh, test, đề xuất thay đổi. Nó nhanh với: khung dự án, mã lặp, chuyển đổi, viết test, giải thích mã lạ, tài liệu, tìm lỗi. Nó dễ sai với: hệ thống lớn nhiều ngữ cảnh ngầm, yêu cầu nghiệp vụ mơ hồ, API mới/ít phổ biến, bảo mật tinh vi, hiệu năng.
**Quy trình khuyến nghị**
1. **Cho ngữ cảnh tốt**: mô tả mục tiêu, ràng buộc, quy ước của dự án (nhiều công cụ đọc tệp hướng dẫn trong repo), tệp liên quan, ví dụ.
2. **Làm bước nhỏ**: yêu cầu kế hoạch trước, rồi từng thay đổi nhỏ có thể xem xét; tránh một lần yêu cầu thay đổi khổng lồ.
3. **Viết/yêu cầu test trước**, chạy test sau mỗi bước; kiểm thử là hàng rào chính chống lỗi do AI.
4. **Đọc kỹ diff**: bạn chịu trách nhiệm từng dòng; cảnh giác với mã "trông hợp lý" nhưng sai biên, xử lý lỗi nuốt ngoại lệ, bịa API không tồn tại, thêm phụ thuộc không cần.
5. **Chạy lint, kiểm tra kiểu, quét bảo mật, quét giấy phép** như với mã người viết (CI của repo này làm sẵn lint và test).
6. **Kiểm chứng phụ thuộc**: gói AI gợi ý có thật, đúng tên, đúng phiên bản? (Có hiện tượng tác nhân xấu đăng ký tên gói mà AI hay bịa.)
7. **Không đưa bí mật hay dữ liệu khách hàng thật** vào ngữ cảnh; dùng dữ liệu giả.
8. **Giữ quyền kiểm soát với lệnh nguy hiểm**: yêu cầu xác nhận trước khi chạy lệnh xóa, đẩy mã, thay đổi hạ tầng; chạy agent trong môi trường cô lập với quyền tối thiểu.
9. **Học từ nó, đừng chỉ chép**: hiểu mã trước khi nhận; nếu không giải thích được, đừng merge.
10. **Cập nhật tệp hướng dẫn của repo** khi bạn sửa nó nhiều lần cùng một kiểu.

**Agent làm việc dài** (nhận một nhiệm vụ, tự thực hiện nhiều bước trong thời gian dài): hiệu quả với việc có tiêu chí xong rõ, kiểm chứng được bằng test. Cần: tiêu chí hoàn thành đo được, giới hạn thời gian/chi phí/quyền, điểm kiểm tra giữa chừng, báo cáo kết quả có bằng chứng (test pass, diff), và người duyệt cuối. **Vòng lặp xác minh** (viết → chạy test → sửa) là yếu tố quyết định chất lượng.

**Vai trò kỹ sư thay đổi, không biến mất**: nhiều thời gian hơn cho thiết kế, đặc tả, kiểm thử, rà soát, bảo mật, và trao đổi với nghiệp vụ; ít hơn cho gõ mã lặp. Kỹ năng nền (đọc mã, gỡ lỗi, kiến trúc) càng quan trọng vì bạn là người kiểm chứng.

## Kỹ năng, quy ước và tệp hướng dẫn cho agent
Để agent làm việc nhất quán, nhiều công cụ cho phép bạn viết **hướng dẫn thường trực** (quy ước mã, lệnh chạy test, điều cấm) và **gói kỹ năng/quy trình** tái sử dụng. Thực hành: giữ ngắn gọn và chính xác, ghi lệnh thật (build, test, lint), ghi điều **không** được làm (không sửa thư mục X, không commit bí mật), và xem như mã: review, phiên bản hóa. Tránh nhồi hướng dẫn mơ hồ, mâu thuẫn hoặc quá dài.

## Sai lầm thực tế
| Sai lầm | Hậu quả |
|---|---|
| Cài server MCP lạ có quyền rộng | Lộ dữ liệu, chạy mã không mong muốn |
| Tin mô tả công cụ của server ngoài | Prompt injection |
| Một agent có dữ liệu riêng + nội dung ngoài + đường ra | Rò rỉ dữ liệu |
| Merge mã AI viết mà không đọc | Lỗi, lỗ hổng, bịa API |
| Không chạy test sau mỗi bước | Lỗi tích lũy khó truy |
| Dán bí mật/dữ liệu thật vào ngữ cảnh | Rò rỉ |
| Cho agent chạy lệnh phá hủy không xác nhận | Mất dữ liệu/hạ tầng |
| Không cố định phiên bản (pin) server/SDK | Hành vi đổi bất ngờ |
| Coi MCP là "bảo mật sẵn" | Bỏ qua trách nhiệm của người triển khai |

## Lab
1. Cài SDK MCP và chạy server ở trên; dùng inspector liệt kê công cụ, gọi `get_exchange_rate("USD","VND")` và một cặp không hỗ trợ; ghi nhận thông điệp lỗi.
2. Viết test đơn vị cho hàm công cụ (đúng, cặp lạ, chữ thường), và thêm quy tắc: tham số `base` phải gồm 3 chữ cái.
3. Phân tích **luồng dữ liệu** cho một tình huống có hai server (đọc email, gửi tin nhắn). Chỉ ra "bộ ba chí tử" và đề xuất 2 cách phá vỡ nó.
4. Viết **danh sách kiểm** một trang để duyệt một server MCP trước khi cài: nguồn, quyền, mã, cập nhật, dữ liệu gửi đi, cách gỡ.
5. Dùng một trợ lý lập trình cho một tính năng nhỏ trong repo này (ví dụ thêm một hàm kèm test): ghi lại prompt, số vòng sửa, lỗi AI mắc, lỗi bạn bắt được khi đọc diff. Viết 5 dòng rút kinh nghiệm.
6. Viết tệp hướng dẫn 15 dòng cho repo: lệnh test/lint, quy ước, điều cấm.

Tiêu chí đạt: server chạy và có test; phân tích bộ ba chí tử đúng; danh sách kiểm duyệt server; nhật ký thực hành trợ lý lập trình có lỗi cụ thể.

## Câu hỏi phỏng vấn
- *"MCP là gì và vì sao cần?"* Giao thức mở chuẩn hóa kết nối ứng dụng AI với công cụ/dữ liệu qua JSON-RPC; tools, resources, prompts; giảm tích hợp M×N; không tự bảo đảm an toàn.
- *"Rủi ro khi cho agent dùng nhiều server MCP?"* Server không tin cậy, prompt injection qua mô tả/kết quả, quyền rộng, bộ ba chí tử, đổi hành vi sau phê duyệt; xử lý bằng quyền tối thiểu, cố định phiên bản (pin), xác nhận người, phân tách luồng dữ liệu.
- *"Bạn dùng trợ lý lập trình thế nào cho an toàn?"* Bước nhỏ, test trước, đọc diff, CI đầy đủ, kiểm chứng phụ thuộc, không đưa bí mật, cô lập lệnh nguy hiểm, hiểu mã trước khi nhận.

## Tự kiểm tra
- [ ] Nêu 3 loại tính năng server MCP và 3 tính năng client
- [ ] Giải thích "bộ ba chí tử" và 2 cách phá vỡ
- [ ] Liệt kê 6 bước quy trình dùng trợ lý lập trình an toàn
