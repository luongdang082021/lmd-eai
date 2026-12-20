---
title: Production - độ tin cậy, chi phí, độ trễ, quan sát (Assignment 04)
week: 2
session: Session 2
official: yes
---
## Mục tiêu học tập
- Thiết kế lớp gọi LLM chịu lỗi: timeout, retry có backoff và jitter, giới hạn tốc độ, circuit breaker, phương án dự phòng.
- Giảm chi phí và độ trễ có căn cứ: cache, batching, chọn model đúng cỡ, rút ngắn ngữ cảnh.
- Quan sát hệ thống: log có cấu trúc, các chỉ số cần theo dõi, cảnh báo.
- Triển khai thay đổi prompt/model một cách an toàn.

Mã: [lab_resilience.py](examples/lab_resilience.py), [lab_llm_gateway.py](examples/lab_llm_gateway.py), [lab_cost_estimator.py](examples/lab_cost_estimator.py), [a04_tools_batch_retry.py](examples/a04_tools_batch_retry.py). Đều chạy offline.

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **Retry / backoff / jitter**: Thử lại khi lỗi, chờ lâu dần, kèm ngẫu nhiên để không dồn dập.
- **Circuit breaker**: Ngắt tạm thời khi dịch vụ đang lỗi liên tục, khỏi gọi mãi gây thêm lỗi.
- **Rate limit**: Giới hạn số lần gọi trong một khoảng thời gian.
- **Prompt caching**: Phần đầu prompt lặp lại được tính rẻ hơn.
- **Tracing**: Ghi lại đường đi của một yêu cầu qua các bước để biết chậm hay lỗi ở đâu.
- **Graceful degradation**: Khi có sự cố vẫn cung cấp một phần dịch vụ, không sập hẳn.

## Bối cảnh thực tế
Bản demo gọi API một lần và in kết quả. Hệ thống thật gọi hàng nghìn lần mỗi giờ, từ nhiều người dùng, qua một nhà cung cấp có lúc chậm, lúc lỗi, lúc giới hạn tốc độ, và hóa đơn đến cuối tháng. Khoảng cách giữa hai thứ đó chính là "production". Ba câu hỏi phải trả lời được **trước** khi ra mắt: *Khi nhà cung cấp lỗi thì người dùng thấy gì? Một yêu cầu tốn bao nhiêu tiền và bao lâu? Sáng mai chất lượng giảm thì tôi có biết không?*

## Mô hình tư duy: lời gọi LLM là một phụ thuộc từ xa không đáng tin
Hãy đối xử với nó như đối xử với một dịch vụ thanh toán bên thứ ba: chậm bất thường, lỗi từng đợt, giới hạn tốc độ, đổi hành vi khi cập nhật, và **tính tiền theo mỗi lần gọi**. Từ đó suy ra bốn nhóm biện pháp: **chịu lỗi, chịu tải, kiểm soát chi phí, quan sát**.

## Chịu lỗi
**Phân loại lỗi trước khi xử lý** (xem bài HTTP và Python cho AI):
| Loại | Ví dụ | Xử lý |
|---|---|---|
| Tạm thời | 429 giới hạn tốc độ, 5xx, timeout, đứt kết nối | Thử lại có backoff |
| Vĩnh viễn | 400, 401, 403, 404 | Không thử lại; sửa cấu hình/code, báo động |
| Hết hạn mức/thanh toán | 429 với nội dung quota/billing | Không thử lại; báo động mức cao |
| Đầu ra sai | JSON hỏng, vi phạm schema | Sửa có phản hồi (giới hạn lần), rồi dự phòng |

**Retry đúng cách** (`retry` và `backoff_delay` trong `lab_resilience.py`):
- **Exponential backoff + jitter**: thời gian chờ tăng gấp đôi mỗi lần, cộng ngẫu nhiên. Không có jitter, hàng nghìn client cùng thử lại một lúc làm sự cố nặng thêm.
- Giới hạn số lần và tổng thời gian; tôn trọng gợi ý chờ của máy chủ (như header `retry-after`) nếu có.
- **Đừng chồng retry**: SDK OpenAI đã tự thử lại một số lỗi (tham số `max_retries`). Nếu bạn bọc thêm vòng retry của riêng mình, hãy đặt `max_retries=0` cho SDK (như `a04`) hoặc ngược lại, kẻo 3 lần × 5 lần = 15 lần gọi.
- Chỉ thử lại thao tác **idempotent** (sinh văn bản thì ổn; thao tác có tác dụng phụ cần khóa chống trùng).

**Giới hạn tốc độ phía bạn** (`TokenBucket`): đừng đợi 429 mới biết mình vượt hạn mức. Chủ động giữ dưới giới hạn RPM/TPM; gom hàng đợi để có tải mượt thay vì dồn cục.

**Circuit breaker** (`CircuitBreaker`): sau N lỗi liên tiếp, "mở mạch" một lúc và **fail nhanh** thay vì chất thêm yêu cầu lên dịch vụ đang hỏng; thử lại có kiểm soát (half-open) khi hết thời gian chờ. Giữ tài nguyên của bạn và cho dịch vụ thời gian hồi phục.

**Phương án dự phòng (graceful degradation)**: có sẵn đường lùi, theo thứ tự rẻ đến đắt về trải nghiệm: câu trả lời đã cache → model khác/nhà cung cấp khác → câu trả lời dựa luật đơn giản → thông báo trung thực và chuyển hàng đợi xử lý sau/chuyển người. Quyết định trước, kiểm thử bằng cách tắt dịch vụ giả.

**Timeout ở mọi tầng**: timeout từng lời gọi, và **ngân sách thời gian tổng** cho cả yêu cầu của người dùng (retry + nhiều bước không được vượt quá).

## Chịu tải và batching
- **Đồng thời có giới hạn** bằng `Semaphore`/hàng đợi công việc; số worker chọn theo giới hạn của nhà cung cấp, không theo số CPU.
- **Gộp lô cho embeddings**: một yêu cầu nhận một **mảng** đầu vào (có giới hạn số mục và tổng token theo tài liệu); kết quả giữ **đúng thứ tự** đầu vào. Đây là cách hiệu quả nhất khi lập chỉ mục hàng nghìn đoạn.
- **Batch API** (nếu nhà cung cấp có, ví dụ cho tác vụ không cần kết quả ngay): gửi một tệp nhiều yêu cầu, nhận kết quả trong một khoảng thời gian dài hơn, thường rẻ hơn đáng kể. Phù hợp xử lý ban đêm, dán nhãn dữ liệu, đánh giá; **không** phù hợp tương tác trực tiếp. Kiểm tra tài liệu để biết giá và thời hạn hiện hành.
- **Hàng đợi bất đồng bộ** cho tác vụ lâu: trả "đã nhận" ngay, xử lý nền, thông báo khi xong.

## Kiểm soát chi phí
Chi phí = Σ (token vào × giá vào + token ra × giá ra) trên mọi lời gọi. Các đòn bẩy, theo mức tác động thường gặp:
| Đòn bẩy | Cách làm | Rủi ro/đánh đổi |
|---|---|---|
| **Chọn model đúng cỡ** | Dùng model nhỏ cho phân loại, trích xuất; model lớn cho bước khó; **định tuyến** theo độ khó | Cần đánh giá để biết model nhỏ đủ tốt |
| **Giảm token vào** | Chỉ đưa ngữ cảnh cần thiết (RAG chọn ít đoạn tốt), cắt lịch sử, tóm tắt | Cắt quá tay làm mất thông tin |
| **Giảm token ra** | Yêu cầu ngắn gọn, đặt giới hạn đầu ra, định dạng gọn | Câu trả lời nghèo nếu quá chặt |
| **Prompt caching** của nhà cung cấp | Đặt phần cố định ở đầu prompt | Phụ thuộc điều kiện của nhà cung cấp |
| **Cache ở ứng dụng** (`TTLCache`) | Khóa gồm model + phiên bản prompt + đầu vào chuẩn hóa; có TTL | Dữ liệu cũ; cẩn thận với nội dung riêng của từng người dùng |
| **Batch API** cho việc không gấp | Xem trên | Độ trễ cao |
| **Chặn lạm dụng** | Hạn mức mỗi người dùng, giới hạn độ dài đầu vào | Có thể gây phiền người dùng thật |
| **Giới hạn vòng lặp agent** | `max_steps`, ngân sách token | Dừng sớm có thể bỏ dở tác vụ |

Hãy **tính trước**: `lab_cost_estimator.py` cho thấy, với giá giả định, đổi từ k=3 đoạn sang k=10 đoạn dài hơn nhân đôi chi phí mỗi yêu cầu, và prompt cache 60% giảm đáng kể chi phí tháng. Luôn thay bằng giá thật và số đo thật của bạn. Đặt **ngân sách và cảnh báo** ở bảng điều khiển nhà cung cấp và ở code (hạn mức token mỗi người dùng/ngày).

## Độ trễ
Độ trễ ≈ thời gian đến token đầu + số token ra / tốc độ sinh (xem bài LLM hoạt động thế nào). Đòn bẩy: **giảm token ra**, streaming, model nhỏ hơn cho bước đơn giản, **song song hóa** các bước độc lập (ví dụ truy xuất song song nhiều nguồn), giảm số vòng gọi tuần tự, cache. Đo **p50 và p95** (và p99), không chỉ trung bình: người dùng nhớ những lần chậm nhất.

## Quan sát (observability)
**Log có cấu trúc** (JSON) cho mỗi lời gọi: thời điểm, id yêu cầu của bạn **và** id của nhà cung cấp, model và phiên bản prompt, token vào/ra, độ trễ, số lần thử, `finish_reason`, kết quả validate, id người dùng đã băm. **Không** log key, dữ liệu nhạy cảm; che PII.

**Chỉ số cần có** (và ngưỡng cảnh báo):
| Chỉ số | Vì sao |
|---|---|
| Tỷ lệ lỗi theo loại, tỷ lệ thử lại | Sức khỏe nhà cung cấp và code |
| Độ trễ p50/p95/p99 | Trải nghiệm |
| Token và chi phí theo yêu cầu, theo tính năng, theo người dùng | Kiểm soát tiền |
| Tỷ lệ cache hit | Hiệu quả cache |
| Tỷ lệ validate đầu ra thất bại, tỷ lệ `length`, tỷ lệ từ chối | Chỉ báo sớm chất lượng |
| Số bước agent, tỷ lệ chạm `max_steps` | Hành vi agent |
| Phản hồi người dùng (👍/👎), tỷ lệ chuyển cho người | Chất lượng thật |

**Tracing**: với luồng nhiều bước (truy xuất → prompt → model → tool), một trace cho thấy thời gian và đầu vào/ra từng bước; công cụ như LangSmith, Langfuse hoặc OpenTelemetry giúp việc này. Phần đánh giá chất lượng liên tục nằm ở bài đánh giá (Tuần 5).

## Triển khai thay đổi an toàn
- Prompt, model, tham số nằm trong **cấu hình có phiên bản**, tách khỏi mã nhị phân; mọi đổi đều qua review và bộ đánh giá trong CI.
- **Cố định phiên bản (pin) model** (snapshot); theo dõi thông báo ngừng hỗ trợ.
- Triển khai **dần**: chạy bóng (shadow, gọi song song nhưng không dùng kết quả), canary (vài % lưu lượng), A/B; có **công tắc tắt** (feature flag) và đường quay lại nhanh.
- Quản lý bí mật bằng trình quản lý bí mật; xoay vòng key định kỳ và khi có nghi ngờ; mỗi môi trường key riêng, hạn mức riêng.

## Checklist trước khi ra mắt
- [ ] Mọi lời gọi có timeout; ngân sách thời gian tổng cho cả yêu cầu
- [ ] Phân loại lỗi, retry có backoff + jitter, không chồng retry
- [ ] Giới hạn tốc độ phía bạn, giới hạn đồng thời
- [ ] Có phương án dự phòng đã **thử thật** (tắt giả dịch vụ)
- [ ] Ngân sách, hạn mức mỗi người dùng, cảnh báo chi phí
- [ ] Log có cấu trúc, không chứa bí mật/PII, có id yêu cầu của nhà cung cấp
- [ ] Bảng theo dõi: lỗi, độ trễ, chi phí, tỷ lệ validate, phản hồi người dùng
- [ ] Prompt/model có phiên bản, bộ đánh giá chạy trong CI, kế hoạch quay lại
- [ ] Phê duyệt về dữ liệu (pháp chế/bảo mật) cho dữ liệu gửi ra ngoài
- [ ] Runbook sự cố: ai nhận cảnh báo, kiểm tra gì trước, chuyển sang dự phòng thế nào

## Sai lầm thực tế
| Sai lầm | Hậu quả |
|---|---|
| Retry không jitter, không giới hạn | Bão thử lại làm sự cố trầm trọng hơn |
| Retry lỗi 400/401 | Tốn tiền và thời gian vô ích |
| Retry chồng retry | Số lần gọi nhân lên bất ngờ |
| Cache nội dung riêng của người dùng A cho người dùng B | Rò rỉ dữ liệu |
| Không đặt timeout | Một lời gọi treo giữ cả luồng xử lý |
| Chỉ xem độ trễ trung bình | Bỏ qua đuôi chậm |
| Không ghi phiên bản prompt | Không điều tra được vì sao chất lượng đổi |
| Test bằng API thật trong CI | Chậm, tốn, không ổn định |

## Lab (Assignment 04: function calling, batching, retry)
1. Chạy `lab_llm_gateway.py`. Viết 6 test (tiêm `sleep`/`clock` giả): cache hit không gọi lại; retry thành công sau 2 lỗi; `PermanentError` không bị retry; vượt số lần thì ném lỗi; fallback được dùng khi hết lần; circuit breaker mở sau 3 lỗi liên tiếp rồi từ chối nhanh.
2. Thêm vào `Gateway` giới hạn **tổng thời gian** cho một yêu cầu (deadline) và test.
3. Dùng `lab_cost_estimator.py` để lập bảng chi phí tháng cho 3 cấu hình (model nhỏ/lớn, có/không cache, k=3/10), kèm 5 dòng khuyến nghị.
4. Với `a04`, thêm xử lý theo lô (chia câu hỏi thành lô, tối đa N đồng thời) và log token/độ trễ cho từng lời gọi.
5. Viết runbook một trang: 3 sự cố giả định (nhà cung cấp lỗi 503 kéo dài; hóa đơn tăng gấp 5 trong 1 ngày; tỷ lệ validate thất bại tăng đột ngột) và các bước kiểm tra, giảm thiểu, khắc phục.

Tiêu chí đạt: test không `sleep` thật; có số liệu chi phí; runbook cụ thể (chỉ rõ chỉ số nào xem đầu tiên); không có key hay dữ liệu nhạy cảm trong log.

## Câu hỏi phỏng vấn
- *"Thiết kế lớp gọi LLM sẵn sàng production?"* Timeout, retry có backoff+jitter chỉ cho lỗi tạm thời, giới hạn tốc độ và đồng thời, circuit breaker, cache, fallback đã kiểm thử, log có cấu trúc kèm phiên bản prompt và token, chỉ số và cảnh báo, ngân sách, triển khai dần có công tắc tắt.
- *"Hóa đơn tăng đột ngột, bạn điều tra thế nào?"* Phân tích token theo tính năng/người dùng/phiên bản prompt trong log; tìm vòng lặp agent, lịch sử không cắt, ngữ cảnh RAG phình ra, thay đổi model, hay lạm dụng; khóa tạm bằng hạn mức; sửa gốc rồi thêm cảnh báo.
- *"Vì sao jitter quan trọng?"* Để các client thử lại không đồng bộ, tránh dồn tải lên dịch vụ đang phục hồi.

## Tự kiểm tra
- [ ] Phân biệt được các loại lỗi và biết cái nào nên/không nên thử lại
- [ ] Nêu được 5 đòn bẩy giảm chi phí kèm đánh đổi
- [ ] Liệt kê được các chỉ số cần theo dõi cho một ứng dụng LLM
