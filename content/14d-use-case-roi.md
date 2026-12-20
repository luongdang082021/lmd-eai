---
title: Áp dụng AI vào công việc thật - chọn use case, ước lượng ROI, thí điểm và triển khai trong tổ chức
week: 5
session: Mở rộng - tự biên soạn
official: no
---
## Mục tiêu học tập
- **Chọn đúng use case**: giá trị cao, rủi ro vừa phải, đo được, khả thi.
- Biết các use case điển hình theo **vai trò** (nhân sự, vận hành/logistics, tài chính, chăm sóc khách hàng, marketing, kỹ thuật, quản lý) và cách áp dụng mô hình phù hợp.
- **Ước lượng ROI** với giả định rõ ràng và phân tích độ nhạy.
- Thiết kế **thí điểm** có tiêu chí thành công trước khi mở rộng.
- Quản lý **thay đổi trong tổ chức**: đào tạo, quy tắc, niềm tin, đo mức dùng.

Mã: [lab_roi.py](examples/lab_roi.py), [lab_cost_estimator.py](examples/lab_cost_estimator.py). Bài này tổng hợp toàn khóa thành quy trình áp dụng.

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **Use case**: Một tình huống công việc cụ thể dùng AI.
- **ROI**: Return on Investment: tiền thu về so với tiền bỏ ra.
- **Payback (hoàn vốn)**: Số tháng để lợi ích bù lại chi phí đầu tư.
- **Pilot (thí điểm)**: Chạy thử quy mô nhỏ trước khi mở rộng.
- **Adoption**: Tỷ lệ người thật sự dùng công cụ.

## Bối cảnh thực tế
Phần lớn dự án AI thất bại không vì công nghệ mà vì: chọn việc không đáng làm, không định nghĩa thế nào là thành công, đánh giá quá lạc quan về thời gian tiết kiệm, bỏ qua chi phí kiểm tra và duy trì, hoặc người dùng không tin/không dùng. Kỹ năng "biến AI thành giá trị" là sự kết hợp giữa hiểu nghiệp vụ, đo lường và quản lý thay đổi.

## Mô hình tư duy: từ vấn đề đến giá trị
1. **Vấn đề** (đau ở đâu, ai đau, bao nhiêu) → 2. **Quy trình hiện tại** (bước, thời gian, lỗi) → 3. **Điểm AI có thể giúp** (bước nào) → 4. **Giải pháp tối thiểu** (mức tự chủ thấp nhất đủ dùng) → 5. **Đo trước/sau** → 6. **Mở rộng hoặc dừng**.
Đừng bắt đầu từ "chúng ta nên dùng AI ở đâu?" mà từ "việc nào đang tốn thời gian/gây lỗi nhất, và AI giúp được thế nào?".

## Bộ lọc chọn use case
| Tiêu chí | Câu hỏi | Điểm tốt |
|---|---|---|
| Giá trị | Khối lượng × thời gian/lỗi × chi phí giờ là bao nhiêu? | Lớn, đo được |
| Tần suất | Việc xảy ra thường xuyên? | Hằng ngày/tuần |
| Khả năng kiểm chứng | Kết quả kiểm tra nhanh hơn tự làm? | Có |
| Chi phí sai | Hậu quả nếu sai? | Thấp hoặc có người duyệt |
| Dữ liệu | Có dữ liệu sạch, được phép dùng? | Có |
| Chuẩn hóa | Quy trình ổn định, định nghĩa rõ? | Có |
| Sự chấp nhận | Người dùng có muốn không? | Có |
Chấm 1-5 mỗi tiêu chí, ưu tiên các việc **giá trị cao + chi phí sai thấp + kiểm chứng dễ**. Tránh bắt đầu bằng việc rủi ro cao, ra quyết định tự động về con người, hoặc cần độ chính xác tuyệt đối không có người duyệt.

## Use case điển hình theo vai trò
| Vai trò | Use case | Cách làm gợi ý | Lưu ý rủi ro |
|---|---|---|---|
| **Nhân sự** | Soạn mô tả công việc, sàng lọc CV hỗ trợ, trả lời chính sách nhân sự, tài liệu onboarding | Trợ lý + RAG trên chính sách; trích xuất CV theo schema | **Công bằng/thiên lệch** (quyết định tuyển dụng), dữ liệu cá nhân; con người quyết định |
| **Vận hành/Logistics** | Phân loại nguyên nhân trễ từ log (Assignment 06), tóm tắt ca trực, tra cứu quy trình/ SOP | Phân loại có baseline + RAG tài liệu kỹ thuật | Độ chính xác nhãn, an toàn; không tự thực thi |
| **Tài chính/Kế toán** | Trích xuất hóa đơn/chứng từ, đối chiếu, giải thích chênh lệch, soạn báo cáo | OCR/VLM + schema + kiểm tra nghiệp vụ | Sai số liệu; kiểm tra chéo; nhật ký kiểm toán |
| **Chăm sóc khách hàng** | Soạn trả lời gợi ý, phân loại ticket, trả lời FAQ có trích dẫn, tóm tắt cuộc gọi | RAG + quy tắc từ chối + chuyển người | Bịa chính sách, lộ dữ liệu, giọng điệu |
| **Marketing/Nội dung** | Ý tưởng, nháp, biến thể quảng cáo, dịch, tóm tắt nghiên cứu | Chatbot + hướng dẫn thương hiệu | Bản quyền, sự thật, nhãn nội dung AI |
| **Kỹ thuật/IT** | Trợ lý mã, phân tích log, runbook, tóm tắt sự cố | Trợ lý lập trình, RAG trên tài liệu nội bộ | Bí mật, lỗ hổng, kiểm tra kỹ diff |
| **Pháp chế/Tuân thủ** | Tóm tắt hợp đồng, tìm điều khoản, so sánh bản | RAG + trích dẫn bắt buộc | Không thay thế tư vấn pháp lý; người duyệt chuyên môn |
| **Quản lý/Điều hành** | Tóm tắt báo cáo, chuẩn bị họp, phân tích số liệu, soạn truyền thông | Chatbot + công cụ phân tích | Kiểm chứng số; bảo mật thông tin |
| **Giáo dục/Đào tạo** | Tạo bài tập, giải thích, phản hồi, gia sư | Chatbot hướng dẫn kiểu hỏi-gợi mở | Học thật vs. chép; đo kết quả học |
| **Cá nhân/Đời sống** | Học ngoại ngữ, soạn thư, lập kế hoạch, tổng hợp thông tin, hỗ trợ viết CV | Chatbot + kiểm chứng | Quyền riêng tư, nguồn tin, y tế/pháp lý/tài chính: tìm chuyên gia |

## Chọn kỹ thuật theo bản chất việc
| Bản chất | Kỹ thuật phù hợp | Bài tham chiếu |
|---|---|---|
| Soạn/viết lại/tóm tắt | Prompt tốt, người duyệt | 00h, 02b |
| Trả lời dựa trên tài liệu riêng | RAG + trích dẫn + từ chối | 12, 13 |
| Trích xuất trường từ văn bản/ảnh | Schema + validate + kiểm tra nghiệp vụ | 02, 08b |
| Phân loại nhãn cố định | Baseline + LLM/mô hình nhỏ + đánh giá | 06, 00k |
| Nhiều bước, dùng công cụ | Workflow cố định trước, agent khi cần | 03, 15 |
| Tính toán/số liệu chính xác | Công cụ/mã, không để LLM tự tính | 03 |
| Dữ liệu bảng, dự báo | ML cổ điển | 00k |

## Ước lượng ROI
`lab_roi.py` đưa ra khung đơn giản:
```python
from lab_roi import BASE, monthly_benefit, monthly_cost, payback_months, sensitivity

print(monthly_benefit(BASE), monthly_cost(BASE), payback_months(BASE))
print(sensitivity(BASE, "adoption"))        # nếu chỉ một nửa số việc thực sự dùng AI thì sao?
```
Công thức: **lợi ích/tháng** = (số việc dùng AI × (phút trước − phút sau) − số ca sai × thời gian làm lại)/60 × chi phí giờ; **chi phí/tháng** = chi phí gọi model/hạ tầng + duy trì. **Thời gian hoàn vốn** = chi phí xây dựng/(lợi ích − chi phí hằng tháng).
Với số liệu mẫu (giả định): lợi ích khoảng 1.195/tháng, chi phí khoảng 442, hoàn vốn khoảng 8 tháng; nếu **mức chấp nhận chỉ bằng một nửa** thì hoàn vốn kéo dài khoảng 34 tháng. Bài học: **mức chấp nhận và thời gian kiểm tra** thường quyết định ROI nhiều hơn giá model.
Những chi phí hay bị bỏ sót: **thời gian người kiểm tra/sửa**, xây dựng bộ đánh giá, duy trì (cập nhật dữ liệu, prompt, model), đào tạo, bảo mật/pháp chế, hỗ trợ người dùng, chi phí khi sai (ca rủi ro), và **chi phí cơ hội** của đội kỹ thuật.
Lợi ích **không chỉ là giờ công**: chất lượng, tốc độ phản hồi, trải nghiệm khách hàng, giảm rủi ro, năng lực mới (làm được việc trước đây không làm). Nhưng chỉ tính thứ bạn **đo được**; lợi ích mềm nên ghi riêng, không trộn vào số tài chính.
**Cách tránh lạc quan quá mức**: dùng số đo thật từ thí điểm; khoảng giá trị (thấp/trung bình/cao) thay vì một con số; kiểm tra "nếu tệ nhất thì sao?"; để người ngoài dự án phản biện giả định.

## Thí điểm: kế hoạch 4-8 tuần
1. **Tuần 0 - Định nghĩa**: vấn đề, quy trình hiện tại, **chỉ số thành công và ngưỡng** (ví dụ giảm 40% thời gian xử lý, độ chính xác ≥ 95% trên bộ đánh giá, mức chấp nhận ≥ 60%), phạm vi nhỏ, người dùng thí điểm, **điều kiện dừng**.
2. **Đo cơ sở**: thời gian, lỗi hiện tại (bạn cần số trước để so sau).
3. **Xây bộ đánh giá** (30-100 ca thật) và baseline đơn giản.
4. **Xây giải pháp tối thiểu** với người duyệt trong vòng lặp.
5. **Chạy thí điểm**: ghi nhật ký, thu phản hồi, xem ca sai hằng tuần, cập nhật bộ đánh giá.
6. **Quyết định**: so với ngưỡng; mở rộng, điều chỉnh hoặc dừng. **Dừng cũng là kết quả tốt** nếu bạn đã học rẻ.
Đo song song: chất lượng (đánh giá), hiệu quả (thời gian), chấp nhận (mức dùng, độ hài lòng), an toàn (sự cố), chi phí thật.

## Quản lý thay đổi trong tổ chức
- **Người dùng không dùng thứ họ không tin**: cho họ thấy giới hạn trung thực, cách kiểm chứng, và quyền sửa/từ chối.
- **Đào tạo theo vai trò**: kỹ năng prompt, kiểm chứng, dữ liệu không được dán, khi nào cần người duyệt (bài 00l); hiểu biết AI là kỹ năng nền cho mọi vị trí.
- **Quy tắc rõ ràng**: công cụ được duyệt, dữ liệu cấm, nhãn nội dung AI, ai chịu trách nhiệm (bài 14b).
- **Người dẫn dắt (champion)** trong mỗi đội chia sẻ cách làm hiệu quả; thư viện prompt/quy trình đã kiểm chứng.
- **Minh bạch về tác động đến công việc**: tập trung vào bỏ việc lặp lại, nâng kỹ năng; trao đổi thẳng thắn về thay đổi vai trò.
- **Đo mức dùng và kết quả**, không chỉ số tài khoản đã cấp.
- **Vòng phản hồi** nhanh để sửa các điểm đau.

## Những dấu hiệu dự án sẽ thất bại
- Không ai nêu được chỉ số thành công bằng số.
- Chưa từng thử với dữ liệu thật, chỉ xem demo.
- Mục tiêu "tự động hóa hoàn toàn" cho việc có hậu quả lớn.
- Không có chủ sở hữu nghiệp vụ, chỉ có đội kỹ thuật.
- Không có bộ đánh giá, không có kế hoạch giám sát.
- Bỏ qua pháp lý/bảo mật đến phút chót.
- Người dùng cuối không được tham gia.

## Sai lầm thực tế
| Sai lầm | Hậu quả |
|---|---|
| Bắt đầu từ công nghệ thay vì vấn đề | Giải pháp tìm vấn đề |
| Ước lượng ROI không tính thời gian kiểm tra | Lợi ích ảo |
| Chọn use case rủi ro cao làm dự án đầu tiên | Thất bại gây mất niềm tin |
| Không đo cơ sở trước | Không chứng minh được cải thiện |
| Quá nhiều dự án dàn trải | Không dự án nào đủ sâu |
| Bỏ qua đào tạo và quản lý thay đổi | Không ai dùng |
| Mở rộng quy mô khi chưa có đánh giá | Chất lượng tụt khi đa dạng dữ liệu tăng |
| Coi thí điểm thành công là xong | Không có duy trì và giám sát |

## Lab
1. Liệt kê 10 việc lặp lại trong công việc hoặc đội của bạn. Chấm điểm theo bộ lọc 7 tiêu chí; chọn 2 việc đứng đầu.
2. Với việc đứng đầu, vẽ **quy trình hiện tại** (bước, thời gian, lỗi) và chỉ ra bước AI giúp được và bước phải giữ người.
3. Sửa `BASE` trong `lab_roi.py` theo số liệu của bạn (ghi rõ nguồn từng con số hoặc "ước lượng"); chạy `sensitivity` cho 3 biến quan trọng nhất; viết kết luận 5 dòng (nếu tệ nhất thì sao?).
4. Viết **kế hoạch thí điểm** một trang: chỉ số thành công và ngưỡng, phạm vi, đo cơ sở, điều kiện dừng, người chịu trách nhiệm, rủi ro pháp lý/bảo mật.
5. Soạn **thông điệp cho đội** (một đoạn) giải thích dự án, giới hạn của AI, quy tắc dữ liệu, cách phản hồi.

Tiêu chí đạt: có bảng chấm điểm use case; ROI có khoảng giá trị và độ nhạy; kế hoạch thí điểm có ngưỡng bằng số và điều kiện dừng.

## Câu hỏi phỏng vấn
- *"Làm sao chọn dự án AI đầu tiên cho một công ty?"* Việc lặp lại, giá trị đo được, kiểm chứng dễ, chi phí sai thấp/có người duyệt, dữ liệu sẵn, người dùng muốn; chạy thí điểm nhỏ với chỉ số và ngưỡng rõ.
- *"Bạn chứng minh ROI thế nào?"* Đo cơ sở, thí điểm với số thật, tính cả thời gian kiểm tra và duy trì, phân tích độ nhạy, báo cáo khoảng giá trị.
- *"Dự án AI thất bại thường vì đâu?"* Không có chỉ số, chọn việc rủi ro, bỏ qua chấp nhận và quản lý thay đổi, thiếu đánh giá và giám sát, pháp lý muộn.

## Tự kiểm tra
- [ ] Chấm điểm và chọn được use case bằng 7 tiêu chí
- [ ] Giải thích vì sao mức chấp nhận ảnh hưởng ROI mạnh
- [ ] Viết được kế hoạch thí điểm có ngưỡng và điều kiện dừng
