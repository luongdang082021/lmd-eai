---
title: Bên trong LLM - Transformer và attention
week: 1
session: Lý thuyết nền - tự biên soạn
official: no
---
## Mục tiêu học tập
- Mô tả đường đi của dữ liệu trong một LLM (mô hình ngôn ngữ lớn): văn bản được cắt thành token, đổi thành embedding (dãy số biểu diễn ý nghĩa), đi qua nhiều khối transformer, rồi cho ra xác suất của token tiếp theo.
- Giải thích **attention** (cơ chế "chú ý": mỗi token tự chọn nhìn vào những token nào trong câu) bằng ví dụ đời thường và bằng công thức, gồm vai trò của Q, K, V và mặt nạ nhân quả (quy tắc không được nhìn trước các token phía sau).
- Giải thích vì sao ngữ cảnh dài (phần văn bản model đọc cùng lúc) tốn bộ nhớ và tiền (liên quan đến KV cache), và vì sao con số "đọc được 1 triệu token" không có nghĩa là model dùng tốt cả 1 triệu token đó.
- Ước lượng số tham số (các con số model học được, còn gọi là trọng số) và phân biệt model dày đặc (dense) với Mixture-of-Experts (MoE).
- Dùng hiểu biết này để lý giải những hiện tượng hay gặp: vì sao thứ tự trong prompt quan trọng, vì sao model hay bỏ sót thông tin nằm ở giữa văn bản dài, vì sao model đếm chữ cái hay sai.

Mã: [lab_attention.py](examples/lab_attention.py). Nền: [LLM hoạt động thế nào](#/lesson/00f-how-llm-works), [Toán tối thiểu](#/lesson/00i-math-lite).

## Bối cảnh thực tế
Bạn có thể làm ứng dụng LLM mà không cần hiểu bên trong model. Nhưng khi gặp chuyện lạ, ví dụ model bỏ sót thông tin ở giữa tài liệu dài, chi phí tăng dần khi cuộc trò chuyện kéo dài, hay đếm sai số chữ cái, bạn sẽ cần biết nguyên nhân để sửa đúng chỗ thay vì thử đại. Bài này đi từ ví dụ đời thường đến công thức, vừa đủ để bạn đọc được tài liệu kỹ thuật mà không bị lạc.

## Mô hình tư duy: một cỗ máy dự đoán token tiếp theo
LLM chỉ làm đúng một việc: nhận vào một chuỗi token và trả về xác suất cho từng token có thể đứng tiếp theo (ví dụ "Hà Nội" 62%, "Sài Gòn" 8%...). Để viết được cả đoạn văn, hệ thống chọn một token theo xác suất đó (gọi là **lấy mẫu**, sampling), nối nó vào cuối chuỗi, rồi lặp lại. Cách làm "đọc những gì đã có để đoán tiếp" này gọi là **autoregressive** (tự hồi quy). Mọi "hiểu biết" của model nằm trong hàng tỷ **trọng số** (weights), tức các con số được điều chỉnh dần trong lúc học từ dữ liệu.

## Luồng dữ liệu
```
văn bản → token (id) → embedding + vị trí → [khối transformer] × N → lớp đầu ra → xác suất mỗi token
```
1. **Tokenization** (cắt token): chia văn bản thành các mảnh nhỏ gọi là token, mỗi mảnh có một số hiệu (id). Model không nhìn thấy chữ cái, chỉ thấy các số hiệu này. Đó là lý do model hay đếm sai số chữ "r" trong "strawberry" (xem bài 00f).
2. **Embedding**: mỗi số hiệu được tra trong một bảng để lấy ra một **vector** (một dãy vài trăm đến vài nghìn con số). Dãy số này là cách máy biểu diễn "ý nghĩa" của token.
3. **Thông tin vị trí**: bản thân attention không biết token nào đứng trước, token nào đứng sau, nên model phải cộng thêm thông tin về vị trí (có vài cách, ví dụ mã hóa sin/cos hoặc RoPE). Thiếu bước này, "chó cắn người" và "người cắn chó" sẽ trông giống hệt nhau.
4. **Khối transformer** được xếp chồng N lần (vài chục đến hơn một trăm lớp). Mỗi khối gồm hai phần chính: **attention** (cho các token trao đổi thông tin với nhau) và **mạng truyền thẳng** (feed-forward, xử lý riêng từng token). Ngoài ra còn hai mẹo kỹ thuật giúp việc huấn luyện ổn định: **residual connection** (cộng đầu vào của khối vào đầu ra để thông tin không bị mất) và **layer normalization** (giữ các con số ở mức vừa phải).
5. **Lớp đầu ra** biến vector cuối cùng thành một điểm số cho mỗi token trong bộ từ vựng, rồi dùng **softmax** (phép biến các điểm số thành xác suất cộng lại bằng 100%). Các tham số `temperature` và `top-p` mà bạn chỉnh khi gọi API tác động ở bước này.

## Attention: trực giác
Khi đọc "Mèo đuổi chuột vì **nó** đói", để biết "nó" là ai bạn phải nhìn lại các từ phía trước. Attention làm đúng việc đó: mỗi token tự quyết định **nên nhìn vào token nào và nhìn nhiều hay ít**, rồi thu thông tin từ các token ấy về.
Để làm được, mỗi token tạo ra ba vector (bằng ba phép nhân với ba bảng số mà model đã học):
- **Q (query - truy vấn)**: "tôi đang tìm thông tin gì?"
- **K (key - khóa)**: "tôi chứa loại thông tin gì?"
- **V (value - giá trị)**: "nếu bạn chú ý tới tôi, tôi đưa gì cho bạn?"
Token i chú ý đến token j càng nhiều khi Q của i càng "khớp" với K của j. Ví dụ: Q của "nó" hỏi "ai là con vật ở trước?", K của "Mèo" trả lời "tôi là con vật", hai bên khớp nên "nó" lấy nhiều thông tin (V) từ "Mèo".

## Attention: công thức
Với ma trận Q, K, V (mỗi hàng là một token):
```
Attention(Q, K, V) = softmax( Q·Kᵀ / √d ) · V
```
- `Q·Kᵀ`: điểm khớp giữa mọi cặp token.
- Chia cho `√d` (d là số chiều của K) để điểm số không quá lớn. Nếu điểm quá lớn, softmax sẽ dồn gần hết xác suất vào một token duy nhất và việc học bị chậm hoặc dừng hẳn.
- `softmax` theo từng hàng: đổi điểm thành các trọng số không âm, cộng lại bằng 1 (giống như chia 100% sự chú ý cho các token).
- Nhân với `V`: kết quả của mỗi token là **trung bình có trọng số** của các V, tức là lấy nhiều từ token được chú ý nhiều và ít từ token được chú ý ít.
**Mặt nạ nhân quả** (causal mask): với model sinh văn bản, token ở vị trí i chỉ được nhìn các token từ vị trí i trở về trước, không được nhìn trước các token phía sau. Nếu được nhìn trước thì việc "đoán từ tiếp theo" thành gian lận, vì đáp án nằm ngay đó. Cách làm: đặt điểm của các vị trí phía sau bằng −∞ (âm vô cực) trước khi softmax, nhờ vậy trọng số của chúng bằng 0.
`lab_attention.py` cài đúng công thức này bằng Python thuần với 6 token; hãy chạy và so bảng trọng số **có và không** mặt nạ. Lưu ý lab dùng Q=K=V=vector gốc để đơn giản; model thật học phép chiếu riêng cho Q, K, V.

## Nhiều đầu (multi-head)
Một lần attention chỉ bắt được một kiểu quan hệ giữa các token. Vì vậy model chạy **nhiều "đầu" (head) song song**, mỗi đầu dùng bộ Q, K, V riêng, rồi ghép kết quả lại. Có thể hình dung một đầu lo quan hệ ngữ pháp, một đầu lo chuyện "nó" chỉ danh từ nào. Tuy nhiên đây chỉ là cách hình dung; trên model thật, vai trò của từng đầu thường không rõ ràng như vậy. Một số kiến trúc dùng **grouped-query attention** (GQA): nhiều đầu Q dùng chung một số ít đầu K/V, giúp tiết kiệm bộ nhớ KV (đây là lý do Llama 3 có "8 đầu KV", xem bài Llama 3).

## Mạng truyền thẳng và "kiến thức"
Sau attention, mỗi token đi qua một mạng nhỏ nhiều lớp (mạng truyền thẳng), chiếm phần lớn số tham số của model. Một số nghiên cứu cho rằng phần này là nơi model "cất" nhiều sự thật đã học, nhưng đây vẫn là câu hỏi nghiên cứu chưa ngã ngũ, đừng xem là chắc chắn. Điều chắc chắn là: **kiến thức nằm rải rác trong các trọng số**, không có một "cơ sở dữ liệu" nào để model tra cứu. Vì vậy model không thể "mở sổ ra kiểm tra" một sự kiện, và đó là một lý do chúng ta cần RAG (cho model tìm tài liệu rồi mới trả lời).

## Tham số, kích thước và chi phí
Cách ước lượng nhanh số tham số: mỗi khối có khoảng `12 × d²` tham số (d là "độ rộng" của model, tức số chiều của vector), nhân với số khối, rồi cộng thêm bảng embedding. Để biết cần bao nhiêu bộ nhớ: bộ nhớ chứa trọng số = số tham số × số byte mỗi tham số (xem lab tính kích thước ở bài Llama 3).
- **Mô hình dày đặc (dense)**: với mỗi token, toàn bộ tham số đều được dùng.
- **Mixture-of-Experts (MoE, hỗn hợp chuyên gia)**: model có nhiều "chuyên gia" (mỗi chuyên gia là một mạng truyền thẳng riêng), và một bộ **router** (bộ định tuyến) chỉ chọn vài chuyên gia cho mỗi token. Nhờ vậy tổng số tham số rất lớn nhưng số tham số thực sự chạy cho mỗi token (**active parameters**) nhỏ hơn nhiều, nên chạy rẻ hơn con số tổng gợi ý. Lưu ý: máy vẫn phải đủ bộ nhớ để chứa tất cả chuyên gia.
- Con số "70B" (70 tỷ tham số) chỉ cho biết model **to cỡ nào**, không cho biết nó **tốt cỡ nào**. Chất lượng còn phụ thuộc nhiều vào dữ liệu, cách huấn luyện và bước căn chỉnh (alignment, dạy model cư xử đúng ý người dùng).

## Ngữ cảnh dài: tốn kém thế nào
- Attention phải so mọi cặp token với nhau, nên khi đọc đầu vào, chi phí về mặt lý thuyết **tăng theo bình phương** độ dài: văn bản dài gấp 10 lần thì công việc tăng khoảng 100 lần. Nhiều kỹ thuật tối ưu làm giảm bớt nhưng không xóa hẳn vấn đề này.
- **KV cache** (bộ nhớ đệm K và V): để sinh token mới nhanh, model lưu lại K và V của mọi token đã đọc, khỏi phải tính lại. Bộ nhớ này **tăng đều** (tuyến tính) theo độ dài văn bản và theo số cuộc trò chuyện chạy cùng lúc. Vì vậy hội thoại dài và nhiều người dùng đồng thời rất tốn bộ nhớ GPU (card đồ họa dùng để chạy model).
- **Prompt caching** (nhiều nhà cung cấp có): nếu phần đầu của prompt giống hệt lần gọi trước, phần đó được tính rẻ hơn và nhanh hơn. Hệ quả khi thiết kế prompt: đặt **phần cố định ở đầu** (system prompt, tài liệu tham khảo) và phần thay đổi ở cuối.
- **Cửa sổ ngữ cảnh (context window) ghi trên giấy ≠ khả năng dùng thật.** Nghiên cứu và kinh nghiệm thực tế cho thấy model dùng tốt thông tin ở **đầu và cuối** văn bản dài hơn thông tin ở **giữa** (hiện tượng này gọi là *lost in the middle*, "lạc ở giữa"). Độ chính xác cũng giảm khi trong văn bản có nhiều thông tin thừa. Cách xử lý: chỉ đưa vào phần liên quan (dùng RAG), đặt thông tin quan trọng ở đầu hoặc cuối, chia nhỏ nhiệm vụ, và **tự đo trên dữ liệu của bạn** (kiểu thử "giấu một câu trong tài liệu dài rồi hỏi lại", còn gọi là needle-in-a-haystack).

## Giải thích hành vi thực tế bằng cơ chế
| Hành vi | Giải thích theo cơ chế |
|---|---|
| Đếm chữ "r" trong "strawberry" hay sai | Model thấy token, không thấy chữ cái |
| Làm đúng phép tính nhỏ, sai phép tính dài | Model không "tính" mà đang đoán các token chữ số tiếp theo; muốn chính xác thì cho model gọi công cụ hoặc chạy code |
| Nhớ đầu và cuối tài liệu dài tốt hơn phần giữa | Cách attention phân bổ sự chú ý và đặc điểm của dữ liệu huấn luyện |
| Prompt dài làm chi phí tăng nhanh | Mọi token đưa vào đều tính tiền và đều chiếm bộ nhớ KV cache |
| Cùng một prompt có thể ra kết quả khác nhau | Token được chọn ngẫu nhiên theo xác suất; chỉnh `temperature` thấp để bớt ngẫu nhiên |
| Đảo thứ tự câu hỏi thì đáp án đổi | Model nhạy với vị trí và cách diễn đạt |
| Tiếng Việt tốn token hơn tiếng Anh | Bộ cắt token (tokenizer) được xây chủ yếu từ tiếng Anh nên phải cắt tiếng Việt thành nhiều mảnh nhỏ hơn cho cùng một nội dung |

## Các kiểu kiến trúc nên biết tên
- **Decoder-only** (GPT, Llama...): chuyên sinh văn bản, dùng mặt nạ nhân quả. Đây là kiểu phổ biến nhất cho các trợ lý chat.
- **Encoder-only** (BERT...): đọc văn bản theo cả hai chiều (trước và sau), giỏi tạo embedding và phân loại, nhưng không dùng để viết văn bản dài.
- **Encoder-decoder** (T5...): gồm một phần đọc và một phần viết, thường dùng cho dịch và tóm tắt kiểu cũ.
- **Diffusion model** (mô hình khuếch tán): nền tảng của nhiều model tạo ảnh (xem bài Đa phương thức).
- **Kiến trúc không chỉ dùng attention** (state-space, kiểu lai): các hướng nghiên cứu nhằm giảm chi phí khi văn bản rất dài. Bạn chỉ cần biết để theo dõi; đa số sản phẩm hiện nay vẫn dùng transformer hoặc biến thể của nó.

## Sai lầm thực tế
| Sai lầm | Hậu quả |
|---|---|
| Nghĩ model "tra cứu" được sự kiện đã học | Tin vào "trí nhớ" của model thay vì dùng RAG hoặc tìm kiếm |
| Nhét cả tài liệu 300 trang vào prompt rồi tin rằng model dùng hết mọi chi tiết | Model bỏ sót phần giữa, mà chi phí lại cao |
| Tính chi phí theo số câu hỏi thay vì số token | Dự toán sai nhiều khi ngữ cảnh dài |
| Đặt phần hay thay đổi ở đầu prompt | Không hưởng được lợi ích của prompt caching |
| Xem số "N tỷ tham số" là thước đo chất lượng | Chọn nhầm model |
| Dùng LLM để đếm hoặc tính chính xác mà không có công cụ hỗ trợ | Sai mà không ai nhận ra |

## Lab
1. Chạy `lab_attention.py`. Tìm hàng của "nó": những token nào nhận nhiều trọng số nhất? So sánh với bản không mặt nạ.
2. Sửa vector `EMB` để "nó" gần "Mèo" hơn nữa; quan sát trọng số thay đổi. Điều đó nói gì về vai trò của embedding?
3. Tự tính bằng tay một phép attention với 2 token, d=2 (chia √2), rồi đối chiếu bằng code.
4. Dùng công thức bộ nhớ KV (bài Llama 3) tính KV cache cho 32 hội thoại đồng thời, mỗi hội thoại 8.000 token, với cấu hình 32 lớp, 8 đầu KV, đầu 128 chiều, fp16. Máy chủ bạn cần bao nhiêu GPU?
5. (Thí nghiệm có API) Dán một đoạn sự kiện quan trọng vào đầu, giữa, cuối của một tài liệu dài 20.000 token; hỏi về sự kiện đó. Ghi tỷ lệ trả lời đúng theo vị trí (10 lần mỗi vị trí).

Tiêu chí đạt: giải thích được ba ý: attention là trung bình có trọng số của V; mặt nạ nhân quả; KV cache tăng theo độ dài × số hội thoại. Phép tính ở bài 4 khớp với `lab_model_sizing.kv_cache_gib` (khoảng 1 GiB mỗi hội thoại, tổng khoảng 31 GiB, chưa kể trọng số).

## Câu hỏi phỏng vấn
- *"Giải thích attention cho người mới."* Mỗi token đặt một câu hỏi (Q), so với "nhãn" của các token khác (K), đổi mức khớp thành trọng số bằng softmax, rồi gom thông tin (V) theo trọng số đó. Nói đơn giản: "nhìn lại ngữ cảnh để hiểu từ này".
- *"Vì sao chia √d?"* Khi d lớn, điểm số tự nhiên cũng lớn theo. Chia cho √d giữ điểm ở mức vừa phải để softmax không dồn hết xác suất vào một token.
- *"KV cache là gì và vì sao quan trọng?"* Là nơi lưu K và V của các token đã đọc để khỏi tính lại. Nó tăng theo độ dài ngữ cảnh và số cuộc trò chuyện, nên bị giới hạn bởi VRAM (bộ nhớ của GPU) và làm giảm số người dùng mà một máy phục vụ được cùng lúc (throughput, thông lượng).
- *"Vì sao model hay bỏ sót phần giữa của văn bản dài? Làm gì?"* Model chú ý đầu và cuối tốt hơn, và thông tin thừa làm nhiễu. Cách xử lý: chỉ đưa phần liên quan (RAG), đặt thông tin quan trọng ở đầu hoặc cuối, và tự đo bằng bộ kiểm tra riêng.

## Tự kiểm tra
- [ ] Vẽ được sơ đồ luồng từ văn bản đến xác suất token
- [ ] Viết được công thức attention và giải thích từng phần
- [ ] Nêu được 3 hệ quả thực tế của attention và KV cache
