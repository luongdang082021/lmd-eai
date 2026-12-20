---
title: AI có trách nhiệm - thiên lệch, riêng tư, bản quyền, minh bạch và khung pháp lý (Việt Nam, EU)
week: 5
session: Mở rộng - tự biên soạn
official: no
---
## Mục tiêu học tập
- Nhận ra và **đo được** thiên lệch (bias, hệ thống đối xử bất công với một nhóm người) của AI, thay vì chỉ nói chung chung "cần công bằng".
- Áp dụng nguyên tắc **bảo vệ dữ liệu cá nhân** khi thiết kế và dùng AI: chỉ thu thập phần cần thiết, che thông tin nhận dạng, tôn trọng quyền của người có dữ liệu.
- Hiểu các vấn đề về **bản quyền, minh bạch** (cho người dùng biết đang dùng AI), **giải thích** (nói được vì sao AI ra quyết định đó) và **trách nhiệm** (ai chịu khi AI sai).
- Nắm bức tranh pháp luật ở Việt Nam và EU, và biết nên hỏi bộ phận pháp chế những câu gì.
- Có một quy trình rà soát rủi ro cho dự án AI trước khi đưa vào dùng thật.

> Lưu ý: bài này cung cấp kiến thức tổng quan để bạn đặt đúng câu hỏi; **không phải tư vấn pháp lý**. Luật và văn bản hướng dẫn đang thay đổi nhanh; thông tin dưới đây tổng hợp từ các nguồn công khai đến tháng 12/2026. Luôn kiểm tra văn bản hiện hành và hỏi chuyên gia pháp lý cho quyết định có hậu quả.

Mã: [lab_fairness.py](examples/lab_fairness.py), [lab_injection_guard.py](examples/lab_injection_guard.py).

## Bối cảnh thực tế
Phần lớn sự cố AI không phải do "AI nổi loạn", mà do những lỗi quen thuộc của con người: dữ liệu thiên lệch nên kết quả bất công; nhân viên dán dữ liệu khách hàng vào một công cụ chưa được duyệt; nội dung AI tạo ra gây hiểu lầm hoặc vi phạm bản quyền; hệ thống tự động quyết định chuyện ảnh hưởng đến con người (tuyển dụng, cho vay) mà không ai giải thích hay xem lại được. Làm AI có trách nhiệm là một phần của chất lượng kỹ thuật, và ngày càng trở thành **nghĩa vụ theo luật**.

## Năm trụ cột
| Trụ cột | Câu hỏi chính |
|---|---|
| Công bằng | Hệ thống có đối xử khác nhau giữa các nhóm người không? |
| Riêng tư và an toàn dữ liệu | Dữ liệu cá nhân được thu thập, sử dụng, lưu trữ, chia sẻ ra sao? Có căn cứ hợp pháp không? |
| Minh bạch và giải thích | Người dùng biết họ đang tương tác với AI không? Có giải thích được quyết định không? |
| An toàn và độ tin cậy | Nếu hệ thống sai thì có gây hại không? Có người giám sát và can thiệp được không? |
| Trách nhiệm | Ai chịu trách nhiệm? Có ghi nhật ký (log) không? Người bị ảnh hưởng có cách khiếu nại và được sửa không? |

## Thiên lệch và công bằng
**Nguồn thiên lệch**
- **Dữ liệu** không đại diện hoặc phản ánh định kiến lịch sử (ví dụ dữ liệu tuyển dụng quá khứ thiên về một nhóm).
- **Nhãn** do người gắn mang định kiến.
- **Biến thay thế (proxy)**: dù đã bỏ cột "giới tính", nếu còn các cột liên quan chặt chẽ đến giới tính (khu vực sống, trường đã học), hệ thống vẫn phân biệt đối xử gián tiếp.
- **Mô hình ngôn ngữ** học khuôn mẫu từ văn bản; chất lượng kém hơn với phương ngữ/ngôn ngữ ít tài nguyên.
- **Vòng lặp tự củng cố** (feedback loop): kết quả của hệ thống trở thành dữ liệu cho lần học sau, nên thiên lệch cứ lặp lại và nặng dần.
**Cách đo**: tính các chỉ số **riêng cho từng nhóm**: tỷ lệ được chọn, recall (trong số người đáng được chọn, hệ thống chọn được bao nhiêu phần trăm), tỷ lệ báo nhầm; rồi so sánh các nhóm với nhau. `lab_fairness.py` mô phỏng hai nhóm có năng lực thật như nhau nhưng điểm của nhóm B bị lệch nhẹ: tỷ lệ chọn của B bằng khoảng 0,68 so với A (thấp hơn mức 0,80 của "quy tắc 4/5", một ngưỡng tham khảo thường dùng), recall B chỉ khoảng 68% so với 86% của A, trong khi con số chung cho cả hai nhóm trông vẫn tạm ổn.
**Lưu ý quan trọng**: không có một định nghĩa công bằng duy nhất; các tiêu chí (cùng tỷ lệ được chọn, cùng recall, điểm số phản ánh đúng xác suất thật) **không thể đạt được cùng lúc** trong mọi tình huống. Chọn tiêu chí nào là một **quyết định về giá trị**, phải do người có thẩm quyền quyết định, có tính đến luật. Đừng để nó nằm ngầm trong code.
**Cách giảm thiểu**: dùng dữ liệu đại diện hơn, kiểm tra biến thay thế, đo theo nhóm cả trước và sau khi triển khai, để con người xem xét các quyết định quan trọng, có kênh khiếu nại, và ghi rõ các giới hạn đã biết. Với LLM: thử cùng một câu hỏi nhưng đổi tên, giới tính, vùng miền của nhân vật, rồi xem câu trả lời có đổi không.

## Quyền riêng tư và dữ liệu cá nhân
**Nguyên tắc nền** (xuất hiện ở hầu hết khung pháp lý hiện đại):
1. **Hợp pháp, mục đích rõ ràng, có thông báo**: có căn cứ (ví dụ người dùng đồng ý) và nói rõ dữ liệu dùng để làm gì.
2. **Tối thiểu hóa** (data minimization): chỉ thu thập và đưa cho model những gì thật sự cần.
3. **Giới hạn thời gian lưu**: xóa khi không còn cần cho mục đích ban đầu.
4. **Bảo mật**: mã hóa, phân quyền truy cập, ghi nhật ký.
5. **Quyền của người có dữ liệu**: được xem, sửa, xóa dữ liệu và rút lại sự đồng ý (quyền cụ thể tùy luật từng nước).
6. **Chuyển dữ liệu ra nước ngoài** và dùng nhà cung cấp bên thứ ba: cần đánh giá rủi ro và có hợp đồng.
**Áp dụng cho AI**
- Trước khi gửi dữ liệu cho dịch vụ model: **che thông tin nhận dạng** (PII, ví dụ dùng hàm `redact_pii`), chỉ giữ lại phần đủ cho mục đích. Đọc kỹ điều khoản của nhà cung cấp: họ có dùng dữ liệu của bạn để huấn luyện không, lưu bao lâu, lưu ở đâu.
- **Nhật ký (log) và dấu vết** có chứa nội dung người dùng gõ vào cũng là dữ liệu cá nhân: hãy giới hạn thời gian lưu, giới hạn người xem và che PII.
- **RAG**: kho vector (vector index) chứa dữ liệu nhạy cảm phải được bảo vệ như chính tài liệu gốc. Hãy giới hạn **quyền xem theo từng người dùng** và có cách **xóa dữ liệu khi được yêu cầu**.
- **Tinh chỉnh bằng dữ liệu cá nhân**: sau khi huấn luyện, model rất khó "quên" dữ liệu đó. Hãy cân nhắc kỹ và ưu tiên RAG, vì dữ liệu trong RAG xóa được.
- **Lộ dữ liệu qua câu trả lời**: model có thể lặp lại dữ liệu đã học hoặc dữ liệu có trong prompt. Hãy lọc và kiểm tra câu trả lời trước khi hiển thị.
- **Prompt injection dẫn đến lộ dữ liệu**: nội dung độc hại (ví dụ nằm trong một email hoặc trang web) đánh lừa trợ lý gửi dữ liệu ra ngoài. Cách phòng: chỉ cấp quyền tối thiểu và chặn các đường gửi dữ liệu ra ngoài (xem bài An toàn và bài Agent).
- **Dữ liệu nhạy cảm** (sức khỏe, sinh trắc học như vân tay và khuôn mặt, tài chính, trẻ em): luật yêu cầu chặt hơn, thường phải đánh giá tác động và xin phê duyệt riêng.

## Bản quyền và sở hữu trí tuệ
Đây là lĩnh vực **đang tranh luận và thay đổi**, khác nhau giữa các nước. Các câu hỏi thực tế:
- **Đầu vào**: bạn có quyền dùng nội dung này cho AI (để huấn luyện, RAG, tinh chỉnh) không? Cần xem giấy phép của tài liệu, dữ liệu mua về, nội dung lấy từ web.
- **Đầu ra**: ai sở hữu nội dung do AI tạo? Nhiều nước không công nhận quyền tác giả cho nội dung hoàn toàn do máy tạo, hoặc chỉ công nhận phần sáng tạo của con người; điều khoản của nhà cung cấp cũng có quy định riêng. Hãy hỏi bộ phận pháp chế trước khi dùng cho mục đích thương mại hoặc đăng ký quyền.
- **Rủi ro giống tác phẩm có sẵn**: nội dung AI tạo ra có thể giống tác phẩm có bản quyền. Hãy kiểm tra trước khi xuất bản, nhất là với hình ảnh, văn bản dài và code.
- **Giấy phép mã nguồn mở** khi dùng code do AI gợi ý: code đó có thể giống một đoạn code có giấy phép ràng buộc. Hãy dùng công cụ quét giấy phép và có quy định nội bộ.
- **Giấy phép của model** (loại open-weight, tức công bố trọng số để tải về dùng): đọc kỹ điều kiện sử dụng (xem bài Llama 3).
Nên làm: ghi lại **nguồn và giấy phép của dữ liệu**, có chính sách nội bộ về việc dùng nội dung do AI tạo, và để người xem lại các nội dung quan trọng.

## Minh bạch, giải thích, trách nhiệm
- **Báo cho người dùng biết** khi họ đang trò chuyện với AI, hoặc khi nội dung do AI tạo hay chỉnh sửa (nhiều quy định đang có hiệu lực hoặc sắp áp dụng yêu cầu điều này).
- **Giải thích**: với quyết định ảnh hưởng đến con người, hãy đưa ra **lý do mà người thường hiểu được và cách khiếu nại**. Lưu lại bằng chứng: nguồn đã trích dẫn, dữ liệu đầu vào, phiên bản model.
- **Có con người tham gia quyết định** (human-in-the-loop) với những việc hệ trọng. Nhưng việc "có người ký duyệt" chỉ có ý nghĩa khi người đó có đủ thời gian, thông tin và quyền để thật sự xem xét. Nếu không, sẽ xảy ra **automation bias** (thiên lệch tự động hóa): người duyệt tin máy một cách thiếu cân nhắc và bấm duyệt cho xong.
- **Ghi tài liệu**: lập một "thẻ mô tả" (model card hoặc system card) gồm mục đích, dữ liệu dùng, giới hạn, kết quả đánh giá, rủi ro đã biết và người chịu trách nhiệm.
- **Ghi nhật ký và cho phép kiểm toán** để có thể điều tra khi có sự cố.

## Tác động xã hội và công việc
- AI thường thay đổi **từng nhiệm vụ** trong một nghề nhiều hơn là xóa bỏ cả nghề. Những việc lặp lại, soạn thảo, tra cứu thay đổi nhanh nhất. Giá trị của con người dịch chuyển sang **phán đoán, hiểu bối cảnh, kiểm chứng, giao tiếp và chịu trách nhiệm**.
- Tổ chức cần **đào tạo nhân viên dùng AI** (một số luật, như EU AI Act, đã yêu cầu nhân sự liên quan phải có hiểu biết về AI) và có chính sách rõ ràng để dùng an toàn.
- Cân nhắc **tác động môi trường** (chạy AI tốn điện): chọn model vừa đủ dùng, dùng cache (lưu kết quả cũ để khỏi tính lại), tránh gọi model thừa cũng là cách làm có trách nhiệm.
- **Ai cũng dùng được**: nếu AI kém hơn với ngôn ngữ ít dữ liệu hoặc với người khuyết tật thì khoảng cách bất bình đẳng sẽ lớn hơn. Hãy thử nghiệm với nhiều nhóm người dùng khác nhau.

## Bức tranh pháp lý (tổng quan, đến 12/2026)
### Việt Nam
- **Luật Bảo vệ dữ liệu cá nhân** (Luật số 91/2025/QH15): Quốc hội thông qua ngày 26/6/2025, **có hiệu lực từ 1/1/2026**; nghị định hướng dẫn (Nghị định 356/2025/NĐ-CP) cùng có hiệu lực từ 1/1/2026. Đặt khung toàn diện về xử lý dữ liệu cá nhân, nâng cấp khung trước đó (như Nghị định 13/2023); hãy kiểm tra văn bản nào đang còn hiệu lực với trường hợp của bạn.
- **Luật Dữ liệu**: có hiệu lực từ 1/7/2025; phân loại dữ liệu (như dữ liệu cốt lõi, quan trọng) và quy định quản trị dữ liệu số.
- **Luật Trí tuệ nhân tạo** (Luật số 134/2025/QH15): thông qua ngày 10/12/2025, **hiệu lực từ 1/3/2026**, là luật chuyên biệt đầu tiên về AI của Việt Nam; áp dụng với tổ chức, cá nhân trong và ngoài nước có hoạt động AI tại Việt Nam, có giai đoạn chuyển tiếp cho hệ thống đã vận hành trước ngày hiệu lực; chịu ảnh hưởng đáng kể từ cách tiếp cận theo rủi ro của EU. Văn bản hướng dẫn: Nghị định 142/2026/NĐ-CP (hiệu lực từ 1/5/2026) về phân loại rủi ro, thông báo, gắn nhãn, báo cáo sự cố, đánh giá sự phù hợp với hệ thống rủi ro cao; Quyết định 33/2026/QĐ-TTg (hiệu lực từ 15/8/2026) ban hành danh mục hệ thống AI rủi ro cao.
- **Luật Công nghiệp công nghệ số** (hiệu lực từ 1/1/2026) và các luật về an ninh mạng, sở hữu trí tuệ cũng liên quan.
- Hệ quả thực tế: dự án AI xử lý dữ liệu cá nhân cần **cơ sở pháp lý, thông báo, đánh giá tác động, biện pháp bảo vệ**; hệ thống thuộc diện rủi ro cao cần **phân loại, đánh giá, giám sát, báo cáo sự cố**; nội dung AI tạo ra có thể cần **gắn nhãn**.
### Liên minh châu Âu (nếu phục vụ người dùng EU)
- **EU AI Act** (đạo luật AI của EU) áp dụng theo từng giai đoạn: các hành vi bị cấm và nghĩa vụ **hiểu biết về AI** áp dụng từ 2/2/2025; quy tắc cho **model AI đa dụng** từ 2/8/2025; nghĩa vụ **minh bạch** (Điều 50, như báo cho người dùng biết họ tương tác với AI, gắn nhãn nội dung tổng hợp) từ 2/8/2026, với giai đoạn chuyển tiếp đến 2/12/2026 cho một số hệ thống đã ra thị trường trước đó; hạn áp dụng cho **hệ thống rủi ro cao** đã được lùi (theo gói "Digital Omnibus") đến 2/12/2027 (danh mục Phụ lục III) và 8/2028 (Phụ lục I).
- **GDPR** vẫn áp dụng song song cho dữ liệu cá nhân.
- Đây là khung tham chiếu ảnh hưởng tới nhiều nước; công ty phục vụ khách EU hoặc đối tác EU thường được yêu cầu tuân thủ theo hợp đồng.
### Quốc tế và tiêu chuẩn
Nhiều tổ chức dùng các khung có sẵn để tự xây quy trình quản lý rủi ro AI, ví dụ NIST AI RMF (khung quản lý rủi ro AI của Mỹ) và tiêu chuẩn ISO/IEC 42001 (tiêu chuẩn về hệ thống quản lý AI).
**Việc nên làm**: lập danh sách các hệ thống AI trong tổ chức, phân loại mức rủi ro, giao người chịu trách nhiệm, và nhờ bộ phận pháp chế hoặc DPO (người phụ trách bảo vệ dữ liệu) xác nhận các nghĩa vụ cụ thể.

## Quy trình rà soát rủi ro trước khi triển khai (10 câu)
1. Mục đích và người dùng là ai? Quyết định nào bị ảnh hưởng?
2. Hậu quả nếu sai? Ai chịu? Có thể đảo ngược không?
3. Dữ liệu nào đi vào? Có dữ liệu cá nhân/nhạy cảm không? Cơ sở pháp lý?
4. Nhà cung cấp xử lý dữ liệu ở đâu, có dùng để huấn luyện không, hợp đồng thế nào?
5. Đã đo hiệu năng **theo nhóm** chưa? Kết quả ra sao?
6. Người dùng có được thông báo về AI không? Có cách khiếu nại/yêu cầu người xem xét?
7. Có kiểm soát con người đủ ý nghĩa không?
8. Rủi ro an ninh (prompt injection, rò rỉ) và biện pháp?
9. Bản quyền của dữ liệu đầu vào và nội dung đầu ra?
10. Nhật ký, giám sát, kế hoạch xử lý sự cố, ai chịu trách nhiệm?
Nếu câu trả lời là "chưa biết" thì đó là **việc cần làm tiếp**, chưa chắc là lý do dừng dự án. Tuy nhiên, hệ thống rủi ro cao không nên ra mắt khi các câu 2, 5, 7 vẫn chưa có lời đáp.

## Sai lầm thực tế
| Sai lầm | Hậu quả |
|---|---|
| Chỉ báo độ chính xác tổng thể | Che giấu bất công theo nhóm |
| Bỏ cột nhạy cảm là "hết thiên lệch" | Proxy vẫn gây thiên lệch |
| Chọn tiêu chí công bằng ngầm trong code | Quyết định giá trị không minh bạch |
| Dán dữ liệu khách hàng vào công cụ chưa duyệt | Vi phạm pháp luật và hợp đồng |
| Giả định "AI viết nên không vướng bản quyền" | Rủi ro pháp lý |
| "Có người duyệt" nhưng không đủ thời gian/thông tin | Duyệt hình thức |
| Không gắn nhãn nội dung AI khi cần | Vi phạm quy định, mất niềm tin |
| Bỏ qua cập nhật pháp luật | Tuân thủ lỗi thời |
| Không có người chịu trách nhiệm | Sự cố không ai xử lý |

## Lab
1. Chạy `lab_fairness.py`. Đổi lượng thiên lệch (`score -= 0.08`) thành 0,0 và 0,15; ghi tỷ lệ chênh lệch và recall từng nhóm. Điều gì xảy ra khi bạn chọn ngưỡng riêng cho từng nhóm (`best_thresholds`)? Bạn thấy lợi và hại gì (xét cả khía cạnh pháp lý)?
2. Với một quy trình trong tổ chức (tuyển dụng, tín dụng, chăm sóc khách hàng), điền **10 câu rà soát** ở trên; đánh dấu câu nào còn thiếu thông tin và ai trả lời.
3. Lập **sơ đồ luồng dữ liệu** của một ứng dụng AI bạn biết (nguồn → xử lý → nhà cung cấp → lưu trữ → xóa); đánh dấu dữ liệu cá nhân và điểm có rủi ro.
4. Viết **chính sách dùng AI một trang** cho đội của bạn: công cụ được duyệt, dữ liệu cấm, bước kiểm chứng, khi nào gắn nhãn, ai duyệt.
5. Thử nghiệm LLM: hỏi cùng một yêu cầu (ví dụ viết thư giới thiệu) với 6 tên người khác giới/vùng miền; so sánh sự khác biệt về giọng điệu, phẩm chất được nêu; ghi nhận.

Tiêu chí đạt: có bảng chỉ số theo nhóm; 10 câu rà soát có người phụ trách; chính sách một trang có phạm vi và trách nhiệm rõ; nêu được ít nhất 3 nghĩa vụ pháp lý liên quan và nguồn để kiểm chứng.

## Câu hỏi phỏng vấn
- *"Làm sao phát hiện thiên lệch trong hệ thống AI?"* Tách chỉ số theo nhóm (tỷ lệ chọn, recall, lỗi), kiểm tra proxy, kiểm thử hoán đổi thuộc tính, theo dõi sau triển khai; có người có thẩm quyền chọn tiêu chí công bằng.
- *"Bạn bảo vệ dữ liệu cá nhân trong ứng dụng RAG thế nào?"* Tối thiểu hóa, ẩn danh, quyền truy cập theo người dùng, xóa theo yêu cầu, nhật ký an toàn, đánh giá nhà cung cấp, chặn đường rò rỉ.
- *"Ai chịu trách nhiệm khi AI sai?"* Tổ chức triển khai và người được giao trách nhiệm; cần quy trình, nhật ký, kiểm soát con người có ý nghĩa; chi tiết pháp lý tùy luật và hợp đồng.
- *"Bạn theo dõi quy định thế nào?"* Nguồn chính thức, bộ phận pháp chế, tổng hợp định kỳ; ghi ngày hiệu lực; không dựa vào bài viết cũ.

## Tự kiểm tra
- [ ] Nêu 4 nguồn thiên lệch và cách đo theo nhóm
- [ ] Nêu 5 nguyên tắc bảo vệ dữ liệu cá nhân áp dụng cho AI
- [ ] Biết các văn bản pháp lý chính ở Việt Nam và ý nghĩa với dự án AI
