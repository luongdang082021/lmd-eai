---
title: Bên trong LLM - Transformer và attention
week: 1
session: Lý thuyết nền - tự biên soạn
official: no
---
## Mục tiêu học tập
- Mô tả **luồng dữ liệu** qua một LLM: token → embedding → các khối transformer → xác suất token tiếp theo.
- Giải thích **attention** bằng trực giác và bằng công thức, kể cả vai trò của Q, K, V và mặt nạ nhân quả.
- Giải thích vì sao **ngữ cảnh dài tốn bộ nhớ và tiền** (liên hệ KV cache) và vì sao độ dài ngữ cảnh khai báo không bằng khả năng dùng ngữ cảnh.
- Ước lượng **số tham số** và hiểu các khái niệm model dày đặc, Mixture-of-Experts, kích thước.
- Dùng hiểu biết này để lý giải hành vi thực tế: vì sao thứ tự trong prompt quan trọng, vì sao model "lạc giữa ngữ cảnh", vì sao đếm chữ hay sai.

Mã: [lab_attention.py](examples/lab_attention.py). Nền: [LLM hoạt động thế nào](#/lesson/00f-how-llm-works), [Toán tối thiểu](#/lesson/00i-math-lite).

## Bối cảnh thực tế
Bạn có thể xây ứng dụng LLM mà không hiểu bên trong, nhưng khi gặp hành vi lạ (bỏ sót thông tin giữa tài liệu dài, chi phí tăng khi hội thoại kéo dài, sai khi đếm ký tự), hiểu cơ chế giúp bạn **đoán nguyên nhân và chọn cách chữa đúng** thay vì thử mò. Bài này đi từ trực giác đến công thức, vừa đủ để đọc bài báo hoặc tài liệu kỹ thuật mà không bị lạc.

## Mô hình tư duy: một cỗ máy dự đoán token tiếp theo
Toàn bộ LLM làm một việc: nhận **chuỗi token** và xuất **phân phối xác suất** cho token kế tiếp. Văn bản dài hơn được tạo bằng cách chọn token (lấy mẫu), thêm vào chuỗi, và lặp lại (**tự hồi quy**). Mọi "hiểu biết" nằm trong hàng tỷ **trọng số** học từ dữ liệu.

## Luồng dữ liệu
```
văn bản → token (id) → embedding + vị trí → [khối transformer] × N → lớp đầu ra → xác suất mỗi token
```
1. **Tokenization**: cắt văn bản thành token (mảnh từ). Model không thấy chữ cái; nó thấy id. Đây là lý do việc đếm chữ cái trong từ hay sai (xem bài 00f).
2. **Embedding**: mỗi id tra bảng ra một vector (hàng trăm đến hàng nghìn chiều). Vector này là điểm xuất phát biểu diễn "ý nghĩa" của token.
3. **Thông tin vị trí**: attention tự nó không biết thứ tự, nên model thêm thông tin vị trí (các cách như mã hóa sin/cos hay mã hóa xoay, RoPE). Không có nó "chó cắn người" và "người cắn chó" như nhau.
4. **Khối transformer** lặp N lần (vài chục đến hơn trăm lớp). Mỗi khối có: **attention** (trộn thông tin giữa các token) và **mạng truyền thẳng** (xử lý từng token riêng), cùng **kết nối tắt** (cộng đầu vào vào đầu ra) và **chuẩn hóa lớp** giúp huấn luyện ổn định.
5. **Lớp đầu ra** biến vector cuối của mỗi vị trí thành điểm số cho mọi token trong từ vựng, rồi softmax thành xác suất; temperature, top-p tác động ở đây.

## Attention: trực giác
Khi đọc "Mèo đuổi chuột vì **nó** đói", để hiểu "nó" bạn phải nhìn lại các từ trước. Attention là cơ chế cho phép mỗi token **chọn nhìn vào token nào, bao nhiêu**, rồi gom thông tin về.
Mỗi token tạo ra ba vector bằng ba phép nhân ma trận có học:
- **Q (query - truy vấn)**: "tôi đang tìm thông tin gì?"
- **K (key - khóa)**: "tôi chứa loại thông tin gì?"
- **V (value - giá trị)**: "nếu bạn chú ý tới tôi, tôi đưa gì cho bạn?"
Độ chú ý của token i tới token j tỷ lệ với mức khớp giữa Q của i và K của j.

## Attention: công thức
Với ma trận Q, K, V (mỗi hàng là một token):
```
Attention(Q, K, V) = softmax( Q·Kᵀ / √d ) · V
```
- `Q·Kᵀ`: điểm khớp giữa mọi cặp token.
- Chia `√d` (d là số chiều của K) để điểm không quá lớn làm softmax "chai cứng" và gradient biến mất.
- `softmax` theo từng hàng: biến điểm thành trọng số cộng bằng 1.
- Nhân `V`: đầu ra của token là **trung bình có trọng số** của các V.
**Mặt nạ nhân quả**: với model sinh văn bản, token vị trí i chỉ được nhìn các token ≤ i (không nhìn tương lai), nếu không việc "dự đoán từ tiếp theo" thành gian lận. Cài đặt: đặt điểm của vị trí tương lai bằng −∞ trước softmax (trọng số 0).
`lab_attention.py` cài đúng công thức này bằng Python thuần với 6 token; hãy chạy và so bảng trọng số **có và không** mặt nạ. Lưu ý lab dùng Q=K=V=vector gốc để đơn giản; model thật học phép chiếu riêng cho Q, K, V.

## Nhiều đầu (multi-head)
Một attention chỉ nắm một kiểu quan hệ. Model chạy **nhiều đầu song song** với các phép chiếu khác nhau (một đầu theo dõi quan hệ ngữ pháp, đầu khác theo dõi tham chiếu "nó" ↔ danh từ, v.v. về mặt trực giác; thực tế các đầu không luôn có vai trò dễ diễn giải), rồi ghép kết quả. Một số kiến trúc dùng **grouped-query attention** để nhiều đầu Q chia sẻ ít đầu K/V hơn, giảm bộ nhớ KV (liên quan trực tiếp đến "8 đầu KV" ở bài Llama 3).

## Mạng truyền thẳng và "kiến thức"
Sau attention, mỗi token đi qua một mạng nhiều lớp nhỏ, thường chiếm phần lớn tham số. Nghiên cứu diễn giải gợi ý rằng phần này đóng vai trò lưu giữ nhiều "sự thật" đã học, nhưng đây là hướng nghiên cứu còn mở, đừng coi là sự thật tuyệt đối. Điều chắc chắn: **kiến thức nằm phân tán trong trọng số**, không có "cơ sở dữ liệu" để tra, nên model không thể "mở sổ kiểm tra" một sự kiện; đó là một lý do cần RAG.

## Tham số, kích thước và chi phí
Số tham số xấp xỉ: mỗi khối ~ `12 × d²` (với d là độ rộng mô hình), nhân số lớp, cộng bảng embedding. Quy tắc nhớ nhanh: bộ nhớ trọng số = tham số × byte mỗi tham số (xem lab sizing ở bài Llama 3).
- **Mô hình dày đặc**: mọi tham số tham gia mỗi token.
- **Mixture-of-Experts (MoE)**: nhiều "chuyên gia" mạng truyền thẳng, bộ định tuyến chỉ chọn vài chuyên gia cho mỗi token. Tổng tham số lớn nhưng **số tham số hoạt động** nhỏ, nên suy luận rẻ hơn mức tham số tổng gợi ý, dù vẫn cần đủ bộ nhớ để chứa tất cả chuyên gia.
- Con số "70B" nói về **quy mô**, không đồng nghĩa chất lượng: dữ liệu, huấn luyện và căn chỉnh quyết định nhiều không kém.

## Ngữ cảnh dài: tốn kém thế nào
- Tính attention giữa mọi cặp token nên chi phí thô **tăng theo bình phương** độ dài chuỗi ở pha đọc đầu vào (nhiều kỹ thuật tối ưu hóa làm nhẹ đi nhưng không xóa bỏ hoàn toàn).
- **KV cache**: để sinh token mới nhanh, model lưu K và V của mọi token đã xử lý (tăng **tuyến tính** theo độ dài và theo số hội thoại đồng thời). Đây là lý do hội thoại dài và nhiều người dùng đồng thời tốn bộ nhớ GPU.
- **Prompt caching** (nhiều nhà cung cấp có): nếu phần đầu prompt giống hệt lần trước, chi phí/độ trễ cho phần đó giảm. Hệ quả thiết kế: đặt **phần cố định ở đầu** (system prompt, tài liệu tham chiếu), phần thay đổi ở cuối.
- **Cửa sổ ngữ cảnh khai báo ≠ khả năng dùng ngữ cảnh.** Nhiều nghiên cứu và thực tế cho thấy model dùng tốt thông tin ở **đầu và cuối** hơn phần **giữa** của ngữ cảnh rất dài ("lạc giữa ngữ cảnh"), và độ chính xác giảm khi nhiễu tăng. Cách chữa: chọn lọc ngữ cảnh (RAG), đặt thông tin quan trọng ở đầu/cuối, chia nhiệm vụ, và **đo trên dữ liệu của bạn** (kiểu bài kiểm tra "tìm kim trong đống rơm" cho từng dạng tài liệu).

## Giải thích hành vi thực tế bằng cơ chế
| Hành vi | Giải thích theo cơ chế |
|---|---|
| Đếm chữ "r" trong "strawberry" hay sai | Model thấy token, không thấy chữ cái |
| Làm tốt phép tính nhỏ, sai phép tính dài | Không có "ngăn xếp tính toán" chính xác; dự đoán token số; dùng công cụ/mã để tính |
| Nhớ đầu và cuối tài liệu dài hơn giữa | Phân bố attention và dữ liệu huấn luyện |
| Prompt dài hơn tốn nhiều hơn tuyến tính | Mọi token vào đều tính tiền; tạo ra KV cache |
| Cùng prompt có thể ra kết quả khác | Lấy mẫu ngẫu nhiên; temperature, top-p |
| Câu hỏi đảo thứ tự cho đáp án khác | Attention nhạy cảm với vị trí và cách diễn đạt |
| Tiếng Việt tốn token hơn tiếng Anh | Tokenizer huấn luyện chủ yếu trên văn bản khác; nhiều token cho cùng nội dung |

## Các biến thể kiến trúc cần biết tên
- **Decoder-only** (GPT, Llama...): sinh văn bản, có mặt nạ nhân quả; là loại phổ biến nhất cho trợ lý.
- **Encoder-only** (BERT...): đọc hai chiều, giỏi biểu diễn/embedding/phân loại; không sinh văn bản tự nhiên.
- **Encoder-decoder** (T5...): dịch, tóm tắt kiểu cổ điển.
- **Mô hình khuếch tán**: nền tảng nhiều mô hình tạo ảnh (bài Đa phương thức).
- **Mô hình không dựa attention thuần** (state-space, lai): hướng nghiên cứu nhằm giảm chi phí chuỗi dài; theo dõi nhưng đa số sản phẩm hiện dùng transformer hoặc biến thể.

## Sai lầm thực tế
| Sai lầm | Hậu quả |
|---|---|
| Nghĩ model "tra cứu" sự kiện đã học | Tin vào ký ức thay vì RAG/tìm kiếm |
| Nhét tài liệu 300 trang vào ngữ cảnh rồi tin mọi chi tiết được dùng | Bỏ sót ở giữa; chi phí cao |
| Tính chi phí theo số câu hỏi thay vì token | Sai lệch lớn khi ngữ cảnh dài |
| Đặt phần thay đổi ở đầu prompt | Mất lợi ích caching |
| Tin con số "N tỷ tham số" là thước đo chất lượng | Chọn sai model |
| Dùng LLM để đếm/tính chính xác không công cụ | Lỗi âm thầm |

## Lab
1. Chạy `lab_attention.py`. Tìm hàng của "nó": những token nào nhận nhiều trọng số nhất? So sánh với bản không mặt nạ.
2. Sửa vector `EMB` để "nó" gần "Mèo" hơn nữa; quan sát trọng số thay đổi. Điều đó nói gì về vai trò của embedding?
3. Tự tính bằng tay một phép attention với 2 token, d=2 (chia √2), rồi đối chiếu bằng code.
4. Dùng công thức bộ nhớ KV (bài Llama 3) tính KV cache cho 32 hội thoại đồng thời, mỗi hội thoại 8.000 token, với cấu hình 32 lớp, 8 đầu KV, đầu 128 chiều, fp16. Máy chủ bạn cần bao nhiêu GPU?
5. (Thí nghiệm có API) Dán một đoạn sự kiện quan trọng vào đầu, giữa, cuối của một tài liệu dài 20.000 token; hỏi về sự kiện đó. Ghi tỷ lệ trả lời đúng theo vị trí (10 lần mỗi vị trí).

Tiêu chí đạt: giải thích được ba ý: attention là trung bình có trọng số của V; mặt nạ nhân quả; KV cache tăng theo độ dài × số hội thoại. Phép tính ở bài 4 khớp với `lab_model_sizing.kv_cache_gib` (khoảng 1 GiB mỗi hội thoại, tổng khoảng 31 GiB, chưa kể trọng số).

## Câu hỏi phỏng vấn
- *"Giải thích attention cho người mới."* Mỗi token đặt câu hỏi (Q), so với nhãn của các token khác (K), lấy trọng số softmax, gom thông tin (V). Trực giác: "nhìn lại ngữ cảnh để hiểu từ này".
- *"Vì sao chia √d?"* Giữ độ lớn của điểm ổn định khi d lớn để softmax không bão hòa.
- *"KV cache là gì và vì sao quan trọng?"* Lưu K, V của token đã xử lý để không tính lại; tăng theo ngữ cảnh và số hội thoại; ràng buộc VRAM và thông lượng.
- *"Vì sao model lạc ở giữa ngữ cảnh dài? Làm gì?"* Ưu thế vị trí đầu/cuối và nhiễu; chọn lọc ngữ cảnh, đặt thông tin quan trọng ở đầu/cuối, RAG, đo bằng bài kiểm tra riêng.

## Tự kiểm tra
- [ ] Vẽ được sơ đồ luồng từ văn bản đến xác suất token
- [ ] Viết được công thức attention và giải thích từng phần
- [ ] Nêu được 3 hệ quả thực tế của attention và KV cache
