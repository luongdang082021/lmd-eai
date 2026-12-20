---
title: Đánh giá và quan sát hệ thống LLM - golden set, LLM-làm-giám-khảo, giám sát
week: 5
session: Tự đề xuất
official: no
---
## Mục tiêu học tập
- Xây **golden set** và quy trình đánh giá lặp lại được cho hệ thống LLM/RAG/agent.
- Chọn metric phù hợp (chính xác, faithfulness, truy xuất, quỹ đạo agent) và **báo cáo có khoảng tin cậy**.
- Dùng **LLM-làm-giám-khảo** đúng cách và biết giới hạn của nó.
- Thiết lập quan sát (log, trace, chi phí) và vòng phản hồi từ production về bộ đánh giá.

Mã: [lab_prompt_eval.py](examples/lab_prompt_eval.py), [lab_rag_eval.py](examples/lab_rag_eval.py), [lab_retrieval_metrics.py](examples/lab_retrieval_metrics.py).

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **Golden set**: Bộ câu hỏi mẫu có đáp án chuẩn.
- **Regression**: Lỗi cũ quay lại sau khi sửa chỗ khác.
- **LLM-as-judge**: Dùng model khác để chấm điểm.
- **Observability**: Khả năng nhìn thấy hệ thống đang làm gì: log, số đo, dấu vết.
- **Faithfulness / context precision / context recall**: Ba cách chấm một hệ RAG: có bám nguồn không, tài liệu tìm được có đúng chỗ không, có tìm đủ không.
- **Khoảng tin cậy**: Mức dao động của kết quả đo; ít mẫu thì dao động lớn.

## Bối cảnh thực tế
Điều phân biệt kỹ sư LLM giỏi với người "thử vài câu thấy ổn" là **đo lường**. Hệ thống LLM không có kết quả đúng/sai tuyệt đối như hàm thông thường, nên không có đo lường thì mọi thay đổi (prompt mới, model mới, chunk mới) là cược. Đa số sự cố production đến từ thay đổi "chắc là tốt hơn" mà không ai kiểm chứng.

## Mô hình tư duy
Ba tầng đánh giá, từ rẻ đến đắt:
1. **Kiểm tra xác định (code)**: schema hợp lệ, nhãn thuộc danh sách, trích dẫn tồn tại, không lộ PII, độ dài. Chạy trên mọi lần gọi, kể cả production.
2. **Đánh giá có đáp án (golden set)**: so với đáp án chuẩn do người duyệt. Chạy mỗi lần đổi hệ thống (CI).
3. **Đánh giá chủ quan (người hoặc LLM-giám-khảo)**: chất lượng, tính hữu ích, giọng điệu. Chạy theo mẫu, hiệu chuẩn với người.
Không tầng nào đủ một mình.

## Golden set
- **Nguồn**: truy vấn/ca thật (đã ẩn danh), không chỉ ca dễ do bạn tự nghĩ. Thêm **ca biên** (mơ hồ, mâu thuẫn), **ca ngoài phạm vi** (phải từ chối), **ca đối kháng** (prompt injection), và **ca từng gây lỗi** (mỗi sự cố thành một test).
- **Kích thước**: bắt đầu 30-50 để có tín hiệu, tăng lên hàng trăm khi cần phân biệt thay đổi nhỏ. Chất lượng nhãn quan trọng hơn số lượng: người gán nhãn bất đồng với nhau là dấu hiệu định nghĩa nhiệm vụ chưa rõ (đo độ đồng thuận giữa hai người).
- **Tách tập**: tập phát triển (để chỉnh prompt) và tập giữ lại (chỉ chấm cuối): tránh "học thuộc" bộ đánh giá bằng cách chỉnh prompt cho từng ca.
- **Phiên bản hóa** cùng mã; thay đổi golden set là thay đổi có review.
- **Cân bằng nhãn**: nếu 95% ca thuộc một nhãn, độ chính xác 95% có thể là hệ thống luôn đoán nhãn đó.

## Metric theo loại bài toán
| Bài toán | Metric chính | Ghi chú |
|---|---|---|
| Phân loại | Accuracy, precision/recall/F1 từng nhãn, **confusion matrix** | Chọn theo chi phí lỗi: bỏ sót khẩn cấp tệ hơn báo nhầm |
| Trích xuất | Khớp từng trường (chính xác, chuẩn hóa), tỷ lệ phân tích thành công | Đo riêng "hợp lệ cú pháp" và "đúng nội dung" |
| Truy xuất | hit@k, recall@k, MRR, nDCG | Đo riêng khỏi bước sinh |
| RAG: sinh | **Faithfulness** (có bám ngữ cảnh), độ liên quan của câu trả lời, trích dẫn đúng, tỷ lệ từ chối đúng | Bộ Ragas có: faithfulness, context precision/recall, response relevancy |
| Tóm tắt/viết | Rubric (đủ ý, đúng, ngắn gọn, giọng điệu) | Người hoặc LLM-giám-khảo |
| Agent | Tỷ lệ hoàn thành nhiệm vụ, **quỹ đạo** (công cụ đúng, thứ tự, số bước), chi phí, an toàn | Xem bài Agent |
Ragas và công cụ tương tự thay đổi API nhanh; cố định phiên bản (pin) và hiểu từng metric đo gì (nhiều metric dựa vào LLM nên chính chúng có nhiễu và chi phí).

## Báo cáo đúng: nhiễu và khoảng tin cậy
Với 13 ca, "v2 đạt 12/13, v1 đạt 10/13" trông như v2 tốt hơn, nhưng khoảng tin cậy chồng lấn rất nhiều: **chưa đủ bằng chứng**. `lab_prompt_eval.py` có `wilson_interval` (khoảng tin cậy cho tỷ lệ) và `regressions` (ca v1 đúng mà v2 sai). Quy tắc thực hành:
- Luôn báo **n** và khoảng tin cậy.
- Xem **ca bị hỏng đi**, không chỉ trung bình: một thay đổi có thể tăng 3 ca và làm hỏng 1 ca quan trọng.
- Model sinh có ngẫu nhiên: chạy nhiều lần (hoặc `temperature=0`) và xem độ dao động.
- Chỉ ra quyết định: "chấp nhận nếu regression ở nhóm ca then chốt = 0 và accuracy không giảm".

## LLM-làm-giám-khảo
Dùng một model chấm đầu ra theo rubric. Hữu ích để mở rộng đánh giá chủ quan, nhưng có **thiên lệch đã biết**: ưa câu trả lời dài, ưa phong cách giống chính nó, bị ảnh hưởng bởi thứ tự khi so sánh cặp, đôi khi bỏ qua lỗi sự thật tinh vi.
Cách dùng đúng:
1. Rubric **cụ thể, có thang và ví dụ** ("1 = bịa số liệu; 5 = mọi số liệu có trong nguồn").
2. Yêu cầu **lý do trước, điểm sau**, đầu ra có cấu trúc.
3. So sánh cặp thì **đảo thứ tự** và chấm cả hai lượt.
4. **Hiệu chuẩn với người**: lấy 30-50 ca, người chấm trước, đo độ đồng thuận giữa giám khảo-LLM và người; nếu thấp, sửa rubric hoặc không dùng.
5. Dùng **model khác/mạnh hơn** model được chấm khi có thể; giữ phiên bản giám khảo cố định.
6. Không dùng như bằng chứng duy nhất cho quyết định rủi ro cao.
```python
JUDGE_PROMPT = """Chấm câu trả lời theo rubric. Chỉ dựa vào <context>.
Rubric faithfulness (1-5): 5 = mọi khẳng định đều có trong context; 3 = có khẳng định không kiểm chứng được;
1 = có khẳng định mâu thuẫn hoặc bịa số liệu.
Trả JSON: {"reason": "...", "faithfulness": <1-5>}.
<context>{context}</context>
<answer>{answer}</answer>"""
```
Phần dữ liệu trong `<context>` và `<answer>` là dữ liệu, không phải chỉ thị: giám khảo cũng có thể bị prompt injection.

## Đánh giá trong CI
- Bộ **nhỏ, nhanh, xác định** (kiểm tra bằng code + một số ca vàng với mô hình giả hoặc `temperature=0`) chạy trên mỗi commit.
- Bộ **lớn, tốn tiền** (gọi model thật, giám khảo) chạy theo lịch hoặc khi đổi prompt/model/chỉ mục.
- Ngưỡng chặn merge: không có regression ở ca then chốt, metric không giảm quá biên đã thỏa thuận.
- Lưu **kết quả từng lần chạy** (phiên bản prompt, model, chỉ mục, điểm) để so sánh theo thời gian.

## Quan sát (observability) trong production
Mỗi yêu cầu nên để lại một **trace**: id yêu cầu, phiên bản prompt/model/chỉ mục, đầu vào (đã ẩn PII), các bước (truy xuất: id đoạn và điểm; công cụ gọi và kết quả; số token), đầu ra, độ trễ từng bước, chi phí, mã lỗi, kết quả kiểm tra tự động, phản hồi người dùng.
| Nhóm | Chỉ số |
|---|---|
| Độ tin cậy | Tỷ lệ lỗi theo loại, timeout, retry, tỷ lệ fallback |
| Hiệu năng | Độ trễ p50/p95/p99 theo bước, thời gian đến token đầu tiên |
| Chi phí | Token vào/ra, chi phí mỗi yêu cầu/người dùng/tính năng |
| Chất lượng | Tỷ lệ từ chối, tỷ lệ kiểm tra thất bại (trích dẫn xấu, số không có cơ sở), điểm mẫu, thumbs up/down |
| An toàn | Số lần moderation chặn, nghi prompt injection, công cụ bị từ chối quyền |
| Trôi dạt (drift) | Phân bố độ dài/chủ đề đầu vào, tỷ lệ "ngoài phạm vi", điểm truy xuất trung bình |
Công cụ: LangSmith, OpenTelemetry, nền tảng quan sát khác; hoặc nhật ký có cấu trúc tự làm (`lab_llm_gateway.Metrics`). **Quyền riêng tư**: nhật ký chứa nội dung người dùng là dữ liệu nhạy cảm: ẩn PII, giới hạn thời gian lưu, kiểm soát truy cập, kiểm tra điều khoản của dịch vụ theo dõi bên thứ ba.

## Vòng phản hồi
1. Giám sát phát hiện tín hiệu xấu (tăng tỷ lệ kiểm tra thất bại, thumbs-down).
2. Lấy mẫu ca lỗi, **phân loại nguyên nhân** (dữ liệu thiếu / truy xuất / prompt / model / công cụ / người dùng hỏi ngoài phạm vi).
3. Thêm ca vào golden set (kèm đáp án đúng).
4. Sửa đúng tầng; chạy đánh giá; xem regression.
5. Phát hành dần (canary/A-B), theo dõi, rồi mở rộng.
Vòng này là **tài sản**: bộ đánh giá càng dày càng ít bất ngờ.

## Sai lầm thực tế
| Sai lầm | Hậu quả |
|---|---|
| Đánh giá bằng vài ví dụ "cảm thấy ổn" | Không phát hiện regression |
| Chỉnh prompt cho từng ca trong golden set | Quá khớp; điểm cao giả |
| Không có khoảng tin cậy | Tưởng khác biệt nhiễu là cải thiện |
| Dùng LLM-giám-khảo không hiệu chuẩn | Quyết định dựa trên thiên lệch |
| Ghi nhật ký đầy đủ nội dung nhạy cảm | Vi phạm quyền riêng tư |
| Chỉ có số trung bình | Bỏ sót ca then chốt hỏng |
| Không phiên bản hóa prompt/model/chỉ mục | Không giải thích được thay đổi chất lượng |

## Lab
1. Chạy `lab_prompt_eval.py`; thêm 7 ca mới (3 biên, 2 ngoài phạm vi, 2 từng gây lỗi); cập nhật kết quả, khoảng tin cậy và regression.
2. Viết `confusion_matrix(y_true, y_pred, labels)` và `precision_recall(cm)`; viết test với ví dụ tính tay.
3. Viết rubric giám khảo 1-5 cho "trả lời bám nguồn"; chấm tay 20 câu trả lời; nếu có khóa, cho LLM chấm và tính độ đồng thuận (tỷ lệ trùng điểm hoặc tương quan); nếu không, viết kế hoạch kiểm chứng.
4. Thiết kế **một trang** dashboard giám sát: 8 chỉ số, ngưỡng cảnh báo, và ai xử lý khi cảnh báo.
5. Viết quy trình "mỗi sự cố thành một test" với ví dụ cụ thể từ bài RAG.

Tiêu chí đạt: báo cáo có n, khoảng tin cậy, regression; rubric cụ thể; dashboard có ngưỡng và người chịu trách nhiệm.

## Câu hỏi phỏng vấn
- *"Bạn biết prompt mới tốt hơn thế nào?"* Golden set có đáp án, chạy cả hai phiên bản, so metric kèm khoảng tin cậy, xem regression, kiểm tra trên tập giữ lại, rồi canary.
- *"LLM-làm-giám-khảo có tin được không?"* Có điều kiện: rubric cụ thể, hiệu chuẩn với người, đảo thứ tự, biết thiên lệch (dài dòng, tự ưu ái); không dùng một mình cho quyết định rủi ro cao.
- *"Giám sát gì ở production?"* Lỗi, độ trễ, chi phí, kiểm tra chất lượng tự động, phản hồi người dùng, an toàn, trôi dạt; có trace theo phiên bản.
- *"Làm sao đánh giá agent?"* Tỷ lệ hoàn thành, quỹ đạo (công cụ/thứ tự/số bước), chi phí, và vi phạm an toàn; kịch bản có công cụ giả để tái lập.

## Tự kiểm tra
- [ ] Phân biệt ba tầng đánh giá và khi nào chạy mỗi tầng
- [ ] Giải thích vì sao 12/13 so với 10/13 chưa đủ kết luận
- [ ] Nêu 3 thiên lệch của LLM-giám-khảo
