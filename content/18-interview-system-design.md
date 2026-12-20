---
title: Phỏng vấn thiết kế hệ thống AI - khung trả lời và 4 đề mẫu
week: 5
session: Chuẩn bị phỏng vấn
official: no
---
## Mục tiêu học tập
- Có **khung 7 bước** để trả lời câu hỏi thiết kế hệ thống LLM/RAG trong 30-45 phút.
- Nêu đánh đổi bằng **con số ước lượng**, không chỉ danh từ công nghệ.
- Luyện 4 đề điển hình và biết người phỏng vấn đang chấm điều gì.

Công cụ ước lượng: [lab_cost_estimator.py](examples/lab_cost_estimator.py), [lab_model_sizing.py](examples/lab_model_sizing.py), [lab_llm_gateway.py](examples/lab_llm_gateway.py).

## Người phỏng vấn chấm gì
1. **Làm rõ yêu cầu** trước khi thiết kế (người dùng, quy mô, độ chính xác chấp nhận, ràng buộc dữ liệu).
2. **Tư duy đo lường**: bạn biết hệ thống tốt hay không bằng cách nào.
3. **Đánh đổi có lập luận** (chất lượng/chi phí/độ trễ/rủi ro).
4. **Xử lý lỗi và an toàn** như yêu cầu hạng nhất.
5. **Thực dụng**: bắt đầu đơn giản, thêm phức tạp khi có lý do.

## Khung 7 bước
1. **Làm rõ**: mục tiêu, người dùng, lưu lượng (yêu cầu/ngày, đỉnh), độ trễ mục tiêu, dữ liệu (kích thước, nhạy cảm, ngôn ngữ), mức chấp nhận sai, ngân sách.
2. **Định nghĩa thành công**: metric chính và phụ (chính xác, tỷ lệ từ chối đúng, p95, chi phí/yêu cầu), cách thu thập golden set.
3. **Phương án cơ bản**: mức tự chủ thấp nhất đủ dùng (một lời gọi → RAG → agent).
4. **Kiến trúc**: vẽ luồng lập chỉ mục và luồng phục vụ; chọn thành phần và nêu **vì sao**.
5. **Ước lượng**: token, chi phí, độ trễ, lưu trữ (làm phép tính, nêu giả định).
6. **Rủi ro và vận hành**: lỗi/retry/fallback, bảo mật/quyền riêng tư, prompt injection, quan sát, triển khai dần, cập nhật dữ liệu.
7. **Cải tiến sau**: điều bạn sẽ làm khi có thêm thời gian, theo thứ tự ưu tiên có số liệu.

## Phép ước lượng mẫu
- **Chi phí RAG mỗi câu hỏi** ≈ (token prompt hệ thống + k × token đoạn + token câu hỏi) × giá vào + token trả lời × giá ra. Ví dụ giả định: 300 + 4×350 + 50 ≈ 1.750 token vào, 250 token ra. Nhân với giá hiện hành (xem trang giá) và số yêu cầu/ngày. `lab_cost_estimator.py` làm sẵn.
- **Bộ nhớ vector**: N × d × 4 byte. 1 triệu × 1536 × 4 ≈ 6 GB; giảm còn 512 chiều ≈ 2 GB.
- **Độ trễ**: embedding truy vấn (~vài chục ms) + tìm kiếm (~vài chục ms) + rerank (tùy) + sinh (thường áp đảo; tỷ lệ với token ra) → stream để cải thiện cảm nhận.
- **Model cục bộ**: bộ nhớ = trọng số + KV cache × số hội thoại đồng thời (`lab_model_sizing.py`).
Con số chính xác ít quan trọng hơn việc bạn **nêu giả định và biết đòn bẩy nào lớn nhất**.

## Đề 1: Chatbot hỏi đáp chính sách nội bộ (5.000 nhân viên)
- **Làm rõ**: tài liệu nào, cập nhật bao lâu, ai được xem gì, sai thì hậu quả gì (tư vấn lương/pháp lý nhạy hơn).
- **Thiết kế**: lập chỉ mục theo cấu trúc, metadata quyền/phiên bản/ngày hiệu lực; truy xuất hybrid + lọc quyền; prompt có trích dẫn và từ chối; kiểm tra sau sinh; kênh chuyển người.
- **Đánh đổi nên nêu**: chunk nhỏ vs ngữ cảnh; rerank thêm độ trễ; cache theo câu hỏi chuẩn hóa.
- **Rủi ro**: tài liệu cũ/mâu thuẫn; rò quyền; bịa; prompt injection trong tài liệu.
- **Đo**: hit@k, tỷ lệ từ chối đúng, faithfulness mẫu, thumbs-down, độ phủ câu hỏi.

## Đề 2: Trích xuất dữ liệu từ hóa đơn/hợp đồng scan (10.000 tài liệu/ngày)
- **Làm rõ**: định dạng, ngôn ngữ, chất lượng ảnh, độ chính xác cần (tài chính: rất cao), có người duyệt không.
- **Thiết kế**: OCR/thị giác → trích xuất theo schema → **kiểm tra nghiệp vụ** (tổng = thành phần, ngày hợp lệ, mã số thuế đúng định dạng) → **độ tin cậy** → chia luồng: tự động / chuyển người duyệt.
- **Đánh đổi**: model rẻ cho tài liệu dễ, model mạnh cho khó (định tuyến); Batch cho việc không gấp; chi phí/tài liệu.
- **Rủi ro**: lỗi số âm thầm; tài liệu prompt injection; PII; lỗi OCR dấu tiếng Việt.
- **Đo**: chính xác từng trường, tỷ lệ tự động hóa an toàn, thời gian duyệt, chi phí/tài liệu.

## Đề 3: Trợ lý hỗ trợ khách hàng có thể thao tác (hoàn tiền, đổi địa chỉ)
- **Làm rõ**: hành động nào được tự động, hạn mức, xác thực khách hàng.
- **Thiết kế**: workflow định tuyến → công cụ hẹp (tra cứu đơn: chỉ đọc; hoàn tiền: cần xác nhận/hạn mức); chính sách ở code; xác nhận người cho hành động rủi ro; nhật ký kiểm toán; giới hạn bước/chi phí.
- **Rủi ro**: prompt injection qua nội dung khách gửi; thao tác sai đơn; lạm dụng.
- **Đo**: tỷ lệ giải quyết, tỷ lệ chuyển người, vi phạm chính sách = 0 trên bộ đối kháng, chi phí/ticket.

## Đề 4: Tìm kiếm ngữ nghĩa cho 50 triệu sản phẩm
- **Làm rõ**: độ trễ (p95 < ?), cập nhật theo thời gian thực, đa ngôn ngữ, lọc theo thuộc tính.
- **Thiết kế**: embedding (rút gọn chiều), chỉ mục ANN phân mảnh, lọc thuộc tính, hybrid với từ khóa, rerank trên top nhỏ; lập chỉ mục tăng dần; phiên bản embedding để đổi model.
- **Ước lượng**: 50e6 × 512 × 1 byte (lượng tử hóa) ≈ 25 GB; so với float32 ≈ 100 GB: nêu lựa chọn.
- **Đánh đổi**: recall ANN vs tốc độ (đo như `lab_vector_index.py`); chi phí lập chỉ mục lại.
- **Đo**: nDCG trên truy vấn có nhãn, tỷ lệ nhấp, độ trễ, recall của chỉ mục so với chính xác.

## Lỗi hay mắc khi trả lời
- Nhảy vào công nghệ ("dùng Pinecone + LangChain") trước khi làm rõ yêu cầu.
- Không nói cách **đo** thành công.
- Bỏ qua vận hành, bảo mật, chi phí.
- Thiết kế quá phức tạp (đa agent) không cần thiết.
- Không nêu giả định hay đánh đổi; trả lời như thể chỉ có một cách đúng.

## Lab
1. Chọn 2 trong 4 đề; viết **một trang** theo khung 7 bước, gồm ít nhất 3 phép ước lượng.
2. Dùng `lab_cost_estimator.py` để tính chi phí/tháng cho Đề 1 ở 3 mức lưu lượng; nêu đòn bẩy giảm chi phí lớn nhất.
3. Trình bày thành tiếng 10 phút cho một người (hoặc ghi âm) và nhờ họ hỏi 3 câu phản biện; ghi lại điểm chưa trả lời được.

Tiêu chí đạt: có làm rõ yêu cầu, metric, ước lượng có giả định, rủi ro và cách giảm thiểu.

## Tự kiểm tra
- [ ] Thuộc khung 7 bước và áp dụng được cho đề mới
- [ ] Làm được ước lượng chi phí và bộ nhớ trong 2 phút
- [ ] Với mỗi đề, nêu được 3 rủi ro và cách đo
