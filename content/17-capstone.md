---
title: Dự án tổng hợp - Trợ lý tài liệu (trích xuất + hỏi đáp RAG)
week: 5
session: Dự án cuối
official: no
---
## Mục tiêu học tập
Hoàn thành một dự án end-to-end **có thể đưa vào portfolio và kể trong phỏng vấn**, vận dụng: đầu ra có cấu trúc, RAG, đánh giá, an toàn, vận hành, và (tùy chọn) agent.

Bài toán: **Trợ lý tài liệu** nhận tài liệu (PDF văn bản hoặc ảnh scan: hóa đơn, hợp đồng, chính sách), (1) **trích xuất trường quan trọng** thành JSON hợp lệ, (2) cho phép **hỏi đáp có trích dẫn** về kho tài liệu, (3) có **bộ đánh giá** và **giám sát**.

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **Capstone**: Dự án tổng hợp cuối khóa.
- **RAG**: Tìm tài liệu liên quan rồi đưa cho model đọc trước khi trả lời.
- **Bộ đánh giá (eval set)**: Danh sách câu hỏi mẫu để đo chất lượng hệ thống.

## Bối cảnh thực tế
Đây là dạng dự án doanh nghiệp rất phổ biến (xử lý chứng từ, hỏi đáp chính sách). Điểm khó thật không nằm ở "gọi model" mà ở: chất lượng OCR, định dạng đa dạng, độ chính xác của số liệu, từ chối khi thiếu bằng chứng, quyền truy cập, và chứng minh bằng số liệu rằng hệ thống đủ tốt.

## Phạm vi và yêu cầu
**Bắt buộc**
- Nạp tài liệu: PDF văn bản (và ảnh scan nếu có OCR/model thị giác); lưu metadata (`doc_id`, trang, phiên bản).
- **Trích xuất**: schema Pydantic cho 5-8 trường (ví dụ: số chứng từ, ngày, bên bán, tổng tiền, thuế); dùng `structured_extract.extract` (validate → sửa có giới hạn); chuẩn hóa ngày/tiền; trường không chắc → `null` + cờ cần duyệt (không đoán).
- **Hỏi đáp RAG**: chia đoạn theo cấu trúc, hybrid hoặc ít nhất vector + ngưỡng; câu trả lời **có trích dẫn**, **từ chối** khi thiếu bằng chứng; kiểm tra sau sinh (`lab_rag_eval`).
- **Đánh giá**: golden set ≥ 30 ca trích xuất (kèm đáp án) và ≥ 30 câu hỏi (≥ 5 ngoài phạm vi, ≥ 3 đối kháng); báo cáo chính xác từng trường, hit@k/MRR, tỷ lệ từ chối đúng, kèm khoảng tin cậy.
- **An toàn**: khóa API không trong repo; tài liệu coi là dữ liệu không tin cậy; PII được ẩn trong nhật ký; quyền truy cập theo người dùng (bộ lọc áp ở tầng dịch vụ).
- **Vận hành**: timeout/retry/giới hạn; ước lượng chi phí mỗi tài liệu và mỗi câu hỏi (`lab_cost_estimator`); nhật ký có cấu trúc.
- **Kiểm thử**: test không cần mạng (mô hình giả), chạy trong CI.
**Mở rộng (chọn một)**: giao diện web đơn giản; agent chọn giữa "trích xuất" và "hỏi đáp"; xếp hạng lại; dashboard giám sát; so sánh API với Llama cục bộ.

## Kiến trúc gợi ý
```
Tải lên → [OCR/đọc PDF] → làm sạch → ┬→ trích xuất (LLM + schema + validate) → JSON + cờ duyệt
                                       └→ chia đoạn → embedding → chỉ mục (kèm metadata, quyền)
Câu hỏi → (viết lại) → truy xuất (lọc quyền, hybrid) → (rerank) → prompt có nhãn nguồn → sinh
        → kiểm tra (trích dẫn, số liệu, bám nguồn) → trả lời kèm nguồn / từ chối
Mọi bước → trace (phiên bản prompt/model/chỉ mục, token, độ trễ, chi phí)
```
Giữ mỗi khối là một **hàm/module có test riêng**; gom lời gọi LLM vào một chỗ (cổng, như `lab_llm_gateway.py`).

## Lộ trình 5 buổi
1. **Khung và dữ liệu** (nửa ngày): chọn loại tài liệu; thu 20-40 mẫu (ẩn danh/tự tạo); viết golden set bước đầu; baseline không-LLM (regex) cho trích xuất để có mốc so sánh.
2. **Trích xuất**: schema, prompt, validate-sửa; đo từng trường; xem ca sai; cải tiến.
3. **RAG**: chia đoạn, chỉ mục, truy xuất; đo hit@k/MRR; thêm hybrid nếu cần.
4. **Sinh, kiểm tra, an toàn**: trích dẫn, từ chối, kiểm tra sau sinh, ca đối kháng, ẩn PII.
5. **Vận hành và báo cáo**: giới hạn/retry, chi phí, nhật ký, CI, README, báo cáo đánh giá, bản trình bày 5 phút.

## Tiêu chí chấm (100 điểm)
| Hạng mục | Điểm | Đạt khi |
|---|---|---|
| Trích xuất chính xác và an toàn | 20 | Báo cáo chính xác từng trường; `null` thay vì đoán; so baseline |
| RAG và trích dẫn | 20 | Có từ chối đúng; kiểm tra sau sinh; hit@k được đo |
| Đánh giá | 20 | Golden set có ca ngoài phạm vi/đối kháng; khoảng tin cậy; danh sách lỗi và nguyên nhân |
| An toàn và quyền riêng tư | 15 | Không lộ bí mật; prompt injection bị chặn bằng test; PII được ẩn; quyền theo người dùng |
| Vận hành | 10 | Timeout/retry/giới hạn; chi phí ước lượng; nhật ký |
| Chất lượng mã và kiểm thử | 10 | Test chạy trong CI không cần mạng; ruff sạch |
| Tài liệu và trình bày | 5 | README, kiến trúc, đánh đổi, hạn chế đã biết |

## Sai lầm thường gặp
- Bắt đầu bằng giao diện đẹp, không có đo lường.
- Golden set toàn ca dễ do tự soạn; không có ca scan chất lượng thấp, ngày nhiều định dạng, số có dấu phân cách khác nhau.
- Tin trường trích xuất mà không kiểm tra chéo (tổng = tiền hàng + thuế?). Thêm **kiểm tra nghiệp vụ** có thể bắt được nhiều lỗi.
- Không ghi hạn chế đã biết: tài liệu trung thực về điều hệ thống **chưa** làm được là dấu hiệu chuyên nghiệp.
- Đưa dữ liệu thật nhạy cảm vào repo công khai.

## Câu hỏi để kể trong phỏng vấn
- Điều gì làm độ chính xác trích xuất thay đổi nhiều nhất? Bạn biết bằng cách nào?
- Một ca hệ thống sai và bạn đã sửa thế nào (nguyên nhân gốc)?
- Bạn quyết định từ chối khi nào, và đo ngưỡng ra sao?
- Chi phí/độ trễ của mỗi tài liệu, và bạn sẽ giảm thế nào khi tăng gấp 100 lần?

## Tự kiểm tra
- [ ] Có báo cáo đánh giá với n, khoảng tin cậy, danh sách lỗi
- [ ] Có test cho từ chối và prompt injection
- [ ] Nêu được 3 hạn chế đã biết và kế hoạch xử lý
