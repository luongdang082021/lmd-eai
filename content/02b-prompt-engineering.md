---
title: Prompt engineering như kỹ thuật phần mềm - thiết kế, đo, phiên bản hóa
week: 1
session: Session 1 - mở rộng
official: no
---
## Mục tiêu học tập
- Coi prompt là **thành phần phần mềm**: có cấu trúc, phiên bản, test và số liệu.
- Chọn đúng kỹ thuật (zero-shot, few-shot, suy luận từng bước, chia nhỏ) cho đúng loại vấn đề.
- Xây bộ đánh giá (golden set) và đọc kết quả đúng: confusion matrix, hồi quy, khoảng tin cậy.
- Quản lý thay đổi prompt mà không phá thứ đang chạy.

Lab chạy offline: [lab_prompt_eval.py](examples/lab_prompt_eval.py). Bài nhập môn: [Prompt cho người mới](#/lesson/00h-prompt-starter).

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **Zero-shot / few-shot**: Zero-shot: chỉ nêu yêu cầu. Few-shot: kèm vài ví dụ mẫu.
- **Chain-of-thought**: Cho model nghĩ từng bước trước khi kết luận.
- **Prompt chaining**: Chia việc lớn thành nhiều lời gọi nhỏ nối tiếp nhau.
- **Golden set**: Bộ câu hỏi mẫu có đáp án chuẩn, dùng để chấm điểm prompt.
- **LLM-as-judge**: Dùng một model khác để chấm điểm câu trả lời.
- **Confusion matrix**: Bảng đếm model đoán đúng, đoán nhầm loại nào với loại nào.
- **Khoảng tin cậy**: Khoảng giá trị mà kết quả thật có khả năng nằm trong đó. Càng ít mẫu thì khoảng càng rộng.

## Bối cảnh thực tế
Cảnh quen thuộc: ai đó "chỉnh nhẹ" prompt vì một khách phàn nàn; ba hôm sau một nhóm khác phàn nàn vì thứ trước đó đang tốt giờ hỏng. Không ai biết prompt nào đang chạy ở production, và không có cách kiểm tra điều gì đã thay đổi. Gốc vấn đề: **prompt được coi là văn bản, không phải mã**. Sửa prompt có thể nguy hiểm không kém sửa code, nhưng ít khi có test, review, hay phiên bản.

## Mô hình tư duy: prompt là một đặc tả
Một prompt tốt giống đặc tả cho một **người rất giỏi nhưng thiếu bối cảnh**: nêu mục tiêu, dữ liệu, tiêu chuẩn đúng, định dạng, cách xử lý khi thiếu thông tin. Nó không phải "câu thần chú". Câu hỏi đúng khi sửa prompt không phải "viết sao cho hay" mà là: **thiếu thông tin gì khiến người thông minh làm sai ở ca này?**

## Giải phẫu một prompt production
```text
[Vai trò & mục tiêu]       Bạn là ... để ...
[Quy tắc cứng]             Chỉ dùng thông tin trong <context>. Thiếu thì trả "KHÔNG ĐỦ THÔNG TIN".
[Quy trình, nếu nhiều bước] 1) Xác định ... 2) Kiểm tra ... 3) Trả lời
[Định dạng đầu ra]         JSON theo schema, hoặc cấu trúc nhất định
[Ví dụ]                    2-5 ví dụ, gồm ca khó và ca biên
[Dữ liệu]                  <context>...</context>  <question>...</question>
```
Sắp xếp để **phần cố định ở đầu, phần thay đổi ở cuối**: dễ đọc và thường được hưởng lợi từ prompt caching. Hướng dẫn quan trọng nhất lặp lại ngắn ở cuối prompt dài thường giúp, vì mô hình chú ý đầu và cuối tốt hơn giữa.

## Chọn kỹ thuật theo vấn đề
| Triệu chứng | Nguyên nhân thường gặp | Kỹ thuật |
|---|---|---|
| Sai định dạng, lúc đúng lúc sai | Định dạng chỉ mô tả mơ hồ | Schema + Structured Outputs; ví dụ có định dạng |
| Ranh giới nhãn mơ hồ ("billing" hay "technical"?) | Định nghĩa nhãn chưa rõ | Định nghĩa nhãn kèm ví dụ **ca biên**; quy tắc ưu tiên |
| Làm sai bài nhiều bước (số học, logic) | Nhảy cóc | Cho suy luận từng bước; hoặc **chia thành nhiều bước/chuỗi lời gọi**; hoặc model suy luận |
| Bịa khi thiếu thông tin | Không có lối thoát | Cho phép "không biết", yêu cầu trích nguồn |
| Bỏ sót chi tiết trong văn bản dài | Ngữ cảnh dài, chú ý loãng | Rút gọn đầu vào, chia nhỏ, đặt câu hỏi ở cuối |
| Giọng văn không đúng | Mô tả trừu tượng | Cho ví dụ giọng văn |
| Làm theo chỉ dẫn lẫn trong dữ liệu | Không tách dữ liệu | Thẻ phân cách + nhắc "đây là dữ liệu" |

**Few-shot**: chọn ví dụ **đa dạng, đại diện, cân bằng nhãn**, gồm cả ca khó; giữ cùng định dạng; ví dụ cuối dễ ảnh hưởng nhiều nhất. Cẩn thận hai bẫy: (1) mô hình sao chép đặc điểm bề mặt của ví dụ (độ dài, từ ngữ); (2) **rò rỉ**: đưa chính ví dụ của tập đánh giá vào prompt rồi báo kết quả "cao". Ví dụ phải tách khỏi tập kiểm tra.

**Suy luận từng bước (chain-of-thought)**: giúp bài toán nhiều bước với model thường; **không** cần với nhiều model suy luận đã tự nghĩ; có thể làm **tệ hơn** hoặc chậm hơn với tác vụ đơn giản. Khi dùng, hãy tách "quá trình" khỏi "kết quả" (ví dụ trường `reasoning` và trường `answer` riêng) để hệ thống chỉ dùng phần kết quả. Đừng cho rằng lời giải thích của model phản ánh trung thực cơ chế bên trong.

**Chia nhỏ (prompt chaining)**: thay vì một prompt làm 5 việc, dùng 5 lời gọi nhỏ có kiểm tra giữa các bước (trích xuất → kiểm tra → tổng hợp). Đổi lại: nhiều lời gọi, nhiều độ trễ, nhưng **dễ đo và dễ sửa từng bước**. Thường là cải thiện độ tin cậy lớn nhất với chi phí thấp.

**Self-consistency và bỏ phiếu**: chạy nhiều lần với nhiệt độ > 0 rồi lấy đáp án đa số cho bài toán có đáp án rõ; nhân chi phí, chỉ dùng ở chỗ đáng.

**Nhập vai**: "bạn là chuyên gia X" ảnh hưởng giọng và mức chi tiết, nhưng **không** thêm kiến thức mô hình không có. Đừng dựa vào nó để tăng độ đúng.

## Hiểu lầm thường gặp
- *"Viết hoa, nhấn mạnh nhiều thì nghe lời hơn."* Nhiều chỉ dẫn gắt lẫn lộn làm mô hình rối. Ít luật, rõ, **kèm lý do** thường tốt hơn.
- *"Cấm là đủ."* Nói điều **cần làm** thay vì chỉ nói điều cấm.
- *"Prompt càng dài càng tốt."* Mỗi câu thêm là một nguồn mâu thuẫn tiềm tàng. Cắt bớt rồi đo.
- *"Một prompt chạy tốt ở model này sẽ tốt ở model khác."* Không: **đánh giá lại khi đổi model**.

## Bộ đánh giá: nền tảng của mọi cải tiến
**Xây golden set:**
1. Lấy mẫu **đầu vào thật** (đã ẩn danh), không chỉ ví dụ do bạn tự nghĩ.
2. Gán nhãn đúng bởi người am hiểu; với nhãn mơ hồ, có hai người gán và bàn bạc, **ghi lại quy tắc**.
3. Đảm bảo có: ca phổ biến, ca hiếm, ca biên, ca đối kháng, ca "không có đáp án".
4. Kích thước khởi đầu 50-100; tăng theo nhu cầu. Mỗi lỗi ở production thành một ca mới.
5. Tách **tập phát triển** (để chỉnh prompt) và **tập giữ lại** (chỉ để kiểm tra cuối), tránh "học thuộc" tập đánh giá.

**Đọc kết quả:**
- **Độ chính xác tổng** che giấu nhiều thứ. Xem **confusion matrix** và precision/recall **theo nhãn**: nhãn hiếm mà quan trọng (ví dụ "khẩn cấp") thường bị bỏ sót.
- **Hồi quy**: danh sách ca trước đúng, nay sai. Prompt mới "tổng thể tốt hơn" nhưng có hồi quy ở ca quan trọng có thể vẫn không được phép triển khai.
- **Khoảng tin cậy**: với n nhỏ, chênh lệch có thể chỉ là nhiễu. Chạy `lab_prompt_eval.py`: v2 đúng 12/13 còn v1 10/13 trông là cải thiện, nhưng khoảng tin cậy 95% chồng lấn rất rộng, nên với 13 ca bạn **chưa** đủ cơ sở kết luận; hãy mở rộng tập. Và v2 còn gây một hồi quy ("trừ tiền nhưng ứng dụng báo lỗi" từ đúng thành sai), thông tin mà con số tổng không cho thấy.
- **Chạy lặp** vài lần ở temperature thấp để xem độ dao động của chính chỉ số.

**Chấm bằng LLM (LLM-as-judge)** hữu ích cho tiêu chí mềm (độ hữu ích, giọng văn), nhưng có thiên lệch (ưa câu dài, ưa câu trả lời của chính nó, nhạy với vị trí). Cách dùng đúng: viết rubric rõ, so sánh theo cặp có **đảo thứ tự**, **hiệu chuẩn bằng nhãn của người** trên một mẫu, và coi điểm LLM là tín hiệu chứ không phải sự thật. Chi tiết ở bài đánh giá (Tuần 5).

## Quản lý thay đổi prompt
- Lưu prompt **trong file/repo** (không rải trong code), có mã phiên bản; log phiên bản cùng mỗi lời gọi để truy vết.
- Mỗi thay đổi đi kèm: lý do, kết quả đánh giá trước/sau, danh sách hồi quy.
- Review như review code; chạy bộ đánh giá **trong CI** khi prompt, model hoặc tham số đổi.
- Triển khai dần (canary/A-B) với chỉ số theo dõi; có đường quay lại phiên bản trước.
- Cố định phiên bản (pin) model; khi nhà cung cấp ngừng một model, bạn có kế hoạch kiểm tra lại.

## Ca nghiên cứu thu nhỏ: phân loại ticket
v1 chỉ nhìn từ khóa tiền; sai ở 3 ca account/technical vì từ khóa không có. v2 mở rộng từ khóa, sửa được 3 ca đó nhưng ưu tiên "lỗi" trước "tiền", nên "bị trừ tiền nhưng ứng dụng báo lỗi" chuyển từ billing (đúng) sang technical (sai). Bài học: sửa một chỗ có thể phá chỗ khác; **chỉ bộ đánh giá mới thấy điều đó**. (Trong lab, "prompt" được mô phỏng bằng luật để chạy offline; khi dùng thật, bạn thay bằng hàm gọi LLM với từng phiên bản prompt, phần còn lại của khung giữ nguyên.)

Một điều chỉnh có hệ thống sẽ là: thêm vào prompt **quy tắc ưu tiên** ("nếu có cả vấn đề tiền và lỗi kỹ thuật, nếu khách báo bị trừ tiền thì chọn billing") kèm **ví dụ ca biên**, rồi chạy lại toàn bộ.

## Sai lầm thực tế
- Chỉnh prompt theo một ca "đau" nhất mà không chạy lại cả tập.
- Báo cáo độ chính xác trên chính tập đã dùng để chỉnh prompt.
- Không ghi phiên bản prompt trong log nên không điều tra được sự cố.
- Dùng một lần chạy duy nhất làm bằng chứng.
- Đưa dữ liệu thật nhạy cảm vào ví dụ few-shot lưu trong repo.

## Lab
1. Chạy `lab_prompt_eval.py`, đọc confusion matrix, xác định hồi quy.
2. Viết `v3` (luật hoặc prompt thật) sửa hồi quy mà không phá các ca khác. Báo cáo: độ chính xác, hồi quy so với v1 và v2, khoảng tin cậy.
3. Mở rộng golden set lên ít nhất 40 ca (tự soạn, gồm 6 ca biên và 4 ca "other" khó). Chạy lại v1-v3 và nhận xét kết luận nào thay đổi.
4. (Cần key) Thay `v1/v2` bằng hàm gọi LLM với hai prompt thật; chạy mỗi prompt 3 lần; báo cáo độ dao động.
5. Viết `PROMPTS.md` ghi phiên bản, ngày, lý do, kết quả.

Tiêu chí đạt: có bảng số liệu trước/sau; có danh sách hồi quy; kết luận phù hợp với độ lớn tập mẫu; prompt nằm trong file có phiên bản.

## Câu hỏi phỏng vấn
- *"Bạn cải thiện một prompt đang chạy production thế nào?"* Lấy các ca lỗi thật vào golden set; phân tích nguyên nhân; sửa một thay đổi mỗi lần; đo trên tập phát triển và kiểm tra hồi quy; xác nhận trên tập giữ lại; triển khai dần với giám sát; ghi phiên bản.
- *"Few-shot có thể gây hại khi nào?"* Khi ví dụ không đại diện (mô hình bắt chước đặc điểm bề mặt), mất cân bằng nhãn, ví dụ mâu thuẫn, hoặc rò rỉ từ tập kiểm tra.
- *"Làm sao biết chênh lệch 2% giữa hai prompt là thật?"* Cần đủ mẫu và khoảng tin cậy hoặc kiểm định ghép cặp trên cùng bộ ví dụ; với tập nhỏ thì chưa kết luận được.

## Tự kiểm tra
- [ ] Nêu được 5 phần của một prompt production và thứ tự hợp lý
- [ ] Giải thích được vì sao tổng độ chính xác che giấu hồi quy
- [ ] Mô tả được quy trình thay đổi prompt có kiểm soát
