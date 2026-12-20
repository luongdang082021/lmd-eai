---
title: Prompt cho người mới - công thức, ví dụ, vòng cải tiến
week: 0
session: Nền tảng
official: no
---
## Mục tiêu học tập
- Viết prompt đủ 5 phần: vai trò, nhiệm vụ, bối cảnh, định dạng, ràng buộc.
- Biết 5 kỹ thuật nền tảng (tách dữ liệu, ví dụ mẫu, định dạng đầu ra, cho phép "không biết", suy luận từng bước).
- Cải thiện prompt theo vòng **đo → sửa → đo**, không theo cảm tính.

Bài này là bản nhập môn. Kỹ thuật đầy đủ, bộ đánh giá prompt và quản lý phiên bản nằm ở bài **Prompt engineering** (Tuần 1).

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **Prompt**: Đoạn chữ bạn gửi cho model.
- **System prompt**: Chỉ dẫn nền về vai trò và quy tắc, được đặt trước câu hỏi của người dùng.
- **Few-shot**: Đưa vài ví dụ mẫu ngay trong prompt để model làm theo.
- **Chain-of-thought**: Yêu cầu model nêu từng bước suy nghĩ trước khi kết luận.
- **Bộ ca thử**: Danh sách câu hỏi mẫu để thử prompt nhiều lần, đo xem prompt mới có thật sự tốt hơn không.

## Mô hình tư duy
Hãy coi mô hình như **một đồng nghiệp rất giỏi, đọc rất nhanh, nhưng không biết gì về công ty bạn và không thể hỏi lại**. Mọi thứ nó cần để làm đúng phải có trong prompt. Prompt mơ hồ không "sáng tạo ra điều bạn muốn" mà sinh ra điều **có xác suất cao nhất**, thường là câu trả lời chung chung.

## Công thức 5 phần
| Phần | Câu hỏi | Ví dụ |
|---|---|---|
| Vai trò | Mô hình đóng vai ai, phục vụ ai? | "Bạn là kỹ sư DevOps hướng dẫn thực tập sinh" |
| Nhiệm vụ | Cần làm chính xác việc gì? | "Giải thích nguyên nhân của log lỗi sau và đề xuất cách sửa" |
| Bối cảnh | Dữ liệu và hoàn cảnh cần biết | log lỗi, phiên bản hệ thống, đối tượng đọc |
| Định dạng | Kết quả trông thế nào? | "3 gạch đầu dòng, mỗi dòng dưới 20 từ", "JSON theo schema này" |
| Ràng buộc | Không được làm gì, xử lý thiếu thông tin ra sao? | "Không đoán; thiếu dữ liệu thì ghi 'CẦN XÁC NHẬN'" |

Yếu:
```text
Viết về Docker.
```
Tốt:
```text
Bạn là kỹ sư DevOps hướng dẫn người mới chưa biết gì về container.
Giải thích Docker trong tối đa 5 gạch đầu dòng, mỗi dòng dưới 20 từ, kèm 1 lệnh ví dụ.
Dùng ví dụ về ứng dụng web. Không dùng thuật ngữ nếu chưa giải thích.
```

## Năm kỹ thuật nền tảng
**1. Tách dữ liệu khỏi chỉ dẫn.** Dùng thẻ hoặc dấu phân cách để mô hình biết đâu là dữ liệu cần xử lý. Đây cũng là bước đầu chống prompt injection.
```text
Tóm tắt biên bản trong thẻ <notes>. Chỉ dùng nội dung trong thẻ.
<notes>
An: deploy staging trước thứ Sáu. Bình: đồng ý, tôi lo CI.
</notes>
```

**2. Few-shot: cho ví dụ mẫu.** Ví dụ truyền đạt định dạng và ranh giới nhãn tốt hơn hàng đoạn mô tả. Chọn ví dụ **đa dạng, gồm cả ca khó**, và giữ cùng định dạng.
```text
Phân loại cảm xúc: Tích cực / Tiêu cực / Trung tính.
"Đồ ăn ngon tuyệt" -> Tích cực
"Phục vụ chậm quá" -> Tiêu cực
"Quán mở cửa lúc 7 giờ" -> Trung tính
"Giao hàng nhanh, gói cẩn thận" ->
```

**3. Chỉ định định dạng đầu ra.** Muốn máy đọc: yêu cầu JSON theo schema (và dùng Structured Outputs, Tuần 1-2). Muốn người đọc: nêu độ dài, cấu trúc.

**4. Cho phép "không biết".** "Nếu thông tin không có trong tài liệu, trả lời đúng cụm *Không có thông tin*." Thiếu dòng này, mô hình có xu hướng lấp chỗ trống bằng điều nghe hợp lý.

**5. Yêu cầu suy luận khi bài toán nhiều bước.** Với mô hình thường, thêm "Hãy suy luận từng bước rồi nêu kết luận" thường giúp bài toán logic và số học. Với mô hình suy luận chuyên dụng, nó đã tự suy nghĩ nội bộ nên không cần ép thêm. Khi chỉ cần kết quả, hãy yêu cầu **trả lời cuối cùng ở một trường riêng** để dễ xử lý.

## Hiểu lầm hay gặp
- **"Viết hoa và nhấn mạnh càng nhiều càng được."** Nhiều chỉ dẫn "TUYỆT ĐỐI KHÔNG" lẫn lộn làm mô hình rối; ưu tiên ít luật, rõ, có lý do.
- **"Nói điều không được làm."** Chỉ dẫn phủ định ("đừng nhắc đến X") đôi khi làm X xuất hiện; hãy nói điều **cần làm** thay vào đó.
- **"Prompt dài luôn tốt hơn."** Dài mà mâu thuẫn thì tệ hơn ngắn mà rõ.
- **"Nó hiểu ý mình."** Nó hiểu điều bạn **viết**, không phải điều bạn **nghĩ**.

## Vòng cải tiến prompt
1. Viết phiên bản đầu và **ghi lại mục tiêu đo được** ("trả JSON hợp lệ", "phân loại đúng ≥ 90% trên 30 ví dụ").
2. Chạy trên **10-30 đầu vào đa dạng**, gồm ca khó và ca biên, không chỉ ví dụ đẹp.
3. Đọc các ca **sai**, tìm quy luật (do thiếu thông tin? nhãn mơ hồ? định dạng?).
4. Sửa **một thứ mỗi lần** và chạy lại **cùng tập đó**; so sánh số liệu, kiểm tra không có ca đang đúng thành sai (hồi quy).
5. Lưu phiên bản tốt nhất kèm số liệu.

`lab_prompt_eval.py` cho bạn khung làm đúng điều này (tuần 1 sẽ đi sâu).

## Sai lầm thực tế
- Chỉ thử vài ví dụ "đẹp" rồi kết luận prompt tốt.
- Sửa nhiều thứ cùng lúc nên không biết thay đổi nào có tác dụng.
- Dán dữ liệu bí mật vào prompt khi dùng dịch vụ chưa được phê duyệt.
- Để dữ liệu người dùng lẫn trong chỉ dẫn mà không phân cách.

## Lab
Chọn một việc thật của bạn (tóm tắt email, giải thích log, phân loại yêu cầu). Viết (a) prompt một dòng và (b) prompt đủ 5 phần. Chuẩn bị 10 đầu vào (3 ca khó). Chấm cả hai theo tiêu chí bạn tự đặt trước (ví dụ: đúng nhãn, đúng định dạng, đủ ý), ghi bảng so sánh và 2 nhận xét về chỗ sai.

Tiêu chí đạt: có tiêu chí chấm viết trước khi chạy; có bảng kết quả hai phiên bản; có ít nhất 1 ca bạn sửa prompt để khắc phục và đã chạy lại toàn bộ tập.

## Câu hỏi phỏng vấn
- *"Làm sao biết một prompt mới tốt hơn cũ?"* So sánh trên cùng bộ dữ liệu đánh giá có nhãn, theo các chỉ số định trước, kiểm tra hồi quy trên ca đã đúng, và có ý nghĩa thống kê hợp lý khi tập mẫu đủ lớn.
- *"Few-shot giúp gì?"* Truyền đạt định dạng, ranh giới nhãn và phong cách; đặc biệt hữu ích khi mô tả bằng lời khó chính xác.

## Tự kiểm tra
- [ ] Viết được prompt đủ 5 phần cho một việc thật
- [ ] Giải thích được vì sao phải tách dữ liệu khỏi chỉ dẫn
- [ ] Nêu được quy trình đo-sửa-đo thay vì sửa theo cảm tính
