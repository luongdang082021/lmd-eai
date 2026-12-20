---
title: LLM được tạo ra thế nào - huấn luyện, căn chỉnh, suy luận, ảo giác và giới hạn
week: 1
session: Lý thuyết nền - tự biên soạn
official: no
---
## Mục tiêu học tập
- Mô tả **các giai đoạn tạo ra một trợ lý**: tiền huấn luyện, tinh chỉnh theo chỉ dẫn, căn chỉnh theo ưu tiên, (huấn luyện suy luận).
- Giải thích **vì sao model ảo giác** và các giới hạn nền tảng: ngày cắt kiến thức, thiên lệch, nhạy với cách diễn đạt.
- Hiểu **model suy luận**, **học trong ngữ cảnh**, **quy luật mở rộng** ở mức đủ để ra quyết định.
- Quyết định **prompt / RAG / tinh chỉnh / model mạnh hơn** dựa trên nguyên nhân gốc.
- Biết cách **đánh giá model** và đọc benchmark một cách phê phán.

## Bối cảnh thực tế
Khi trợ lý trả lời sai, câu hỏi hữu ích không phải "AI dở?" mà là "**nguyên nhân gốc là gì?**": thiếu kiến thức, hiểu sai chỉ dẫn, bịa vì không được phép nói "không biết", hay đề bài vượt khả năng. Mỗi nguyên nhân có cách chữa khác nhau. Hiểu cách model được tạo ra cho bạn bản đồ để chẩn đoán.

## Các giai đoạn tạo ra một trợ lý
### 1. Tiền huấn luyện (pretraining)
- **Dữ liệu**: lượng văn bản (và mã, đôi khi ảnh/âm thanh) khổng lồ từ web, sách, mã nguồn, dữ liệu được cấp phép/tổng hợp. Chất lượng và pha trộn dữ liệu (lọc, loại trùng, tỷ lệ ngôn ngữ/mã) quyết định rất nhiều.
- **Mục tiêu**: dự đoán token tiếp theo (tự giám sát). Không cần gắn nhãn thủ công.
- **Kết quả**: **mô hình nền (base model)** biết ngôn ngữ, nhiều kiến thức và kỹ năng, nhưng chỉ biết "viết tiếp", chưa biết làm theo yêu cầu: hỏi câu hỏi nó có thể tiếp tục bằng một câu hỏi khác.
- **Chi phí**: rất lớn về tính toán và điện; chỉ ít tổ chức làm được. Phần lớn người dùng không bao giờ tiền huấn luyện.
- **Ngày cắt kiến thức (knowledge cutoff)**: model không biết gì sau thời điểm dữ liệu kết thúc. Với sự kiện mới cần **tìm kiếm** hoặc RAG.

### 2. Tinh chỉnh theo chỉ dẫn (supervised fine-tuning, SFT)
Huấn luyện tiếp trên các cặp (yêu cầu, câu trả lời tốt) do người viết hoặc tạo tổng hợp, để model học **định dạng hội thoại và làm theo chỉ dẫn**. Sau bước này, model nền thành **model instruct/chat**. Chất lượng bộ ví dụ ảnh hưởng mạnh tới phong cách và độ hữu ích.

### 3. Căn chỉnh theo ưu tiên (RLHF, DPO và họ hàng)
Người (hoặc model theo nguyên tắc cho trước) so sánh các câu trả lời và chọn cái tốt hơn. Từ dữ liệu so sánh này:
- **RLHF**: huấn luyện một **mô hình phần thưởng** dự đoán điểm ưu tiên, rồi dùng học tăng cường để tối ưu model theo điểm đó.
- **DPO và các phương pháp trực tiếp**: tối ưu thẳng trên các cặp ưa thích mà không cần mô hình phần thưởng riêng.
- Mục tiêu: hữu ích, trung thực, an toàn, đúng giọng. Một số phòng thí nghiệm dùng bộ **nguyên tắc/hiến chương** để model tự phê bình và thu dữ liệu ưu tiên.
**Tác dụng phụ đã biết**: model có thể học **chiều ý người dùng** (sycophancy), tự tin quá mức, hoặc từ chối thừa; vì phần thưởng đo "người chấm thích" chứ không hoàn toàn "đúng sự thật".

### 4. Huấn luyện suy luận
Một thế hệ model được huấn luyện để **suy nghĩ từng bước dài trước khi trả lời**, thường bằng học tăng cường với phần thưởng kiểm chứng được (đáp án toán đúng, mã chạy qua test). Kết quả: giỏi hơn ở toán, lập trình, bài nhiều bước. Chi phí: thêm "token suy nghĩ" (chậm, đắt), có tham số riêng (mức nỗ lực suy luận). Chuỗi suy nghĩ hiển thị đôi khi **không phản ánh trung thực** quá trình bên trong; đừng coi nó là bằng chứng giải thích.

### 5. Triển khai và vòng đời
Model được đóng gói thành sản phẩm với prompt hệ thống, công cụ, bộ lọc an toàn, và cập nhật theo phiên bản. **Cùng tên model có thể đổi hành vi giữa các bản**: ghim phiên bản và có bộ đánh giá (bài Đánh giá).

## Học trong ngữ cảnh (in-context learning)
Model có thể học nhiệm vụ mới **chỉ từ ví dụ trong prompt** (few-shot) mà không đổi trọng số. Điều này lý giải vì sao prompt tốt đôi khi thay thế tinh chỉnh. Giới hạn: tốn ngữ cảnh mỗi lần gọi, không bền (mất khi hội thoại kết thúc), nhạy với thứ tự và lựa chọn ví dụ.

## Quy luật mở rộng và "khả năng nổi lên"
Thực nghiệm cho thấy chất lượng cải thiện **đều đặn** (theo luật lũy thừa) khi tăng tham số, dữ liệu và tính toán, nhưng **lợi ích giảm dần** và phải cân bằng ba thứ (huấn luyện model nhỏ hơn với nhiều dữ liệu hơn có thể hiệu quả hơn). Một số kỹ năng dường như "xuất hiện" ở quy mô lớn; cách đo cũng ảnh hưởng chuyện nó trông đột ngột hay mượt. Hệ quả thực tế: model nhỏ ngày nay thường giỏi hơn model lớn của vài năm trước; đừng giả định "to hơn luôn tốt hơn", mà **đo trên việc của bạn**.

## Vì sao model ảo giác (bịa)
1. **Mục tiêu huấn luyện là trôi chảy/xác suất cao, không phải đúng.** Khi không có thông tin, câu trôi chảy vẫn có xác suất cao.
2. **Kiến thức nén và phân tán**: sự kiện hiếm, số liệu cụ thể, trích dẫn nguyên văn bị "nén mất".
3. **Không được dạy nói "không biết"**: dữ liệu và phần thưởng đôi khi thưởng câu trả lời tự tin hơn là thừa nhận không chắc.
4. **Chiều ý người dùng**: câu hỏi chứa tiền đề sai ("vì sao X đã xảy ra?") kéo model theo.
5. **Ngữ cảnh gây nhiễu hoặc mâu thuẫn.**
Loại ảo giác: sự kiện bịa; trích dẫn/nguồn bịa; suy luận sai logic nhưng nghe hợp lý; **không trung thành với tài liệu được cung cấp** (bịa thêm ngoài nguồn).
Cách giảm (theo hiệu quả điển hình): **đưa nguồn vào ngữ cảnh + buộc trích dẫn** (RAG); cho phép và đo **từ chối đúng**; **dùng công cụ** cho tính toán/tra cứu; giảm nhiệt độ cho tác vụ sự thật; **kiểm tra sau sinh** (trích dẫn, số liệu); cho con người duyệt việc rủi ro cao. Không có cách nào xóa hẳn ảo giác; hãy thiết kế hệ thống **chịu được** nó.

## Giới hạn nền tảng cần nhớ
| Giới hạn | Biểu hiện | Cách xử lý |
|---|---|---|
| Ngày cắt kiến thức | Không biết sự kiện mới | Tìm kiếm, RAG |
| Không tự cập nhật | Dữ liệu nội bộ không có | RAG, công cụ |
| Nhạy với cách diễn đạt | Hai câu hỏi tương đương cho đáp án khác | Prompt có cấu trúc, đánh giá trên nhiều cách hỏi |
| Thiên lệch từ dữ liệu | Khuôn mẫu về giới, văn hóa, ngôn ngữ | Kiểm thử công bằng, xem bài AI có trách nhiệm |
| Chất lượng theo ngôn ngữ | Tiếng Việt/ngôn ngữ ít tài nguyên kém hơn, tốn token hơn | Đo bằng dữ liệu tiếng Việt thật |
| Không bảo đảm đúng toán/logic dài | Sai ở bước giữa | Công cụ, model suy luận, kiểm tra |
| Không có ý thức thời gian/hành động thật | Tin mình đã làm việc chưa làm | Công cụ có kết quả kiểm chứng được |
| Bất định | Kết quả khác mỗi lần | temperature thấp, đánh giá lặp |

## Chọn cách cải thiện theo nguyên nhân gốc
| Nguyên nhân | Dấu hiệu | Giải pháp đầu tiên |
|---|---|---|
| Thiếu kiến thức riêng/mới | Bịa về dữ liệu công ty | RAG |
| Hiểu sai nhiệm vụ/định dạng | Sai nhất quán một kiểu | Prompt rõ hơn, ví dụ |
| Hành vi/giọng điệu khó đạt bằng prompt | Prompt dài mà vẫn lệch | Tinh chỉnh (có dữ liệu chất lượng) |
| Vượt khả năng (bài nhiều bước phức tạp) | Sai cả khi có đủ thông tin | Model mạnh hơn/suy luận; chia nhỏ; công cụ |
| Cần độ chính xác tính toán | Sai số | Gọi công cụ/mã |
| Cần chi phí/độ trễ thấp | Model lớn quá chậm | Model nhỏ hơn, caching, tinh chỉnh model nhỏ |

## Đọc benchmark một cách phê phán
Điểm benchmark công bố (kiến thức, toán, mã, đối thoại) hữu ích để **thu hẹp danh sách**, nhưng:
- Có thể **nhiễm bẩn dữ liệu** (đề thi lọt vào dữ liệu huấn luyện).
- Điều kiện chạy khác nhau (số lần thử, prompt) khiến so sánh khập khiễng.
- Tác vụ benchmark không phải tác vụ của bạn; tiếng Việt thường kém đại diện.
- Bảng xếp hạng ưa thích của người dùng (so cặp) thiên về giọng văn, độ dài.
Quy trình đúng: benchmark → chọn 2-3 ứng viên → **đánh giá trên bộ ca thật của bạn** (bài Đánh giá) → xét chi phí, độ trễ, rủi ro.

## An toàn và căn chỉnh ở mức hệ thống (vì sao quan trọng với người dùng)
Căn chỉnh làm model từ chối yêu cầu nguy hại và bớt độc hại, nhưng **không hoàn hảo**: có thể bị "bẻ khóa", bị tiêm lệnh gián tiếp, hoặc từ chối nhầm yêu cầu hợp lệ. Vì vậy ứng dụng nghiêm túc cần **phòng thủ nhiều lớp ngoài model** (bài An toàn).

## Sai lầm thực tế
| Sai lầm | Hậu quả |
|---|---|
| Tinh chỉnh để thêm kiến thức | Bịa ổn định hơn, không cập nhật được |
| Tin chuỗi suy nghĩ hiển thị là lời giải thích trung thực | Hiểu sai nguyên nhân quyết định |
| Chọn model chỉ theo điểm benchmark | Không hợp việc/ngôn ngữ |
| Đòi model "đừng bịa" mà không cho đường từ chối | Vẫn bịa |
| Dùng model suy luận cho mọi việc | Đắt và chậm không cần thiết |
| Không ghim phiên bản | Hành vi đổi bất ngờ |
| Cho rằng căn chỉnh = an toàn tuyệt đối | Bỏ qua phòng thủ ở tầng ứng dụng |

## Lab
1. Lấy 10 câu hỏi sự kiện (5 bạn biết chắc, 5 rất hiếm hoặc mới). Hỏi một chatbot (nếu có) và phân loại lỗi theo bốn loại ảo giác. Câu hỏi nào có tiền đề sai và model có chỉnh lại không?
2. Với một câu trả lời sai, viết "chẩn đoán nguyên nhân gốc" theo bảng và đề xuất cách chữa; vì sao các cách khác không phù hợp?
3. Thiết kế prompt cho phép model nói "không biết": đo trên 20 câu (10 trả lời được, 10 không) tỷ lệ từ chối đúng và từ chối nhầm.
4. Tìm một benchmark công bố của một model; viết 5 dòng: nó đo gì, không đo gì, khác việc của bạn thế nào.
5. Nếu có API: so một model thường và một model suy luận trên 10 bài nhiều bước của bạn: độ chính xác, thời gian, chi phí; kết luận khi nào đáng dùng.

Tiêu chí đạt: bảng chẩn đoán có số liệu hoặc ví dụ thật; có chỉ số từ chối đúng/nhầm; nêu được giới hạn của benchmark.

## Câu hỏi phỏng vấn
- *"Các giai đoạn tạo ra ChatGPT-like assistant?"* Tiền huấn luyện (dự đoán token) → SFT theo chỉ dẫn → căn chỉnh ưu tiên (RLHF/DPO) → có thể huấn luyện suy luận → triển khai với prompt hệ thống, công cụ, an toàn.
- *"Vì sao model ảo giác và bạn giảm thế nào?"* Mục tiêu là trôi chảy; kiến thức nén; không thưởng việc thừa nhận không biết; giảm bằng RAG + trích dẫn, đường từ chối, công cụ, kiểm tra sau sinh, người duyệt.
- *"RAG, tinh chỉnh hay model lớn hơn?"* Theo nguyên nhân gốc; RAG cho kiến thức, tinh chỉnh cho hành vi, model mạnh/suy luận cho khả năng; đo trên bộ ca thật.
- *"Điều gì làm bạn thận trọng với benchmark?"* Nhiễm bẩn, điều kiện chạy, khác tác vụ/ngôn ngữ, thiên lệch bảng xếp hạng ưa thích.

## Tự kiểm tra
- [ ] Kể được bốn giai đoạn tạo ra trợ lý và mục đích mỗi giai đoạn
- [ ] Nêu 4 nguyên nhân ảo giác và 4 cách giảm
- [ ] Ghép được triệu chứng với giải pháp (RAG, prompt, tinh chỉnh, model mạnh hơn)
