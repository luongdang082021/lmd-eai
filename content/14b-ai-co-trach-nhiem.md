---
title: AI có trách nhiệm - thiên lệch, riêng tư, bản quyền, minh bạch và khung pháp lý (Việt Nam, EU)
week: 5
session: Mở rộng - tự biên soạn
official: no
---
## Mục tiêu học tập
- Nhận diện và **đo** thiên lệch/bất công của hệ thống AI, thay vì chỉ nói "cần công bằng".
- Áp dụng nguyên tắc **bảo vệ dữ liệu cá nhân** khi thiết kế và dùng AI (thu thập tối thiểu, ẩn danh, quyền của chủ thể dữ liệu).
- Hiểu các vấn đề **bản quyền, minh bạch, giải thích, trách nhiệm giải trình**.
- Nắm **bức tranh pháp lý** ở Việt Nam và EU, và biết hỏi gì với bộ phận pháp chế.
- Có một **quy trình rà soát rủi ro** cho dự án AI trước khi đưa vào sử dụng.

> Lưu ý: bài này cung cấp kiến thức tổng quan để bạn đặt đúng câu hỏi; **không phải tư vấn pháp lý**. Luật và văn bản hướng dẫn đang thay đổi nhanh; thông tin dưới đây tổng hợp từ các nguồn công khai đến tháng 12/2026. Luôn kiểm tra văn bản hiện hành và hỏi chuyên gia pháp lý cho quyết định có hậu quả.

Mã: [lab_fairness.py](examples/lab_fairness.py), [lab_injection_guard.py](examples/lab_injection_guard.py).

## Bối cảnh thực tế
Sự cố AI phần lớn không do "AI nổi loạn" mà do những lỗi con người thiết kế quen thuộc: dữ liệu thiên lệch cho kết quả bất công; dán dữ liệu khách hàng vào công cụ không được duyệt; nội dung do AI tạo gây hiểu lầm hoặc vi phạm bản quyền; hệ thống tự động ra quyết định ảnh hưởng đến người (tuyển dụng, tín dụng) mà không ai giải thích hay xem lại được. Trách nhiệm là một phần của chất lượng kỹ thuật, và ngày càng là **nghĩa vụ pháp lý**.

## Năm trụ cột
| Trụ cột | Câu hỏi chính |
|---|---|
| Công bằng | Hệ thống có đối xử khác nhau giữa các nhóm người không? |
| Riêng tư và an ninh dữ liệu | Dữ liệu cá nhân được thu, dùng, lưu, chia sẻ thế nào, có cơ sở hợp pháp không? |
| Minh bạch và giải thích | Người dùng biết họ đang tương tác với AI không? Có giải thích được quyết định không? |
| An toàn và độ tin cậy | Hệ thống có thể gây hại khi sai không, và có kiểm soát/giám sát của con người không? |
| Trách nhiệm giải trình | Ai chịu trách nhiệm, có nhật ký, có cách khiếu nại và sửa không? |

## Thiên lệch và công bằng
**Nguồn thiên lệch**
- **Dữ liệu** không đại diện hoặc phản ánh định kiến lịch sử (ví dụ dữ liệu tuyển dụng quá khứ thiên về một nhóm).
- **Nhãn** do người gắn mang định kiến.
- **Biến đại diện (proxy)**: bỏ cột "giới tính" nhưng giữ biến tương quan mạnh (khu vực, trường học) vẫn gây thiên lệch.
- **Mô hình ngôn ngữ** học khuôn mẫu từ văn bản; chất lượng kém hơn với phương ngữ/ngôn ngữ ít tài nguyên.
- **Vòng phản hồi**: hệ thống ảnh hưởng dữ liệu tương lai, củng cố thiên lệch.
**Cách đo**: tách chỉ số **theo nhóm**: tỷ lệ được chọn, recall, tỷ lệ báo nhầm; so tỷ lệ chênh lệch. `lab_fairness.py` mô phỏng hai nhóm có năng lực thật như nhau nhưng điểm của nhóm B bị lệch nhẹ: tỷ lệ chọn của B bằng khoảng 0,68 so với A (dưới quy tắc 4/5 tham khảo là 0,80), recall B chỉ khoảng 68% so với 86% của A, trong khi tổng thể trông tạm ổn.
**Lưu ý quan trọng**: không có một định nghĩa công bằng duy nhất; các tiêu chí (cân bằng tỷ lệ chọn, cân bằng recall, hiệu chỉnh) **không thể thỏa mãn đồng thời** trong mọi tình huống. Việc chọn tiêu chí là **quyết định giá trị**, cần người có thẩm quyền và bối cảnh pháp lý. Đừng giấu nó trong code.
**Giảm thiểu**: dữ liệu đại diện hơn, kiểm tra proxy, đo theo nhóm trước và sau triển khai, con người xem xét quyết định ảnh hưởng lớn, kênh khiếu nại, tài liệu hóa giới hạn đã biết. Với LLM: thử nghiệm bằng bộ câu hỏi thay đổi tên/giới/vùng miền và xem câu trả lời có thay đổi không.

## Quyền riêng tư và dữ liệu cá nhân
**Nguyên tắc nền** (xuất hiện ở hầu hết khung pháp lý hiện đại):
1. **Hợp pháp, mục đích rõ ràng, thông báo**: có cơ sở (ví dụ đồng ý) và nói rõ dùng để làm gì.
2. **Tối thiểu hóa**: chỉ thu và đưa vào mô hình những gì cần.
3. **Giới hạn lưu trữ**: xóa khi hết mục đích.
4. **Bảo mật**: mã hóa, phân quyền, nhật ký.
5. **Quyền của chủ thể dữ liệu**: truy cập, chỉnh sửa, xóa, rút lại đồng ý (quyền cụ thể phụ thuộc luật).
6. **Chuyển dữ liệu xuyên biên giới** và dùng nhà cung cấp bên thứ ba: cần đánh giá và hợp đồng.
**Áp dụng cho AI**
- Trước khi gửi dữ liệu cho dịch vụ model: **ẩn danh/che** (`redact_pii`), đủ cho mục đích; kiểm tra điều khoản (có dùng dữ liệu để huấn luyện không, lưu bao lâu, ở đâu).
- **Nhật ký và dấu vết** chứa nội dung người dùng là dữ liệu cá nhân: giới hạn thời gian, truy cập, ẩn PII.
- **RAG**: chỉ mục vector chứa dữ liệu nhạy cảm cần cùng mức bảo vệ như văn bản gốc; áp **quyền truy cập theo người dùng** và hỗ trợ **xóa theo yêu cầu**.
- **Tinh chỉnh bằng dữ liệu cá nhân**: khó "quên" sau khi huấn luyện; cân nhắc kỹ, ưu tiên RAG (xóa được).
- **Rò rỉ qua đầu ra**: model có thể lặp lại dữ liệu huấn luyện/ngữ cảnh; lọc đầu ra, kiểm tra.
- **Tiêm lệnh dẫn đến lộ dữ liệu**: nội dung độc hại ép trợ lý gửi dữ liệu ra ngoài; quyền tối thiểu, chặn đường ra (bài An toàn, Agent).
- **Dữ liệu nhạy cảm** (sức khỏe, sinh trắc học, tài chính, trẻ em): yêu cầu chặt hơn; thường cần đánh giá tác động và phê duyệt riêng.

## Bản quyền và sở hữu trí tuệ
Đây là lĩnh vực **đang tranh luận và thay đổi**, khác nhau giữa các nước. Các câu hỏi thực tế:
- **Đầu vào**: bạn có quyền dùng nội dung này làm dữ liệu cho AI (huấn luyện, RAG, tinh chỉnh) không? Giấy phép của tài liệu, dữ liệu mua, nội dung web.
- **Đầu ra**: ai sở hữu nội dung AI tạo? Nhiều hệ thống pháp luật không công nhận quyền tác giả cho nội dung hoàn toàn do máy tạo, hoặc chỉ công nhận phần đóng góp sáng tạo của con người; điều khoản của nhà cung cấp quy định thêm. Hỏi pháp chế trước khi dùng thương mại hoặc đăng ký quyền.
- **Rủi ro sao chép**: đầu ra có thể giống tác phẩm có bản quyền; kiểm tra trước khi xuất bản, đặc biệt với hình ảnh, văn bản dài, mã nguồn.
- **Giấy phép mã nguồn mở** khi dùng mã do AI gợi ý: kiểm tra, dùng công cụ quét giấy phép, quy định nội bộ.
- **Giấy phép model** (open-weight): đọc điều kiện sử dụng (bài Llama 3).
Thực hành: ghi lại **nguồn dữ liệu và giấy phép**, có chính sách nội bộ về dùng nội dung AI tạo, rà soát nội dung quan trọng bằng người.

## Minh bạch, giải thích, trách nhiệm
- **Báo cho người dùng biết** khi họ đang tương tác với AI hoặc khi nội dung là do AI tạo/chỉnh sửa (nhiều quy định hiện hành và sắp áp dụng yêu cầu điều này).
- **Giải thích**: với quyết định ảnh hưởng đến người, cung cấp **lý do có thể hiểu và cách khiếu nại**; lưu bằng chứng (nguồn trích dẫn, đầu vào, phiên bản mô hình).
- **Con người trong vòng lặp** cho quyết định hệ trọng; nhưng "con người ký duyệt" không có ý nghĩa nếu họ không có thời gian/thông tin/quyền để thật sự xem xét (hiện tượng **thiên lệch tự động hóa**: tin máy quá mức).
- **Tài liệu hóa**: thẻ model/hệ thống (mục đích, dữ liệu, giới hạn, kết quả đánh giá, rủi ro đã biết, người chịu trách nhiệm).
- **Nhật ký và kiểm toán** để có thể điều tra sự cố.

## Tác động xã hội và công việc
- AI thay đổi **nhiệm vụ** trong nghề nhiều hơn xóa bỏ cả nghề: các việc lặp lại, soạn thảo, tra cứu thay đổi nhanh nhất. Giá trị chuyển sang **phán đoán, hiểu bối cảnh, kiểm chứng, giao tiếp, trách nhiệm**.
- Tổ chức cần **đào tạo kỹ năng AI** (nhiều quy định, như EU AI Act, đã đặt nghĩa vụ về hiểu biết AI cho nhân sự liên quan) và chính sách rõ để dùng an toàn.
- Cân nhắc **tác động môi trường** (năng lượng tính toán): chọn model đủ dùng, cache, tránh gọi thừa cũng là hành động có trách nhiệm.
- **Tiếp cận công bằng**: chất lượng thấp hơn cho ngôn ngữ ít tài nguyên và người khuyết tật có thể mở rộng khoảng cách; thử nghiệm với người dùng đa dạng.

## Bức tranh pháp lý (tổng quan, đến 12/2026)
### Việt Nam
- **Luật Bảo vệ dữ liệu cá nhân** (Luật số 91/2025/QH15): Quốc hội thông qua ngày 26/6/2025, **có hiệu lực từ 1/1/2026**; nghị định hướng dẫn (Nghị định 356/2025/NĐ-CP) cùng có hiệu lực từ 1/1/2026. Đặt khung toàn diện về xử lý dữ liệu cá nhân, nâng cấp khung trước đó (như Nghị định 13/2023); hãy kiểm tra văn bản nào đang còn hiệu lực với trường hợp của bạn.
- **Luật Dữ liệu**: có hiệu lực từ 1/7/2025; phân loại dữ liệu (như dữ liệu cốt lõi, quan trọng) và quy định quản trị dữ liệu số.
- **Luật Trí tuệ nhân tạo** (Luật số 134/2025/QH15): thông qua ngày 10/12/2025, **hiệu lực từ 1/3/2026**, là luật chuyên biệt đầu tiên về AI của Việt Nam; áp dụng với tổ chức, cá nhân trong và ngoài nước có hoạt động AI tại Việt Nam, có giai đoạn chuyển tiếp cho hệ thống đã vận hành trước ngày hiệu lực; chịu ảnh hưởng đáng kể từ cách tiếp cận theo rủi ro của EU. Văn bản hướng dẫn: Nghị định 142/2026/NĐ-CP (hiệu lực từ 1/5/2026) về phân loại rủi ro, thông báo, gắn nhãn, báo cáo sự cố, đánh giá sự phù hợp với hệ thống rủi ro cao; Quyết định 33/2026/QĐ-TTg (hiệu lực từ 15/8/2026) ban hành danh mục hệ thống AI rủi ro cao.
- **Luật Công nghiệp công nghệ số** (hiệu lực từ 1/1/2026) và các luật về an ninh mạng, sở hữu trí tuệ cũng liên quan.
- Hệ quả thực tế: dự án AI xử lý dữ liệu cá nhân cần **cơ sở pháp lý, thông báo, đánh giá tác động, biện pháp bảo vệ**; hệ thống thuộc diện rủi ro cao cần **phân loại, đánh giá, giám sát, báo cáo sự cố**; nội dung AI tạo ra có thể cần **gắn nhãn**.
### Liên minh châu Âu (nếu phục vụ người dùng EU)
- **EU AI Act** áp dụng theo giai đoạn: các thực hành bị cấm và nghĩa vụ **hiểu biết về AI** áp dụng từ 2/2/2025; quy tắc cho **model AI đa dụng** từ 2/8/2025; nghĩa vụ **minh bạch** (Điều 50, như báo cho người dùng biết họ tương tác với AI, gắn nhãn nội dung tổng hợp) từ 2/8/2026, với giai đoạn chuyển tiếp đến 2/12/2026 cho một số hệ thống đã ra thị trường trước đó; hạn áp dụng cho **hệ thống rủi ro cao** đã được lùi (theo gói "Digital Omnibus") đến 2/12/2027 (danh mục Phụ lục III) và 8/2028 (Phụ lục I).
- **GDPR** vẫn áp dụng song song cho dữ liệu cá nhân.
- Đây là khung tham chiếu ảnh hưởng tới nhiều nước; công ty phục vụ khách EU hoặc đối tác EU thường được yêu cầu tuân thủ theo hợp đồng.
### Quốc tế và tiêu chuẩn
Khung quản trị rủi ro AI như NIST AI RMF và tiêu chuẩn ISO/IEC 42001 (hệ thống quản lý AI) được nhiều tổ chức dùng làm cấu trúc nội bộ.
**Việc nên làm**: lập danh mục các hệ thống AI trong tổ chức, phân loại rủi ro, chỉ định người chịu trách nhiệm, và để pháp chế/DPO xác nhận nghĩa vụ cụ thể.

## Quy trình rà soát rủi ro trước khi triển khai (10 câu)
1. Mục đích và người dùng là ai? Quyết định nào bị ảnh hưởng?
2. Hậu quả nếu sai? Ai chịu? Có thể đảo ngược không?
3. Dữ liệu nào đi vào? Có dữ liệu cá nhân/nhạy cảm không? Cơ sở pháp lý?
4. Nhà cung cấp xử lý dữ liệu ở đâu, có dùng để huấn luyện không, hợp đồng thế nào?
5. Đã đo hiệu năng **theo nhóm** chưa? Kết quả ra sao?
6. Người dùng có được thông báo về AI không? Có cách khiếu nại/yêu cầu người xem xét?
7. Có kiểm soát con người đủ ý nghĩa không?
8. Rủi ro an ninh (tiêm lệnh, rò rỉ) và biện pháp?
9. Bản quyền của dữ liệu đầu vào và nội dung đầu ra?
10. Nhật ký, giám sát, kế hoạch xử lý sự cố, ai chịu trách nhiệm?
Câu trả lời "chưa biết" là **công việc còn phải làm**, chưa phải lý do để dừng; nhưng hệ thống rủi ro cao không nên ra mắt khi các câu 2, 5, 7 chưa có lời đáp.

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
