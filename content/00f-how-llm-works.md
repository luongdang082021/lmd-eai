---
title: LLM hoạt động thế nào - token, ngữ cảnh, lấy mẫu
week: 0
session: Nền tảng
official: no
---
## Mục tiêu học tập
- Giải thích được token, ngữ cảnh, logit, softmax, temperature, top-p bằng ví dụ số.
- Dự đoán được hành vi của mô hình từ cơ chế: vì sao bịa, vì sao "quên", vì sao có lúc không lặp lại được.
- Ước lượng độ trễ và chi phí từ số token, hiểu khác biệt giữa pha đọc prompt và pha sinh.

Thử số: [w0_08_sampling.py](examples/w0_08_sampling.py), [w0_05_tokens.py](examples/w0_05_tokens.py).

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **Token**: Mảnh nhỏ của văn bản mà model đọc, thường ngắn hơn một từ. Tiền thu theo số token.
- **Context window**: Số token tối đa model xử lý trong một lần gọi, gồm cả câu hỏi và câu trả lời.
- **Temperature**: Tham số chỉnh độ ngẫu nhiên. Thấp (0) thì ổn định, cao thì đa dạng.
- **Logit**: Điểm số thô cho mỗi token trước khi đổi thành xác suất.
- **Prefill / decode**: Prefill là lúc model đọc câu hỏi. Decode là lúc model viết từng token trả lời.

## Bối cảnh thực tế
Khi hiểu cơ chế, bạn thôi "cầu nguyện với prompt". Bạn biết vì sao đặt `temperature=0` vẫn có thể ra kết quả khác nhau, vì sao tài liệu dài làm câu trả lời tệ hơn dù "vừa" cửa sổ ngữ cảnh, vì sao câu trả lời dài làm ứng dụng chậm hơn nhiều so với prompt dài. Đây là loại hiểu biết phân biệt người dùng API với kỹ sư.

## Mô hình tư duy
Một LLM là hàm **P(token kế tiếp | toàn bộ ngữ cảnh trước đó)**. Nó không "biết" mà chỉ tính phân phối xác suất trên từ vựng. Văn bản dài được tạo bằng cách lặp: tính phân phối, chọn một token, nối vào ngữ cảnh, lặp lại. Bạn lập trình hành vi của nó bằng cách **thay đổi ngữ cảnh**.

## Token và tokenization
Mô hình không đọc chữ cái hay từ mà đọc **token**: mảnh văn bản lấy từ một bộ từ vựng cố định (thường vài chục nghìn đến vài trăm nghìn mục), học bằng các thuật toán như Byte-Pair Encoding. Từ phổ biến thường là 1 token; từ hiếm, tên riêng, chuỗi mã, và **tiếng Việt có dấu** hay bị tách thành nhiều token hơn.

Hệ quả thực tế:
- **Chi phí và giới hạn đều tính theo token**, không theo chữ. Cùng một nội dung, tiếng Việt thường tốn nhiều token hơn tiếng Anh; ước lượng bằng công cụ đếm token của đúng model bạn dùng, không đoán.
- Mô hình khó làm việc ở mức **ký tự** (đếm chữ cái, đảo ngược chuỗi) vì nó thấy token chứ không thấy chữ cái.
- Khoảng trắng và định dạng thay đổi cách tách token, nên thay đổi nhỏ trong prompt có thể làm kết quả đổi.
```python
import tiktoken   # pip install tiktoken

enc = tiktoken.get_encoding("o200k_base")           # bộ mã hóa của họ model mới của OpenAI
for text in ["Hello world", "Xin chào thế giới"]:
    print(len(text), "ký tự ->", len(enc.encode(text)), "token")
```
Bộ mã hóa phụ thuộc model; khi đếm cho một model cụ thể, lấy bộ mã hóa đúng của nó (ví dụ `tiktoken.encoding_for_model(...)`) hoặc dùng số `usage` do API trả về, vốn là con số bạn bị tính tiền.

## Từ token đến xác suất: logit, softmax, temperature
Ở bước cuối, mô hình cho mỗi token ứng viên một điểm thô gọi là **logit** `z`. Chuyển thành xác suất bằng softmax có chia nhiệt độ:

`p_i = exp(z_i / T) / Σ_j exp(z_j / T)`

| Tham số | Tác dụng | Dùng khi |
|---|---|---|
| `temperature` thấp (→ 0) | Phân phối nhọn: gần như luôn chọn token xác suất cao nhất | Trích xuất, phân loại, code, câu trả lời cần ổn định |
| `temperature` cao | Phân phối phẳng: nhiều token có cơ hội | Viết sáng tạo, nghĩ ý tưởng |
| `top_p` (nucleus) | Chỉ lấy mẫu trong nhóm nhỏ nhất có tổng xác suất ≥ p | Cắt "đuôi" token kỳ quặc mà không đóng băng đa dạng |
| `max_tokens` (hoặc tên tương ứng) | Giới hạn độ dài đầu ra | Kiểm soát chi phí, độ trễ; đặt quá thấp thì câu bị cắt |
| `stop` | Chuỗi dừng sinh | Cắt ở dấu phân cách bạn định nghĩa |

Chạy `w0_08_sampling.py` để thấy: với cùng logit, T=0,2 cho token đầu ~92%, T=1 còn ~55%, T=2 còn ~40%; entropy tăng theo T. Thường chỉ chỉnh **một** trong `temperature` hoặc `top_p`. Một số dòng model (ví dụ mô hình suy luận) có thể không cho chỉnh các tham số này hoặc có quy tắc riêng: hãy đọc tài liệu của đúng model.

**Vì sao `temperature=0` vẫn có thể không lặp lại tuyệt đối?** Phép tính số thực trên GPU song song có thể cho kết quả khác nhau cực nhỏ tùy thứ tự cộng, lô xử lý, phiên bản phần cứng; hai token xác suất sát nhau có thể đổi thứ hạng. Nhà cung cấp còn có thể cập nhật model phía sau cùng một tên. Vì vậy: **thiết kế hệ thống chịu được dao động nhỏ**, cố định phiên bản (pin) model khi có thể, và đánh giá trên tập mẫu thay vì một lần chạy.

## Ngữ cảnh: cửa sổ, chú ý và chi phí
- **Context window**: số token tối đa (prompt + lịch sử + đầu ra) trong một lượt. Vượt quá thì lỗi hoặc bị cắt.
- Mô hình **không có trí nhớ giữa các lần gọi**: "nhớ" là do bạn gửi lại lịch sử. Lịch sử càng dài càng tốn tiền và chậm.
- Cơ chế **attention** cho mỗi token "nhìn" các token khác và đánh trọng số mức liên quan. Cửa sổ lớn không có nghĩa là chú ý đều: nghiên cứu cho thấy nhiều mô hình dùng thông tin ở **giữa** ngữ cảnh dài kém hơn ở đầu và cuối (hiện tượng "lost in the middle"). Hệ quả cho RAG: nhét 50 đoạn vào prompt thường kém hơn chọn 5 đoạn tốt.
- Nhà cung cấp thường hỗ trợ **prompt caching**: phần đầu prompt lặp lại giữa các lần gọi có thể được tính rẻ hơn và nhanh hơn. Hãy đặt phần cố định (hướng dẫn, ví dụ) **ở đầu** và phần thay đổi (câu hỏi) **ở cuối**.

## Độ trễ: hai pha khác nhau
1. **Prefill**: mô hình đọc toàn bộ prompt song song. Nhanh theo token, nhưng prompt dài làm tăng **thời gian đến token đầu tiên** (TTFT).
2. **Decode**: sinh từng token một, tuần tự. Đây thường là phần chiếm nhiều thời gian nhất cho câu trả lời dài.

Quy tắc ước lượng: `tổng ≈ TTFT + số_token_đầu_ra / tốc_độ_sinh`. Muốn nhanh: **giảm độ dài đầu ra** (yêu cầu ngắn gọn, định dạng gọn), dùng model nhỏ hơn cho tác vụ đơn giản, dùng streaming để cải thiện cảm nhận. `lab_cost_estimator.py` cho bạn mô hình thô để tính; luôn thay bằng số đo thật.

## Từ mô hình thô đến trợ lý
Sau tiền huấn luyện, mô hình được tinh chỉnh theo chỉ dẫn và căn chỉnh theo ưu tiên của con người, nên nó biết trả lời theo vai trò. Ba vai trong `messages`:
- `system` (hoặc `developer`): luật và vai trò **do bạn đặt**, có ưu tiên cao nhất.
- `user`: yêu cầu của người dùng.
- `assistant`: các lượt trả lời trước đó, để giữ mạch hội thoại.
Mô hình được huấn luyện để ưu tiên chỉ dẫn hệ thống, nhưng **đây là xu hướng thống kê, không phải ranh giới bảo mật cứng**; đó là lý do prompt injection tồn tại (Tuần 2).

## Mô hình suy luận (reasoning models)
Một số model dành thêm "token suy nghĩ" nội bộ trước khi trả lời, thường giỏi hơn ở toán, lập kế hoạch, code phức tạp, nhưng **chậm hơn và tốn token hơn**, và có thể có tham số khác (ví dụ mức nỗ lực suy luận thay vì temperature). Quy tắc chọn: tác vụ đơn giản hoặc cần phản hồi tức thời dùng model thường; tác vụ nhiều bước, ràng buộc phức tạp dùng model suy luận, và **đo** để xác nhận khoản tiền bỏ thêm có đáng.

## Vì sao mô hình bịa
Mục tiêu huấn luyện là sinh phần tiếp theo **có xác suất cao**, không phải **đúng**. Khi thiếu thông tin, đường đi xác suất cao nhất vẫn là một câu trôi chảy. Ba đòn bẩy giảm bịa:
1. **Đưa nguồn vào ngữ cảnh** và yêu cầu chỉ dùng nguồn đó (RAG).
2. **Cho phép nói "không biết"** và đo tỷ lệ từ chối đúng.
3. **Kiểm chứng sau**: đối chiếu số liệu, trích dẫn, ràng buộc nghiệp vụ trong code.

## Sai lầm thực tế
- Đặt `max_tokens` quá thấp rồi tưởng mô hình "viết cụt": kiểm tra `finish_reason == "length"`.
- Gửi lại toàn bộ lịch sử vô hạn: chi phí và độ trễ tăng theo từng lượt, rồi lỗi vượt ngữ cảnh.
- Đánh giá bằng một lần chạy ở `temperature=0` và tin nó lặp lại được.
- Nhét càng nhiều tài liệu vào ngữ cảnh càng tốt.
- Dùng model suy luận đắt tiền cho tác vụ phân loại đơn giản.

## Lab
1. Chạy `w0_08_sampling.py`. Đổi logit và nhiệt độ; dự đoán trước phân phối rồi kiểm chứng.
2. Tự cài `top_k_filter(probs, k)` (giữ k token lớn nhất, chuẩn hóa lại) và so sánh với `top_p` trên cùng logit.
3. Dùng `tiktoken` (nếu cài được) đếm token của 5 đoạn tiếng Anh và 5 đoạn tiếng Việt cùng nghĩa; tính tỷ lệ token/ký tự.
4. Dùng `lab_cost_estimator.py`: với 2.000 yêu cầu/ngày, đầu vào 2.000 token, đầu ra 300 token, tính chi phí tháng với hai mức giá giả định, và xem nếu giảm đầu ra còn 150 token thì tiết kiệm bao nhiêu.

Tiêu chí đạt: giải thích được bằng số vì sao T thấp ổn định hơn; viết được 3 cách giảm độ trễ có căn cứ.

## Câu hỏi phỏng vấn
- *"Vì sao cùng prompt, `temperature=0` vẫn có thể ra khác nhau?"* Phép tính số thực song song không xác định tuyệt đối, hai token xác suất sát nhau có thể đổi hạng, và model phía sau có thể được cập nhật. Cần thiết kế chịu dao động và đánh giá thống kê.
- *"Giảm độ trễ của một chatbot RAG thế nào?"* Giảm token đầu ra, streaming, giảm số đoạn truy xuất, cache phần prompt cố định, model nhỏ hơn cho bước đơn giản, chạy song song truy xuất và các bước độc lập.

## Tự kiểm tra
- [ ] Viết được công thức softmax có nhiệt độ và giải thích tác dụng của T
- [ ] Giải thích được hai pha prefill và decode và hệ quả về độ trễ
- [ ] Nêu được vì sao nhồi nhiều tài liệu vào ngữ cảnh có thể làm kết quả tệ hơn
