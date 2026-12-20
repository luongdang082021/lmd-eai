---
title: Máy học cơ bản - học từ dữ liệu, overfitting, đo lường
week: 0
session: Nền tảng - tự biên soạn
official: no
---
## Mục tiêu học tập
- Phân biệt **học có giám sát, không giám sát, tăng cường** và biết ví dụ đời thường của mỗi loại.
- Giải thích **tập huấn luyện / kiểm định / kiểm tra** và vì sao phải tách chúng.
- Nhận ra **overfitting** và biết các cách giảm.
- Đọc đúng **accuracy, precision, recall** và biết khi nào accuracy gây hiểu lầm.
- Nối kiến thức này với LLM: LLM là một kiểu mô hình học từ dữ liệu, nên các quy tắc đo lường vẫn đúng.

Mã chạy ngay, không cần API key: [w0_09_overfitting.py](examples/w0_09_overfitting.py).

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **Train / test**: Train là dữ liệu để máy học. Test là dữ liệu giấu đi để chấm điểm xem máy học có tốt không.
- **Overfitting**: Học thuộc lòng dữ liệu cũ nên điểm train cao nhưng gặp dữ liệu mới thì kém.
- **Data leakage**: Đáp án vô tình lọt vào dữ liệu học, làm điểm cao giả tạo.
- **Accuracy / precision / recall / F1**: Bốn cách chấm điểm. Chi tiết ở trong bài.
- **Gradient descent**: Cách máy chỉnh dần các con số của nó theo hướng làm sai số giảm.

## Bối cảnh thực tế
Nhiều người nghĩ AI là "ChatGPT". Thực ra AI là họ rộng hơn nhiều: lọc thư rác, gợi ý phim, dự đoán khách rời bỏ, phát hiện gian lận, nhận diện ảnh đều là **máy học** (machine learning). Hiểu nền tảng này giúp bạn tránh hai sai lầm phổ biến: tin một con số "độ chính xác 95%" mà không hỏi nó đo trên dữ liệu nào, và dùng LLM cho bài toán mà một mô hình nhỏ hoặc vài dòng luật làm tốt hơn, rẻ hơn.

## Mô hình tư duy: học từ ví dụ thay vì viết luật
Lập trình thường: bạn viết **luật**, máy chạy luật trên dữ liệu ra kết quả.
Máy học: bạn đưa **dữ liệu kèm kết quả đúng** (ví dụ), máy **tự tìm luật** (gọi là mô hình), rồi dùng luật đó cho dữ liệu mới.
Ví dụ lọc thư rác: thay vì liệt kê mọi từ đáng ngờ, bạn đưa 100.000 thư đã gắn nhãn "rác/không rác" và để máy tìm ra mẫu.
Điều quan trọng nhất: mô hình chỉ giỏi trong phạm vi **dữ liệu nó đã thấy** và giống dữ liệu mới. Mọi vấn đề thực tế của AI (thiên lệch, ảo giác, sụt chất lượng theo thời gian) đều quay về điểm này.

## Ba kiểu học
| Kiểu | Dữ liệu | Mục tiêu | Ví dụ đời thường |
|---|---|---|---|
| **Có giám sát** | Có nhãn đúng | Dự đoán nhãn/giá trị cho dữ liệu mới | Phân loại email rác, dự đoán giá nhà, chẩn đoán ảnh |
| **Không giám sát** | Không có nhãn | Tìm cấu trúc ẩn | Gom nhóm khách hàng, phát hiện bất thường |
| **Tăng cường** | Không có đáp án sẵn; có phần thưởng sau hành động | Học chiến lược | Chơi cờ, robot, và một bước căn chỉnh LLM theo phản hồi của người (xem bài Huấn luyện) |
LLM được huấn luyện ban đầu bằng một dạng **tự giám sát**: dự đoán từ tiếp theo, nhãn chính là từ có sẵn trong văn bản, nên không cần người gắn nhãn thủ công cho lượng dữ liệu khổng lồ.
Hai bài toán có giám sát chính: **phân loại** (đầu ra là nhãn: rác/không rác) và **hồi quy** (đầu ra là số: giá nhà).

## Quy trình tiêu chuẩn
1. Xác định bài toán và **cách đo thành công** (trước khi đụng tới mô hình).
2. Thu dữ liệu, làm sạch, gắn nhãn.
3. **Chia dữ liệu**: huấn luyện (để học), kiểm định (để chọn cấu hình), kiểm tra (chỉ dùng một lần cuối để báo cáo).
4. Huấn luyện, đánh giá, lặp lại.
5. Triển khai, **giám sát**, huấn luyện lại khi dữ liệu thay đổi.
Quy tắc không được vi phạm: **không bao giờ đánh giá trên dữ liệu đã dùng để huấn luyện**. Nó giống việc ra đề thi đúng bằng đề ôn: điểm cao nhưng không chứng minh gì.

## Overfitting và underfitting
- **Underfitting**: mô hình quá đơn giản, sai cả trên dữ liệu huấn luyện.
- **Overfitting**: mô hình "học thuộc" cả nhiễu của dữ liệu huấn luyện; điểm huấn luyện cao nhưng điểm dữ liệu mới thấp.
Chạy `w0_09_overfitting.py`: thuật toán k-láng giềng với k=1 đạt điểm huấn luyện 1,00 nhưng điểm kiểm tra chỉ khoảng 0,71; tăng k lên cỡ 9-25 thì khoảng cách train/test thu hẹp và điểm kiểm tra tốt hơn; k quá lớn (61) lại kém đi vì mô hình quá đơn giản. Đây là **đánh đổi thiên lệch - phương sai** trong thực tế.
Cách giảm overfitting: nhiều dữ liệu hơn và đa dạng hơn, mô hình đơn giản hơn, **chính quy hóa**, dừng sớm, tăng cường dữ liệu, kiểm tra chéo. Dấu hiệu nhận biết: **khoảng cách lớn giữa điểm train và điểm test**.
Với LLM, dạng tương tự là **quá khớp prompt vào bộ ví dụ đánh giá**: chỉnh prompt cho từng ca rồi báo điểm cao giả (xem bài Đánh giá).

## Đo lường đúng
Với phân loại nhị phân ("có gian lận không?"), bảng nhầm lẫn có bốn ô: đúng dương (TP), sai dương (FP), đúng âm (TN), sai âm (FN).
| Chỉ số | Công thức | Trả lời câu hỏi |
|---|---|---|
| Accuracy | (TP+TN)/tất cả | Tổng thể đúng bao nhiêu? |
| Precision | TP/(TP+FP) | Khi hệ thống báo "gian lận", bao nhiêu % đúng? |
| Recall | TP/(TP+FN) | Trong các ca gian lận thật, bắt được bao nhiêu %? |
| F1 | trung bình điều hòa của P và R | Cân bằng hai cái trên |
**Bẫy kinh điển**: dữ liệu mất cân bằng. Nếu 1% giao dịch là gian lận, một "mô hình" luôn trả lời "không gian lận" đạt accuracy 99% mà vô dụng (recall = 0). Luôn hỏi: *chi phí của bỏ sót* và *chi phí của báo nhầm* là bao nhiêu? Y tế và an ninh thường ưu tiên recall; lọc nội dung gây phiền người dùng có thể ưu tiên precision.

## Dữ liệu quyết định kết quả
- **Thiên lệch dữ liệu**: dữ liệu huấn luyện không đại diện thì mô hình đối xử không công bằng với nhóm ít xuất hiện (xem bài AI có trách nhiệm).
- **Rò rỉ dữ liệu (data leakage)**: thông tin của đáp án lọt vào đặc trưng đầu vào hoặc tập kiểm tra, làm điểm đẹp giả tạo.
- **Trôi dạt (drift)**: thế giới đổi (hành vi khách hàng, từ vựng mới) khiến mô hình cũ giảm chất lượng; cần giám sát và huấn luyện lại.
- **Nhãn nhiễu**: người gắn nhãn bất đồng với nhau thì mô hình không thể giỏi hơn mức đồng thuận đó.

## Mạng nơ-ron và học sâu trong một đoạn
Mạng nơ-ron là mô hình gồm nhiều lớp phép toán đơn giản nối nhau; mỗi kết nối có một **trọng số** (một con số). **Huấn luyện** là điều chỉnh hàng triệu đến hàng trăm tỷ trọng số sao cho sai số trên dữ liệu giảm dần (phương pháp **gradient descent**: lặp đi lặp lại nhích trọng số theo hướng làm sai số giảm). **Học sâu** là mạng có nhiều lớp. Mạng học được các đặc trưng phức tạp (cạnh → hình dạng → vật thể trong ảnh) mà không cần người thiết kế thủ công, đổi lại cần nhiều dữ liệu và sức tính toán, và khó giải thích vì sao ra kết quả.

## Khi nào dùng mô hình nào
| Bài toán | Hợp lý | Không cần LLM nếu |
|---|---|---|
| Dữ liệu dạng bảng (dự đoán rời bỏ, giá) | Mô hình cổ điển (cây quyết định, tăng cường độ dốc) | Hầu như luôn |
| Phân loại văn bản ngắn, nhãn cố định, có nhiều dữ liệu gắn nhãn | Mô hình nhỏ huấn luyện riêng hoặc từ khóa | Khi baseline từ khóa đã đủ tốt |
| Hiểu/soạn văn bản mở, ít dữ liệu nhãn | LLM | Không áp dụng |
| Ảnh, âm thanh | Mô hình thị giác/âm thanh hoặc LLM đa phương thức | Tùy bài toán |
Quy tắc thực hành: **luôn thử baseline đơn giản trước** (luật, từ khóa, mô hình nhỏ). LLM chỉ đáng dùng nếu thắng baseline trên bộ đánh giá của bạn, tính cả chi phí và độ trễ.

## Sai lầm thực tế
| Sai lầm | Hậu quả |
|---|---|
| Báo điểm trên dữ liệu đã huấn luyện | Tin hệ thống tốt khi chưa hề được thử |
| Chỉ nhìn accuracy khi dữ liệu mất cân bằng | Mô hình vô dụng nhưng "đạt 99%" |
| Không có baseline | Dùng giải pháp đắt cho bài toán dễ |
| Bỏ qua drift | Chất lượng giảm dần không ai biết |
| Dùng dữ liệu đã chọn lọc để chứng minh hệ thống | Kết quả thật tệ hơn nhiều |
| Nhầm tương quan với nhân quả | Quyết định kinh doanh sai |

## Lab
1. Chạy `w0_09_overfitting.py` ba lần với seed khác nhau (sửa `run(seed=...)`). Điều gì ổn định, điều gì dao động? Giải thích.
2. Đổi `noise` từ 0,2 xuống 0,0 và lên 0,4. Giá trị k tốt nhất thay đổi thế nào? Vì sao?
3. Tự tính bằng tay: 1.000 giao dịch, 20 gian lận. Hệ thống bắt được 14 ca gian lận và báo nhầm 30 giao dịch bình thường. Tính accuracy, precision, recall, F1. Nhận xét.
4. Nêu 3 bài toán trong công việc của bạn: bài nào là phân loại, hồi quy, không giám sát? Bài nào baseline luật đơn giản có thể đủ?

Tiêu chí đạt: giải thích được vì sao điểm train không đủ; tính đúng bốn chỉ số ở bài 3 (accuracy 0,964; precision ≈ 0,318; recall 0,70; F1 ≈ 0,438); chỉ ra được ít nhất một bài toán không cần LLM.

## Câu hỏi phỏng vấn
- *"Overfitting là gì và bạn phát hiện, giảm nó thế nào?"* Quá khớp nhiễu huấn luyện; thấy khoảng cách train-test; giảm bằng thêm dữ liệu, đơn giản hóa, chính quy hóa, dừng sớm, kiểm tra chéo.
- *"Dữ liệu 1% dương tính. Mô hình đạt 99% accuracy. Có tốt không?"* Chưa chắc: có thể luôn đoán âm; xem precision/recall và confusion matrix theo chi phí lỗi.
- *"Khi nào không dùng LLM?"* Dữ liệu bảng, baseline đủ tốt, yêu cầu độ trễ/chi phí/giải thích chặt, nhiều nhãn sẵn cho mô hình nhỏ.

## Tự kiểm tra
- [ ] Phân biệt được ba kiểu học và nêu ví dụ
- [ ] Giải thích được vì sao phải tách tập kiểm tra
- [ ] Tính được precision và recall từ bảng nhầm lẫn
