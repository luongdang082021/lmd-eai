---
title: Bản đồ công cụ AI và cách chọn - chatbot, tìm kiếm, trợ lý code, tự động hóa, API
week: 0
session: Nền tảng - tự biên soạn
official: no
---
## Mục tiêu học tập
- Nắm **các loại công cụ AI** hiện có và mỗi loại dùng cho việc gì.
- Có **bộ tiêu chí chọn** công cụ/nhà cung cấp thay vì chọn theo quảng cáo.
- Biết các khái niệm bạn sẽ gặp: model, ứng dụng, API, agent, plugin/kết nối, bộ nhớ, tìm kiếm web.
- Hiểu vì sao tên và tính năng thay đổi liên tục, và cách **giữ kiến thức bền** khi công cụ đổi.

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **Chatbot đa năng**: Ứng dụng chat dùng được cho nhiều việc (như ChatGPT, Claude, Gemini).
- **Agent**: AI tự chọn và dùng công cụ để làm nhiều bước, không chỉ trả lời một câu.
- **Connector / MCP**: Cách nối AI với ứng dụng của bạn (email, lịch, tài liệu). MCP là một chuẩn chung cho việc này.
- **Low-code / no-code**: Công cụ kéo thả để tự động hóa mà ít hoặc không cần viết code.
- **Model cục bộ**: Model chạy ngay trên máy bạn, dữ liệu không rời khỏi máy.

## Bối cảnh thực tế
Danh sách sản phẩm AI thay đổi theo tháng. Nếu bạn học thuộc "công cụ X làm Y", kiến thức hết hạn rất nhanh. Cách bền vững là học **các loại và các tiêu chí** rồi tự kiểm tra tính năng hiện hành trên trang chính thức. Bài này không liệt kê giá hay phiên bản vì chúng sẽ lỗi thời; nó cho bạn khung phân loại.

## Phân biệt bốn lớp
| Lớp | Là gì | Ví dụ khái niệm |
|---|---|---|
| **Model** | "Bộ não" đã huấn luyện (GPT, Claude, Gemini, Llama...) | Quyết định khả năng cơ bản |
| **Ứng dụng** | Giao diện dùng model: chatbot, trợ lý trong phần mềm văn phòng, ứng dụng di động | Quyết định trải nghiệm và tính năng đi kèm (tìm web, tệp, bộ nhớ) |
| **API** | Cổng để lập trình viên đưa model vào sản phẩm của mình | Bạn tự xây ứng dụng |
| **Hệ thống tích hợp** | Nối model với dữ liệu và hành động: RAG, tool, agent, MCP | Làm việc với dữ liệu riêng của bạn |
Cùng một model có thể xuất hiện trong nhiều ứng dụng với khả năng khác nhau (có/không tìm web, đọc tệp, chạy code). Khi so sánh, hãy so sánh **cả bộ ứng dụng + model + cài đặt**, không chỉ tên model.

## Các loại công cụ và việc phù hợp
| Loại | Dùng cho | Điểm cần lưu ý |
|---|---|---|
| **Chatbot đa năng** | Soạn thảo, tóm tắt, giải thích, phân tích, học | Kiểm chứng sự kiện; xem cài đặt riêng tư |
| **Tìm kiếm có AI** | Tra cứu có nguồn, tổng hợp nhiều trang | Mở nguồn kiểm tra; nguồn kém chất lượng vẫn xuất hiện |
| **Trợ lý trong ứng dụng văn phòng** | Soạn mail, tóm tắt họp, tạo slide/bảng | Phụ thuộc quyền truy cập dữ liệu công ty; xem chính sách |
| **Trợ lý lập trình** | Gợi ý code, giải thích, viết test, refactor, agent sửa nhiều tệp | Xem lại mọi thay đổi; chạy test; không để lộ bí mật; xem bài [MCP và trợ lý lập trình](#/lesson/15b-mcp-tro-ly-code) |
| **Công cụ tạo ảnh/âm thanh/video** | Hình minh họa, lồng tiếng, chỉnh sửa | Bản quyền, nội dung giả mạo; xem bài [Đa phương thức](#/lesson/08b-da-phuong-thuc) |
| **Nền tảng tự động hóa (low-code/no-code)** | Nối ứng dụng, quy trình lặp lại | Quyền truy cập, kiểm soát lỗi, người duyệt |
| **Nền tảng xây ứng dụng/agent** | Đội kỹ thuật dựng sản phẩm | Chi phí, giám sát, đánh giá (các bài Tuần 1-5) |
| **Model chạy cục bộ** | Dữ liệu không được rời máy, ngoại tuyến | Chất lượng thấp hơn, tự vận hành (bài [Llama 3](#/lesson/06-llama3)) |

## Tiêu chí chọn
1. **Nhiệm vụ và chất lượng**: thử trên **việc thật của bạn** (5-10 ví dụ), không chỉ demo.
2. **Dữ liệu và quyền riêng tư**: dữ liệu có bị dùng để huấn luyện không? lưu bao lâu? ở đâu? có thỏa thuận xử lý dữ liệu và kiểm soát của quản trị viên không?
3. **Bảo mật và tuân thủ**: đăng nhập tập trung, nhật ký, phân quyền, chứng nhận phù hợp ngành.
4. **Tích hợp**: có nối được với tài liệu, lịch, email, hệ thống nội bộ không (và quyền thế nào)?
5. **Chi phí**: theo người dùng (gói thuê bao) hay theo mức dùng (token); dự phòng khi dùng nhiều; ước lượng bằng số thật (xem [ước lượng chi phí](#/lesson/05-production)).
6. **Độ tin cậy và hỗ trợ**: tính khả dụng, giới hạn tốc độ, hỗ trợ, lộ trình sản phẩm.
7. **Rủi ro phụ thuộc**: nếu nhà cung cấp đổi giá/ngừng model thì sao? Có dễ chuyển không? (Gom lời gọi vào một lớp để đổi nhà cung cấp.)
8. **Ngôn ngữ**: chất lượng tiếng Việt và ngôn ngữ khác bạn dùng; thử bằng văn bản thật.
Quy trình đề xuất khi chọn: **liệt kê 2-3 ứng viên → chuẩn bị 10 nhiệm vụ thật → chấm theo rubric → ghi chi phí và rủi ro → thử nghiệm nhỏ 2-4 tuần → quyết định**. Đây là mini-bản của quy trình đánh giá ở bài [Đánh giá](#/lesson/14-eval-observability).

## Những khái niệm tính năng bạn sẽ gặp
- **Tìm kiếm web**: cho model tra cứu thông tin hiện tại và trích nguồn. Bật khi cần dữ kiện mới; vẫn kiểm chứng.
- **Tải tệp/tài liệu**: model đọc tệp bạn đưa; giới hạn dung lượng và độ dài; có thể lẫn ở tệp rất dài.
- **Chạy code/phân tích dữ liệu**: model viết và chạy code để tính toán, chính xác hơn tự "nhẩm"; xem phép tính nó dùng.
- **Bộ nhớ**: ứng dụng lưu thông tin về bạn qua nhiều cuộc trò chuyện. Tiện, nhưng là dữ liệu cá nhân: biết nó lưu gì, xem và xóa được ở đâu.
- **Kết nối (connector/plugin/MCP)**: cho phép trợ lý đọc hoặc thao tác trong ứng dụng khác (email, tài liệu, lịch). Quyền truy cập rộng nghĩa là rủi ro cao hơn: cấp quyền tối thiểu.
- **Agent/chế độ agent**: trợ lý tự thực hiện nhiều bước. Đặt giới hạn và yêu cầu xác nhận trước hành động quan trọng.
- **Suy luận (reasoning) sâu**: một số model "nghĩ lâu hơn" cho bài khó, chậm và đắt hơn; dùng khi cần (xem bài [Huấn luyện và suy luận](#/lesson/02d-huan-luyen-can-chinh)).
- **Đa phương thức**: đọc ảnh, nghe/nói, tạo ảnh.

## Giữ kiến thức bền khi công cụ đổi
- Học **khái niệm** (token, ngữ cảnh, RAG, agent, đánh giá) thay vì giao diện.
- Luôn **kiểm tra trang tài liệu và trang giá chính thức** trước khi quyết định.
- Giữ một **bộ nhiệm vụ thử** của riêng bạn (10 việc thật) và chạy lại khi có công cụ/phiên bản mới: bạn tự đo thay vì tin đánh giá.
- Theo dõi thay đổi qua 2-3 nguồn chính thức; bỏ qua tin giật gân.
- Đặt lịch rà soát quy định dùng AI trong tổ chức mỗi quý.

## Sai lầm thực tế
| Sai lầm | Hậu quả |
|---|---|
| Chọn theo bảng xếp hạng chung | Không hợp việc và ngôn ngữ của bạn |
| Mỗi người dùng một công cụ cá nhân với dữ liệu công ty | Rò rỉ, không kiểm soát |
| Cấp quyền kết nối rộng cho tiện | Một lỗi hoặc prompt injection là lộ dữ liệu |
| Không ước lượng chi phí khi chuyển từ thử nghiệm sang dùng thật | Hóa đơn bất ngờ |
| Bị khóa chặt vào một nhà cung cấp | Khó chuyển khi giá/chính sách đổi |
| Nhầm "demo đẹp" với "chạy ổn định trên việc thật" | Dự án thất bại |

## Lab
1. Viết 10 nhiệm vụ thật trong công việc của bạn (đa dạng độ khó). Đây là **bộ nhiệm vụ thử** để so sánh công cụ.
2. Chọn 2 công cụ khác loại hoặc khác nhà cung cấp; chạy cùng 10 nhiệm vụ; chấm 0-2 điểm theo: đúng, hữu ích, đúng giọng; ghi thời gian và chi phí.
3. Điền bảng tiêu chí chọn (8 mục) cho công cụ bạn định dùng ở công việc, ghi chỗ chưa biết và cách tìm câu trả lời (hỏi IT, đọc điều khoản).
4. Viết đoạn "kế hoạch thoát" một đoạn: nếu công cụ này ngừng, bạn chuyển sang đâu và mất gì?

Tiêu chí đạt: có bộ nhiệm vụ thử, bảng so sánh có số liệu, và bảng tiêu chí đã điền phần dữ liệu/quyền riêng tư.

## Tự kiểm tra
- [ ] Phân biệt được model, ứng dụng, API, hệ thống tích hợp
- [ ] Nêu được 5 trong 8 tiêu chí chọn công cụ
- [ ] Biết vì sao cấp quyền kết nối rộng là rủi ro
