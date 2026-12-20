---
title: LLM được tạo ra thế nào - huấn luyện, căn chỉnh, suy luận, ảo giác và giới hạn
week: 1
session: Lý thuyết nền - tự biên soạn
official: no
---
## Mục tiêu học tập
- Mô tả các giai đoạn tạo ra một trợ lý AI: pretraining (học từ lượng văn bản khổng lồ), SFT (dạy làm theo yêu cầu), alignment (dạy trả lời theo hướng con người ưa thích) và, với một số model, huấn luyện khả năng suy luận.
- Giải thích vì sao model **ảo giác** (hallucination: tự tin nói điều sai hoặc bịa) và các giới hạn sẵn có: không biết sự kiện sau một ngày nhất định, thiên lệch, đổi cách hỏi là đổi đáp án.
- Hiểu ba khái niệm: model suy luận (reasoning model, nghĩ nhiều bước trước khi trả lời), in-context learning (học từ ví dụ ngay trong prompt) và scaling law (quy luật: model càng to, dữ liệu càng nhiều thì càng giỏi, nhưng tăng chậm dần). Hiểu vừa đủ để ra quyết định.
- Chọn giữa sửa prompt, dùng RAG, tinh chỉnh (fine-tuning) hay đổi sang model mạnh hơn, dựa trên nguyên nhân thật của lỗi.
- Biết đánh giá model và đọc điểm benchmark (bảng điểm thi chung giữa các model) một cách tỉnh táo, không tin mù quáng.

## Bối cảnh thực tế
Khi trợ lý trả lời sai, câu hỏi hữu ích không phải "AI này dở quá?" mà là "**lỗi này do đâu?**". Có thể do model thiếu kiến thức, hiểu sai yêu cầu, bịa vì không được dạy cách nói "tôi không biết", hoặc câu hỏi vượt quá khả năng của nó. Mỗi nguyên nhân có cách sửa khác nhau. Biết model được tạo ra như thế nào sẽ giúp bạn đoán đúng nguyên nhân.

## Các giai đoạn tạo ra một trợ lý
### 1. Tiền huấn luyện (pretraining)
- **Dữ liệu**: lượng văn bản khổng lồ (đôi khi cả ảnh và âm thanh) lấy từ web, sách, mã nguồn, dữ liệu có bản quyền được cấp phép hoặc dữ liệu do máy tạo. Chất lượng dữ liệu quyết định rất nhiều: lọc bỏ rác, xóa bản trùng, và pha trộn hợp lý giữa các ngôn ngữ và mã nguồn.
- **Mục tiêu**: đoán token tiếp theo trong câu. Vì đáp án chính là phần văn bản có sẵn nên không cần người gắn nhãn (cách học này gọi là *self-supervised*, tự giám sát).
- **Kết quả**: một **base model** (mô hình nền) biết ngôn ngữ và có nhiều kiến thức, nhưng chỉ biết "viết tiếp" văn bản, chưa biết làm theo yêu cầu. Ví dụ bạn hỏi một câu, nó có thể viết tiếp bằng một câu hỏi khác thay vì trả lời.
- **Chi phí**: rất lớn (máy tính và điện), chỉ một số ít tổ chức làm được. Hầu hết chúng ta không bao giờ tự pretrain một model.
- **Knowledge cutoff** (ngày cắt kiến thức): model không biết gì về những chuyện xảy ra sau thời điểm dữ liệu huấn luyện kết thúc. Với sự kiện mới, cần cho model **tìm kiếm** trên web hoặc dùng RAG.

### 2. Tinh chỉnh theo chỉ dẫn (supervised fine-tuning, SFT)
Huấn luyện tiếp model trên các cặp (yêu cầu, câu trả lời tốt) do người viết hoặc do máy tạo, để model học **cách trò chuyện và làm theo chỉ dẫn**. Sau bước này, base model trở thành **model instruct/chat** (model biết nghe lời, dùng để trò chuyện). Bộ ví dụ càng tốt thì model càng hữu ích và có phong cách tốt hơn.

### 3. Căn chỉnh theo ưu tiên (RLHF, DPO và họ hàng)
Người (hoặc một model khác làm theo bộ nguyên tắc cho trước) đọc hai câu trả lời và chọn câu tốt hơn. Từ các lượt so sánh đó có hai cách dạy model:
- **RLHF** (học tăng cường từ phản hồi của người): trước hết huấn luyện một **reward model** (mô hình chấm điểm) để đoán câu nào được ưa thích, sau đó điều chỉnh model chính để được điểm cao nhất, giống như thưởng khi làm tốt.
- **DPO** và các phương pháp tương tự: dạy thẳng model từ các cặp "câu tốt, câu kém" mà không cần model chấm điểm riêng. Đơn giản và rẻ hơn.
- Mục tiêu: model hữu ích, trung thực, an toàn và đúng giọng điệu. Một số phòng nghiên cứu dùng một bộ **nguyên tắc** (giống một bản hiến chương) để model tự nhận xét câu trả lời của chính mình và tạo dữ liệu so sánh.
**Tác dụng phụ đã biết**: model có thể học cách **chiều lòng người dùng** (*sycophancy*, hay nịnh), nói quá tự tin, hoặc từ chối những yêu cầu hợp lệ. Lý do là điểm thưởng đo "người chấm có thích không", chứ không đo hoàn toàn "có đúng sự thật không".

### 4. Huấn luyện suy luận
Một thế hệ model mới được huấn luyện để **nghĩ từng bước, khá dài, trước khi trả lời**. Cách dạy thường là học tăng cường với phần thưởng có thể kiểm chứng tự động (đáp án toán đúng, code chạy qua được test). Kết quả: giỏi hơn hẳn ở toán, lập trình và các bài nhiều bước. Đổi lại: model tốn thêm "token suy nghĩ" nên chậm hơn và đắt hơn, và thường có tham số riêng để chọn mức nỗ lực suy luận. Lưu ý: phần "suy nghĩ" hiển thị đôi khi **không phản ánh đúng** điều đang diễn ra bên trong model, nên đừng xem nó là lời giải thích đáng tin cậy.

### 5. Triển khai và vòng đời
Model được đóng gói thành sản phẩm, kèm system prompt, công cụ, bộ lọc an toàn, và được cập nhật theo phiên bản. **Cùng một tên model nhưng khác bản có thể cư xử khác nhau**, vì vậy hãy cố định (pin) phiên bản đang dùng và có bộ đánh giá để kiểm tra khi nâng cấp (xem bài Đánh giá).

## Học trong ngữ cảnh (in-context learning)
Model có thể làm một nhiệm vụ mới **chỉ nhờ vài ví dụ viết ngay trong prompt** (gọi là few-shot), mà không cần huấn luyện lại. Vì vậy một prompt tốt đôi khi thay được việc tinh chỉnh. Hạn chế: ví dụ chiếm chỗ trong ngữ cảnh ở mỗi lần gọi, model không nhớ sau khi cuộc trò chuyện kết thúc, và kết quả phụ thuộc vào thứ tự cũng như cách chọn ví dụ.

## Scaling law (quy luật mở rộng) và khả năng "tự nổi lên"
Thực nghiệm cho thấy khi tăng số tham số, lượng dữ liệu và sức tính toán thì chất lượng model tăng **đều đặn**, nhưng **mức tăng nhỏ dần**. Ba yếu tố này cần cân đối với nhau: đôi khi một model nhỏ hơn được học nhiều dữ liệu hơn lại hiệu quả hơn. Một số kỹ năng dường như "đột ngột xuất hiện" khi model đủ lớn (*emergent abilities*), nhưng cách bạn đo cũng làm nó trông đột ngột hay êm. Kết luận thực tế: model nhỏ hiện nay thường giỏi hơn model lớn của vài năm trước. Đừng mặc định "to hơn là tốt hơn"; hãy **đo trên chính công việc của bạn**.

## Vì sao model ảo giác (bịa)
1. **Model được dạy để viết trôi chảy, không phải để viết đúng.** Khi không có thông tin, một câu trôi chảy nhưng sai vẫn có xác suất cao.
2. **Kiến thức bị "nén"**: sự kiện hiếm, con số cụ thể, câu trích nguyên văn rất dễ bị mất chi tiết khi được nén vào các trọng số.
3. **Chưa được dạy nói "tôi không biết"**: trong dữ liệu và điểm thưởng, câu trả lời tự tin đôi khi được chấm cao hơn câu thừa nhận không chắc.
4. **Chiều theo người hỏi**: nếu câu hỏi chứa tiền đề sai ("vì sao X đã xảy ra?" trong khi X chưa từng xảy ra), model dễ đi theo tiền đề đó.
5. **Ngữ cảnh gây nhiễu hoặc tự mâu thuẫn.**
Các dạng ảo giác hay gặp: bịa sự kiện; bịa trích dẫn hoặc nguồn; lập luận nghe hợp lý nhưng sai logic; **không bám sát tài liệu được đưa vào** (tự thêm điều không có trong tài liệu).
Cách giảm (xếp theo mức hiệu quả thường gặp): **đưa nguồn vào prompt và bắt buộc trích dẫn** (RAG); cho phép model từ chối khi không đủ thông tin và đo tỷ lệ từ chối đúng; **dùng công cụ** cho việc tính toán và tra cứu; hạ `temperature` với các tác vụ cần đúng sự thật; **kiểm tra sau khi sinh** (trích dẫn có thật không, số liệu có khớp không); để người duyệt lại những việc rủi ro cao. Không có cách nào xóa hẳn ảo giác, nên hãy thiết kế hệ thống sao cho **vẫn an toàn khi model sai**.

## Giới hạn nền tảng cần nhớ
| Giới hạn | Biểu hiện | Cách xử lý |
|---|---|---|
| Ngày cắt kiến thức | Không biết sự kiện mới | Cho model tìm kiếm hoặc dùng RAG |
| Không tự cập nhật | Không có dữ liệu nội bộ của bạn | RAG, công cụ |
| Nhạy với cách diễn đạt | Hai câu hỏi cùng ý nhưng đáp án khác nhau | Prompt có cấu trúc rõ, đánh giá bằng nhiều cách hỏi |
| Thiên lệch từ dữ liệu | Nói theo định kiến về giới, văn hóa, ngôn ngữ | Kiểm tra tính công bằng, xem bài AI có trách nhiệm |
| Chất lượng theo ngôn ngữ | Tiếng Việt/ngôn ngữ ít tài nguyên kém hơn, tốn token hơn | Đo bằng dữ liệu tiếng Việt thật |
| Không bảo đảm đúng với toán hoặc lập luận dài | Sai ở một bước giữa chừng | Dùng công cụ, model suy luận, và bước kiểm tra |
| Không thực sự "làm" việc ngoài đời | Nói "tôi đã gửi email" trong khi chưa gửi | Dùng công cụ trả về kết quả mà code có thể kiểm tra |
| Kết quả không cố định | Mỗi lần chạy ra một kiểu | `temperature` thấp, và đánh giá bằng cách chạy lặp nhiều lần |

## Chọn cách cải thiện theo nguyên nhân gốc
| Nguyên nhân | Dấu hiệu | Giải pháp đầu tiên |
|---|---|---|
| Thiếu kiến thức riêng hoặc mới | Bịa về dữ liệu của công ty | RAG |
| Hiểu sai nhiệm vụ hoặc định dạng | Luôn sai theo cùng một kiểu | Viết prompt rõ hơn, thêm ví dụ |
| Cách cư xử hoặc giọng điệu khó đạt bằng prompt | Prompt đã rất dài mà vẫn lệch | Tinh chỉnh (cần dữ liệu tốt) |
| Vượt khả năng (bài nhiều bước phức tạp) | Vẫn sai dù đã có đủ thông tin | Model mạnh hơn hoặc model suy luận; chia nhỏ bài; dùng công cụ |
| Cần tính toán chính xác | Con số bị lệch | Cho gọi công cụ hoặc chạy code |
| Cần rẻ và nhanh | Model lớn quá chậm và đắt | Model nhỏ hơn, caching, hoặc tinh chỉnh một model nhỏ |

## Đọc benchmark một cách phê phán
Điểm benchmark do hãng công bố (kiến thức, toán, code, hội thoại) hữu ích để **thu hẹp danh sách model cần thử**, nhưng cần lưu ý:
- Có thể bị **nhiễm dữ liệu** (data contamination): đề thi vô tình nằm trong dữ liệu huấn luyện nên model "thuộc bài".
- Mỗi nơi chạy theo điều kiện khác nhau (số lần thử, cách viết prompt) nên so sánh giữa các bảng điểm không công bằng.
- Bài thi của benchmark không phải việc của bạn, và tiếng Việt thường ít được đưa vào.
- Bảng xếp hạng dựa trên việc người dùng chọn câu trả lời họ thích hơn thường nghiêng về câu trả lời dài hoặc văn phong dễ nghe.
Cách làm đúng: xem benchmark, chọn 2-3 model, rồi **đánh giá chúng trên bộ câu hỏi thật của bạn** (bài Đánh giá), và cân nhắc thêm chi phí, tốc độ, rủi ro.

## An toàn và căn chỉnh ở mức hệ thống (vì sao quan trọng với người dùng)
Bước căn chỉnh giúp model từ chối yêu cầu nguy hại và bớt nói điều độc hại, nhưng **không hoàn hảo**: model vẫn có thể bị "bẻ khóa" (jailbreak, tìm cách lách quy tắc), bị chèn lệnh gián tiếp qua nội dung bên ngoài (prompt injection), hoặc từ chối nhầm yêu cầu hợp lệ. Vì vậy ứng dụng nghiêm túc cần **nhiều lớp bảo vệ nằm ngoài model** (xem bài An toàn).

## Sai lầm thực tế
| Sai lầm | Hậu quả |
|---|---|
| Dùng tinh chỉnh để "nhồi" kiến thức mới | Model vẫn bịa, chỉ là bịa nhất quán hơn, và không cập nhật dễ dàng được |
| Tin phần "suy nghĩ" hiển thị là lời giải thích thật | Hiểu sai vì sao model ra quyết định |
| Chọn model chỉ vì điểm benchmark cao | Không hợp với việc hoặc ngôn ngữ của bạn |
| Chỉ dặn model "đừng bịa" mà không cho nó cách nói "không đủ thông tin" | Model vẫn bịa |
| Dùng model suy luận cho mọi việc | Đắt và chậm một cách không cần thiết |
| Không cố định phiên bản model | Hành vi đổi bất ngờ khi nhà cung cấp cập nhật |
| Cho rằng đã căn chỉnh nghĩa là an toàn tuyệt đối | Bỏ qua lớp bảo vệ trong ứng dụng |

## Lab
1. Lấy 10 câu hỏi sự kiện (5 bạn biết chắc, 5 rất hiếm hoặc mới). Hỏi một chatbot (nếu có) và phân loại các lỗi theo bốn dạng ảo giác ở trên. Với câu hỏi có tiền đề sai, model có sửa lại cho bạn không?
2. Với một câu trả lời sai, viết "chẩn đoán nguyên nhân gốc" theo bảng và đề xuất cách chữa; vì sao các cách khác không phù hợp?
3. Thiết kế prompt cho phép model nói "không biết": đo trên 20 câu (10 trả lời được, 10 không) tỷ lệ từ chối đúng và từ chối nhầm.
4. Tìm một benchmark công bố của một model; viết 5 dòng: nó đo gì, không đo gì, khác việc của bạn thế nào.
5. Nếu có API: so một model thường và một model suy luận trên 10 bài nhiều bước của bạn: độ chính xác, thời gian, chi phí; kết luận khi nào đáng dùng.

Tiêu chí đạt: bảng chẩn đoán có số liệu hoặc ví dụ thật; có chỉ số từ chối đúng/nhầm; nêu được giới hạn của benchmark.

## Câu hỏi phỏng vấn
- *"Một trợ lý giống ChatGPT được tạo ra qua những giai đoạn nào?"* Pretraining (học đoán token tiếp theo), rồi SFT (học làm theo chỉ dẫn), rồi alignment (RLHF hoặc DPO, học trả lời theo hướng người dùng ưa thích), có thể thêm huấn luyện suy luận, cuối cùng là triển khai kèm system prompt, công cụ và lớp an toàn.
- *"Vì sao model ảo giác và bạn giảm thế nào?"* Vì model được dạy để viết trôi chảy, kiến thức bị nén nên mất chi tiết, và việc thừa nhận không biết thường không được thưởng. Cách giảm: RAG kèm trích dẫn, cho phép từ chối, dùng công cụ, kiểm tra sau khi sinh, và có người duyệt.
- *"RAG, tinh chỉnh hay model lớn hơn?"* Tùy nguyên nhân: thiếu kiến thức thì dùng RAG, muốn đổi cách cư xử thì tinh chỉnh, thiếu năng lực thì dùng model mạnh hoặc model suy luận. Luôn đo trên bộ câu hỏi thật.
- *"Điều gì làm bạn thận trọng với benchmark?"* Dữ liệu bị nhiễm, điều kiện chạy khác nhau, bài thi khác việc thật và khác ngôn ngữ, và bảng xếp hạng theo sở thích người dùng bị lệch.

## Tự kiểm tra
- [ ] Kể được bốn giai đoạn tạo ra trợ lý và mục đích mỗi giai đoạn
- [ ] Nêu 4 nguyên nhân ảo giác và 4 cách giảm
- [ ] Ghép được triệu chứng với giải pháp (RAG, prompt, tinh chỉnh, model mạnh hơn)
