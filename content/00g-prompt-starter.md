---
title: Prompt cho người mới - công thức và ví dụ
week: 0
session: Nền tảng
official: no
---
**Mục tiêu:** viết prompt rõ ràng ngay từ đầu. Bài đầy đủ hơn ở Tuần 1.

## Công thức 5 phần
| Phần | Câu hỏi | Ví dụ |
|---|---|---|
| Vai trò | Mô hình đóng vai ai? | "Bạn là kỹ sư DevOps" |
| Nhiệm vụ | Cần làm gì? | "Giải thích lỗi sau" |
| Bối cảnh | Dữ liệu và hoàn cảnh | log lỗi, đối tượng đọc |
| Định dạng | Trả về dạng nào? | "3 gạch đầu dòng", "JSON" |
| Ràng buộc | Không được làm gì? | "Không đoán, thiếu thì ghi CẦN XÁC NHẬN" |

## Ví dụ yếu và tốt
Yếu:
```text
Viết về Docker.
```
Tốt:
```text
Bạn là kỹ sư DevOps. Giải thích Docker cho người mới chưa biết gì.
Tối đa 5 gạch đầu dòng, mỗi dòng dưới 20 từ, kèm 1 ví dụ lệnh.
Không dùng thuật ngữ nếu chưa giải thích.
```

## Tách dữ liệu khỏi chỉ dẫn
```text
Tóm tắt biên bản trong thẻ <notes>. Chỉ dùng nội dung trong thẻ.
<notes>
An: deploy staging trước thứ Sáu. Bình: đồng ý, tôi lo CI.
</notes>
```
Thẻ giúp mô hình biết đâu là dữ liệu, đâu là yêu cầu.

## Few-shot: cho ví dụ mẫu
```text
Phân loại cảm xúc: Tích cực / Tiêu cực / Trung tính.
"Đồ ăn ngon tuyệt" -> Tích cực
"Phục vụ chậm quá" -> Tiêu cực
"Quán mở cửa lúc 7 giờ" -> Trung tính
"Giao hàng nhanh, gói cẩn thận" ->
```

## Yêu cầu giải từng bước
Với bài toán nhiều bước, thêm "Hãy suy luận từng bước rồi nêu đáp án cuối cùng". Kỹ thuật này gọi là chain-of-thought.

## Quy trình cải thiện prompt
1. Viết bản đầu, chạy thử.
2. Xem chỗ sai, nói rõ hơn đúng chỗ đó.
3. Thử với **5-10 đầu vào khác nhau**, không chỉ một ví dụ.
4. Ghi lại phiên bản tốt nhất.

## Bài tập
Chọn một việc của bạn (viết email, giải thích log, tóm tắt tài liệu) và viết prompt đủ 5 phần. So sánh kết quả với prompt một dòng.
