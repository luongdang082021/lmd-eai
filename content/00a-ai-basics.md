---
title: AI, Machine Learning, LLM là gì và khi nào nên dùng
week: 0
session: Nền tảng
official: no
---
## Mục tiêu học tập
- Phân biệt AI, Machine Learning, Deep Learning, LLM và nói được mỗi thứ giải quyết loại bài toán nào.
- Mô tả được vòng đời của một LLM: tiền huấn luyện, tinh chỉnh theo chỉ dẫn, suy luận.
- Chọn đúng giữa **luật/code thường**, **ML cổ điển** và **LLM** cho một bài toán cụ thể, kèm lý do.
- Kể tên các thành phần của một ứng dụng LLM nghiêm túc và các kiểu lỗi đặc trưng.

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **LLM**: Large Language Model, mô hình ngôn ngữ lớn: chương trình AI đã đọc rất nhiều văn bản và biết viết tiếp, trả lời, tóm tắt.
- **ML cổ điển**: Machine Learning: máy tự học quy luật từ dữ liệu có sẵn (ví dụ đoán giá nhà), không phải viết luật bằng tay.
- **Inference (suy luận)**: Lúc model đã học xong và đang được dùng để trả lời. Khác với training (lúc model đang học).
- **Pretraining**: Giai đoạn model đọc lượng văn bản khổng lồ để học ngôn ngữ.
- **Baseline**: Cách làm đơn giản nhất làm mốc so sánh. Nếu cách phức tạp không hơn baseline thì không đáng dùng.

## Bối cảnh thực tế
Sai lầm phổ biến nhất của người mới không phải code sai, mà là **dùng LLM cho việc không cần LLM**: gọi mô hình để cộng hai số, kiểm tra định dạng email, hay lọc theo ngày. Kết quả là chậm hơn, đắt hơn và kém ổn định hơn một dòng `if`. Kỹ sư giỏi trả lời trước tiên câu hỏi: "Có cách rẻ và xác định hơn không?"

## Các lớp khái niệm
| Thuật ngữ | Nghĩa | Cách "học" | Ví dụ |
|---|---|---|---|
| Hệ thống dựa trên luật | Con người viết luật tường minh | Không học | tính thuế, kiểm tra định dạng |
| Machine Learning (ML) | Mô hình học quy luật từ dữ liệu có nhãn hoặc không nhãn | Tối ưu tham số trên dữ liệu | lọc thư rác, dự báo nhu cầu |
| Deep Learning | ML dùng mạng nơ-ron nhiều tầng | Lan truyền ngược gradient | nhận diện ảnh, nhận dạng giọng nói |
| LLM | Mạng nơ-ron rất lớn (kiến trúc Transformer) huấn luyện trên lượng văn bản khổng lồ | Dự đoán token kế tiếp, rồi tinh chỉnh | viết, tóm tắt, dịch, trích xuất, sinh code |

Quan hệ bao hàm: AI ⊃ ML ⊃ Deep Learning ⊃ LLM. Luật nằm trong AI theo nghĩa rộng nhưng không phải ML.

## LLM ra đời thế nào (mức khái niệm)
1. **Tiền huấn luyện (pretraining):** mô hình đọc lượng văn bản rất lớn và học dự đoán token kế tiếp. Sau bước này nó có kiến thức rộng về ngôn ngữ và thế giới, nhưng chưa biết "làm theo yêu cầu".
2. **Tinh chỉnh theo chỉ dẫn (instruction tuning / SFT):** học trên các cặp (yêu cầu, câu trả lời tốt) để biết trả lời đúng định dạng và vai trò trợ lý.
3. **Căn chỉnh theo ưu tiên (RLHF, DPO và các biến thể):** dùng phản hồi so sánh của con người hoặc mô hình để khuyến khích câu trả lời hữu ích, trung thực, an toàn.
4. **Suy luận (inference):** khi bạn gọi API, trọng số **không thay đổi**. Mô hình không "học" từ cuộc trò chuyện của bạn; mọi thứ nó biết lúc đó nằm trong trọng số cố định cộng với **ngữ cảnh bạn gửi kèm**.

Hệ quả quan trọng nhất: **muốn mô hình biết điều gì mới, bạn phải đưa vào ngữ cảnh** (prompt, tài liệu truy xuất, kết quả tool), hoặc huấn luyện lại. Phần lớn khóa này là về cách đưa đúng thông tin vào ngữ cảnh.

## Chọn công cụ: luật, ML hay LLM
| Tình huống | Chọn | Vì sao |
|---|---|---|
| Quy tắc rõ, kiểm chứng được (tính lương, kiểm tra định dạng, lọc theo ngày) | Code thường | Xác định, rẻ, test được 100% |
| Dự đoán từ dữ liệu có cấu trúc (rời bỏ dịch vụ, giá nhà) | ML cổ điển (gradient boosting, hồi quy) | Thường chính xác hơn, rẻ hơn LLM trên bảng số |
| Phân loại văn bản với nhiều dữ liệu có nhãn, cần chạy rất rẻ và nhanh | Mô hình phân loại nhỏ | Chi phí suy luận thấp, ổn định |
| Hiểu và sinh ngôn ngữ tự do, ít hoặc không có dữ liệu có nhãn | LLM | Làm được ngay bằng prompt |
| Trả lời dựa trên tài liệu riêng, cần trích nguồn | LLM + RAG | Đưa tài liệu đúng vào ngữ cảnh |
| Cần thực hiện hành động (tra cứu, tạo ticket) | LLM + tool, có giới hạn quyền | Mô hình đề xuất, mã của bạn thực thi |

Quy tắc kinh nghiệm: **bắt đầu bằng baseline đơn giản nhất** (luật hoặc một prompt) và chỉ thêm độ phức tạp khi số liệu cho thấy baseline không đủ.

## Giải phẫu một ứng dụng LLM nghiêm túc
```text
Người dùng ─► [Kiểm tra đầu vào] ─► [Truy xuất/ngữ cảnh] ─► [Prompt] ─► LLM ─► [Kiểm tra đầu ra]
                                          ▲                                   │
                                   Tài liệu, DB, tool  ◄──── yêu cầu gọi tool ┘
                         Xung quanh: log/trace, đánh giá, giới hạn chi phí, xử lý lỗi
```
LLM chỉ là một thành phần. Phần lớn công việc kỹ sư nằm ở **xung quanh** nó: dữ liệu vào, kiểm tra ra, đo lường, độ tin cậy.

## Điểm mạnh và các kiểu lỗi đặc trưng
| Đặc trưng | Hệ quả | Cách xử lý (học ở đâu) |
|---|---|---|
| Sinh văn bản **nghe hợp lý**, không tra cứu sự thật | Bịa chi tiết (hallucination) | Đưa tài liệu vào ngữ cảnh, yêu cầu trích dẫn, kiểm chứng (Tuần 4-5) |
| Kiến thức dừng ở thời điểm huấn luyện | Sai với dữ kiện mới | RAG, tool tra cứu (Tuần 2, 4) |
| Không có dữ liệu riêng của bạn | Trả lời chung chung | RAG, vector DB (Tuần 3-4) |
| Đầu ra có tính ngẫu nhiên | Hai lần chạy khác nhau | Temperature thấp, đánh giá trên tập mẫu (Tuần 1, 5) |
| Làm theo chỉ dẫn trong dữ liệu | Prompt injection | Tách dữ liệu/chỉ dẫn, giới hạn quyền (Tuần 2) |
| Tính theo token, có độ trễ | Chi phí và chậm | Đo, cache, chọn model đúng cỡ (Tuần 2) |
| Có thể thiên lệch từ dữ liệu huấn luyện | Kết quả bất công, định kiến | Đánh giá theo nhóm, đánh giá của con người |

## Ba ca phân tích mẫu
**Ca 1 - Phân loại ticket hỗ trợ thành 4 nhóm.** Nếu đã có 50.000 ticket gán nhãn, một mô hình phân loại nhỏ thường rẻ và đủ tốt. Nếu mới bắt đầu và chưa có nhãn, dùng LLM với vài ví dụ mẫu, **thu thập kết quả đã được người duyệt** để sau này huấn luyện mô hình nhỏ. Nhiều đội đi đường này.

**Ca 2 - Tính tiền thưởng theo công thức của công ty.** Hoàn toàn là code. Dùng LLM ở đây vừa đắt vừa có thể tính sai. Nhưng LLM có thể dùng để **giải thích** kết quả cho nhân viên bằng ngôn ngữ dễ hiểu.

**Ca 3 - "Hỏi đáp quy định nội bộ".** LLM + RAG: tìm đoạn quy định liên quan, đưa vào prompt, buộc trả lời dựa trên đoạn đó và trích nguồn. Phần khó nhất là **chất lượng truy xuất và đánh giá**, không phải gọi API.

## Sai lầm thực tế
- Coi LLM là cơ sở dữ liệu hoặc máy tính. Nó không thể tra cứu chính xác hay tính toán đáng tin.
- Đánh giá bằng 3 ví dụ thấy đẹp rồi triển khai. Cần tập mẫu đại diện và số liệu.
- Tin vào giọng điệu chắc chắn của mô hình. Độ tự tin trong câu chữ không phản ánh độ đúng.
- Chọn mô hình lớn nhất "cho chắc" mà không so sánh chi phí và độ trễ với mô hình nhỏ hơn.

## Lab (làm trên giấy hoặc ghi chú)
Với mỗi bài toán sau, chọn **luật / ML / LLM / LLM+RAG / LLM+tool**, viết 2 câu lý do và 1 rủi ro chính:
1. Kiểm tra số điện thoại Việt Nam nhập vào form.
2. Dự đoán khách hàng nào sẽ hủy gói trong 30 ngày tới từ bảng hành vi.
3. Tóm tắt biên bản họp 40 trang thành 10 gạch đầu dòng.
4. Trả lời "tôi còn bao nhiêu ngày phép?" cho từng nhân viên.
5. Trích tên, ngày, số tiền từ ảnh hóa đơn đã quét.

Gợi ý: (1) luật, (2) ML trên dữ liệu bảng, (3) LLM (chia nhỏ nếu vượt ngữ cảnh), (4) LLM + tool gọi hệ thống nhân sự (dữ liệu cá nhân phải lấy chính xác, không để mô hình đoán), (5) OCR cộng LLM trích xuất có kiểm tra định dạng.

## Câu hỏi phỏng vấn
- *"LLM có học từ cuộc trò chuyện của tôi không?"* Không trong lúc gọi API: trọng số cố định. "Trí nhớ" là do ứng dụng gửi lại lịch sử hoặc lưu thông tin để chèn vào ngữ cảnh. Nhà cung cấp có thể dùng dữ liệu để huấn luyện theo chính sách của họ, nên cần đọc điều khoản và cấu hình dữ liệu.
- *"Khi nào KHÔNG nên dùng LLM?"* Khi bài toán có luật xác định, khi cần độ chính xác tuyệt đối và kiểm chứng được, khi độ trễ/chi phí quá chặt, hoặc khi dữ liệu không được phép rời hệ thống.

## Tự kiểm tra
- [ ] Giải thích được vì sao "dạy" LLM điều mới thường là việc **đưa vào ngữ cảnh** chứ không phải sửa mô hình
- [ ] Nêu được 3 kiểu lỗi đặc trưng của LLM và hướng xử lý
- [ ] Chọn đúng công cụ cho 5 bài toán ở lab và giải thích được
