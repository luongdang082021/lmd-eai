---
title: Dùng AI trong công việc và đời sống hằng ngày - phương pháp, mẫu prompt, kiểm chứng
week: 0
session: Nền tảng - tự biên soạn
official: no
---
## Mục tiêu học tập
- Biết **việc nào nên giao cho AI, việc nào không** bằng một bộ tiêu chí cụ thể.
- Viết yêu cầu (prompt) cho công việc văn phòng bằng khung **vai trò - bối cảnh - nhiệm vụ - ràng buộc - định dạng**.
- **Kiểm chứng** đầu ra của AI một cách có hệ thống thay vì tin hoặc nghi ngờ cảm tính.
- Biết **dữ liệu nào không được dán** vào chatbot và cách ẩn thông tin.
- Xây thói quen dùng AI để **học nhanh hơn** thay vì thay thế việc tư duy.

Bài này dành cho cả người không viết code. Người làm kỹ thuật cũng nên đọc: đây là cách bạn hướng dẫn đồng nghiệp và người dùng cuối.

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **Prompt**: Đoạn chữ bạn gửi cho AI.
- **Hallucination (ảo giác)**: AI nói điều sai nhưng nghe rất tự tin, hoặc bịa nguồn.
- **Dữ liệu nhạy cảm**: Thông tin không nên gửi cho dịch vụ bên ngoài: dữ liệu khách hàng, hợp đồng, mật khẩu, thông tin cá nhân.

## Bối cảnh thực tế
Hầu hết giá trị của AI với người đi làm không đến từ hệ thống phức tạp mà từ việc dùng **trợ lý hội thoại** (chatbot) đúng cách cho các việc lặp lại: soạn thảo, tóm tắt, dịch, phân tích, học kiến thức mới, nghĩ ý tưởng. Hai nhóm người thất vọng: nhóm tin tuyệt đối (gặp thông tin bịa, gửi đi, gây hậu quả) và nhóm bỏ cuộc sau một lần thử tệ (vì hỏi quá chung chung). Phương pháp trong bài giúp tránh cả hai.

## Mô hình tư duy: AI là cộng sự nhanh, thiếu ngữ cảnh, đôi khi tự tin sai
- **Giỏi**: soạn nháp, viết lại, tóm tắt, dịch, giải thích, liệt kê phương án, chuyển định dạng, tìm lỗi, đóng vai người phản biện.
- **Yếu hoặc nguy hiểm**: sự kiện cụ thể và mới (nếu không có tìm kiếm), con số và trích dẫn chính xác, tính toán dài, điều gì bạn biết mà nó không biết (nội bộ công ty), quyết định có hậu quả pháp lý/y tế/tài chính.
- **Nó không biết bạn**: nó chỉ có những gì bạn viết trong cuộc trò chuyện (và có thể bộ nhớ nếu bạn bật). Câu hỏi mơ hồ cho kết quả chung chung.
- **Bạn chịu trách nhiệm** với kết quả bạn dùng. "AI viết" không phải lý do khi có sai sót.

## Nên giao hay không: bốn câu hỏi
1. **Sai thì hậu quả thế nào?** Thấp (nháp nội bộ, ý tưởng) → giao thoải mái. Cao (hợp đồng, y tế, số liệu báo cáo) → AI hỗ trợ, người quyết định và kiểm chứng.
2. **Tôi kiểm tra kết quả dễ không?** Kiểm tra dễ hơn tự làm (tóm tắt, định dạng, mã đơn giản) → rất đáng. Kiểm tra khó như tự làm → cẩn trọng.
3. **Có dữ liệu nhạy cảm không?** Có → xem phần Dữ liệu bên dưới.
4. **Tôi có đủ kiến thức để nhận ra sai không?** Nếu không, bạn không phát hiện được lỗi tinh vi: dùng để học, đối chiếu nguồn, hỏi chuyên gia.
Quy tắc ngắn: *giao việc nháp và việc kiểm tra được; giữ phần phán đoán và trách nhiệm.*

## Khung viết yêu cầu: 5 phần
| Phần | Nội dung | Ví dụ |
|---|---|---|
| Vai trò | Ai đang làm | "Bạn là chuyên viên nhân sự có 10 năm kinh nghiệm" |
| Bối cảnh | Tình huống, người nhận, mục đích | "Tôi gửi cho nhân viên mới vào ngày đầu tiên; công ty 50 người, văn hóa thân thiện" |
| Nhiệm vụ | Việc cụ thể | "Soạn email chào mừng" |
| Ràng buộc | Độ dài, giọng, điều cấm | "Dưới 150 từ, không dùng từ sáo rỗng, không hứa điều chưa có" |
| Định dạng | Hình thức đầu ra | "Tiêu đề + 3 gạch đầu dòng + 1 câu kết" |
Mẹo bổ sung:
- Đưa **ví dụ mẫu** về điều bạn muốn ("Giọng giống đoạn sau: ...").
- Cho phép nó **hỏi lại**: "Nếu thiếu thông tin, hãy hỏi tôi tối đa 3 câu trước khi viết."
- Làm **nhiều lượt**: bản nháp → "ngắn hơn, bớt trang trọng" → "thêm ví dụ". Lặp lại nhanh hơn viết hoàn hảo ngay lần đầu.
- Yêu cầu **nhiều phương án** để chọn.
Chi tiết kỹ thuật hơn ở bài [Prompt cho người mới](#/lesson/00h-prompt-starter) và [Prompt engineering](#/lesson/02b-prompt-engineering).

## Công thức cho việc thường gặp
**Tóm tắt tài liệu/cuộc họp**
> Đây là biên bản họp (dán). Tóm tắt thành: (1) quyết định đã chốt, (2) việc cần làm kèm người phụ trách và hạn, (3) câu hỏi còn mở. Chỉ dùng thông tin trong văn bản; nếu thiếu người phụ trách hoặc hạn thì ghi "chưa rõ", đừng đoán.

**Soạn email khó**
> Tôi cần từ chối một yêu cầu giảm giá từ khách hàng lâu năm nhưng giữ quan hệ. Bối cảnh: (...). Viết 2 phiên bản: một kiên quyết, một mềm mỏng. Mỗi bản dưới 120 từ, có một đề nghị thay thế cụ thể.

**Phân tích bảng số liệu** (khi chatbot có thể chạy code hoặc đọc tệp)
> Tệp đính kèm là doanh thu theo tháng. Cho tôi: xu hướng chính, 3 điểm bất thường, và các phép tính bạn đã dùng để tôi kiểm tra lại. Nếu dữ liệu thiếu hoặc nghi sai, hãy nói rõ.
Với số liệu quan trọng, **yêu cầu nó trình bày công thức** và tự tính lại bằng bảng tính.

**Học một chủ đề mới**
> Tôi là người làm marketing, chưa biết gì về SQL. Dạy tôi theo 5 bước, mỗi bước có một bài tập nhỏ. Sau mỗi bước, hỏi tôi một câu để kiểm tra rồi mới sang bước sau.

**Chuẩn bị phỏng vấn/thuyết trình**
> Đóng vai người phỏng vấn khó tính cho vị trí (...). Hỏi tôi từng câu một, đợi tôi trả lời rồi nhận xét điểm mạnh yếu và gợi ý cải thiện.

**Ra quyết định**
> Tôi đang cân nhắc A và B (bối cảnh). Liệt kê tiêu chí quan trọng, đánh giá từng phương án, nêu rủi ro lớn nhất của mỗi bên, và đặt 3 câu hỏi tôi nên tự hỏi trước khi chọn. Đừng đưa kết luận cuối cùng.

**Dịch và chuẩn hóa văn phong**
> Dịch sang tiếng Anh lịch sự, dùng cho khách hàng Nhật. Giữ nguyên số liệu và tên riêng. Chỉ ra chỗ nào bạn không chắc.

## Kiểm chứng đầu ra: quy trình 5 bước
1. **Phân loại** nội dung: sự kiện, con số, trích dẫn, ý kiến, mã. Mỗi loại kiểm tra khác nhau.
2. **Đối chiếu nguồn gốc**: yêu cầu nó nêu nguồn rồi **tự mở nguồn đó**. Nguồn có thật không? Có nói đúng điều đó không? (Chatbot đôi khi bịa đường dẫn, tên bài báo, số hiệu văn bản.)
3. **Tính lại** các con số và phép tính quan trọng bằng cách độc lập (máy tính, bảng tính).
4. **Hỏi ngược**: "Điều gì trong câu trả lời trên có thể sai? Bạn không chắc ở đâu?" Hoặc hỏi cùng câu ở một chatbot khác và đối chiếu chỗ khác nhau.
5. **Kiểm tra bằng người hiểu biết** với nội dung có hậu quả (pháp lý, y tế, tài chính, an toàn).
Dấu hiệu cần nghi ngờ: tên người/ngày/số hiệu quá cụ thể mà bạn không cung cấp; giọng quá chắc chắn cho điều không ai biết chắc; trích dẫn nguyên văn dài; câu trả lời **khớp hoàn toàn với điều bạn mong muốn nghe** (xu hướng chiều ý người dùng).

## Dữ liệu: cái gì không được dán
Mọi thứ bạn dán vào dịch vụ bên ngoài có thể được lưu, xem xét hoặc dùng theo điều khoản của dịch vụ và chính sách công ty. Trước khi dùng cho công việc, **đọc chính sách của công ty** và điều khoản/cài đặt riêng tư của công cụ (nhiều dịch vụ doanh nghiệp có cam kết không dùng dữ liệu để huấn luyện, khác với bản cá nhân; hãy kiểm tra thay vì đoán).
| Loại | Quy tắc |
|---|---|
| Thông tin cá nhân (tên + CCCD, số điện thoại, địa chỉ, hồ sơ nhân sự, bệnh án) | **Không dán**; thay bằng ký hiệu ("Nhân viên A") |
| Mật khẩu, khóa API, mã bí mật | **Không bao giờ** dán |
| Dữ liệu khách hàng, hợp đồng, báo giá, tài chính nội bộ | Chỉ dùng công cụ công ty đã phê duyệt |
| Mã nguồn độc quyền | Theo chính sách công ty; ưu tiên công cụ được duyệt |
| Thông tin công khai, nội dung tự viết | Thường ổn |
Cách ẩn thông tin: thay tên bằng nhãn, làm tròn số, bỏ chi tiết định danh, hoặc dùng dữ liệu giả có cấu trúc giống thật. Tham khảo thêm bài [Dữ liệu cá nhân và pháp lý](#/lesson/14b-ai-co-trach-nhiem).

## Dùng AI để học nhanh hơn, không phải để lười hơn
Nghiên cứu về học tập cho thấy việc **tự truy hồi và tự giải thích** mới tạo trí nhớ; đọc câu trả lời có sẵn thì dễ có cảm giác "hiểu" nhưng không nhớ lâu. Cách dùng AI hiệu quả:
- Nhờ nó **ra bài tập và chấm**, thay vì chỉ giải hộ.
- **Tự giải thích lại** bằng lời của bạn, rồi nhờ nó chỉ ra chỗ hổng.
- Hỏi "tại sao" và "ví dụ phản chứng", không chỉ "là gì".
- Với kỹ năng nghề (code, viết, phân tích): tự làm bản nháp trước, dùng AI để phản biện.
Câu hỏi tự kiểm tra: *Nếu mất AI vào ngày mai, tôi còn làm được việc này không?* Nếu câu trả lời là không với kỹ năng cốt lõi của nghề, hãy điều chỉnh cách dùng.

## Tự động hóa việc lặp lại (không cần code)
Khi một việc có quy trình lặp lại (lọc email, tóm tắt báo cáo hằng tuần, điền biểu mẫu), bạn có thể nối AI với ứng dụng khác bằng công cụ tự động hóa không cần code hoặc tính năng tích hợp sẵn của ứng dụng văn phòng. Nguyên tắc: bắt đầu bằng **một việc nhỏ, ít rủi ro**; để **người duyệt** trước bước gửi/xóa/thanh toán; ghi lại kết quả để kiểm tra; ước lượng thời gian tiết kiệm (xem bài [Ứng dụng và ROI](#/lesson/14d-use-case-roi)). Kỹ sư: các nguyên tắc này chính là Human-in-the-loop và quyền tối thiểu ở bài Agent.

## Sai lầm thực tế
| Sai lầm | Hậu quả | Cách tránh |
|---|---|---|
| Hỏi một câu mơ hồ rồi kết luận "AI dở" | Bỏ lỡ giá trị | Dùng khung 5 phần, lặp nhiều lượt |
| Gửi nguyên văn đầu ra cho khách | Lỗi sự thật, giọng lạ | Luôn đọc, kiểm chứng, sửa giọng |
| Dán dữ liệu khách hàng vào công cụ cá nhân | Vi phạm chính sách/pháp luật | Công cụ được duyệt, ẩn danh |
| Tin trích dẫn và số liệu | Thông tin bịa | Mở nguồn, tính lại |
| Dùng AI cho việc bạn không thể đánh giá | Không phát hiện sai | Dùng để học, nhờ chuyên gia |
| Không nói với đồng nghiệp/khách rằng có dùng AI khi cần | Mất tín nhiệm | Tuân thủ quy định minh bạch của tổ chức |
| Phụ thuộc hoàn toàn | Mất kỹ năng | Tự làm bản nháp, dùng AI phản biện |

## Lab (làm được không cần code)
1. Chọn 3 việc lặp lại trong tuần của bạn. Với mỗi việc, trả lời bốn câu hỏi "nên giao hay không" và quyết định giao/giữ/một phần.
2. Viết một prompt đầy đủ 5 phần cho một việc thật; chạy 3 lượt tinh chỉnh; ghi lại khác biệt giữa bản đầu và bản cuối.
3. Lấy một câu trả lời AI có chứa 3 sự kiện hoặc con số. Kiểm chứng từng cái theo quy trình 5 bước; ghi cái nào đúng, sai, không kiểm chứng được.
4. Soạn "quy tắc cá nhân khi dùng AI" dài một trang: dữ liệu không dán, công cụ được dùng, khi nào cần người duyệt.
5. Đo thời gian: làm một việc có và không có AI (hoặc ước lượng thật thà); tính thời gian tiết kiệm sau khi đã trừ thời gian kiểm tra.

Tiêu chí đạt: có bảng quyết định giao/giữ, prompt 5 phần, nhật ký kiểm chứng có ít nhất một lỗi được phát hiện (nếu không có, hãy thử thêm vì thường là bạn chưa kiểm tra đủ kỹ), quy tắc cá nhân.

## Tự kiểm tra
- [ ] Nêu được 4 câu hỏi để quyết định giao việc cho AI
- [ ] Viết được prompt 5 phần cho việc thật
- [ ] Biết 5 bước kiểm chứng và loại dữ liệu không được dán
