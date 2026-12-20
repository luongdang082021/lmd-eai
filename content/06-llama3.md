---
title: Llama 3 chạy cục bộ - lượng tử hóa, bộ nhớ, đầu ra có cấu trúc (Assignment 05-06)
week: 2
session: Session 2
official: yes
---
## Mục tiêu học tập
- Giải thích khi nào chọn model open-weight tự vận hành thay vì API, kèm đánh đổi.
- **Ước lượng bộ nhớ** cần thiết (trọng số, KV cache) và chọn mức lượng tử hóa.
- Dùng `llama-cpp-python` đúng: định dạng GGUF, chat template, tham số lấy mẫu, ngữ cảnh.
- Lấy đầu ra có cấu trúc từ model cục bộ và **kiểm tra so với baseline đơn giản**.
- Thiết kế Assignment 05 (sinh CV) và 06 (phân loại nguyên nhân trễ).

Mã: [lab_model_sizing.py](examples/lab_model_sizing.py), [a05_resume_llama3.py](examples/a05_resume_llama3.py), [a06_delay_classifier.py](examples/a06_delay_classifier.py).

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **Open-weight**: Công bố trọng số để tải về chạy. Chưa chắc là mã nguồn mở hoàn toàn: phải đọc giấy phép.
- **Lượng tử hóa (quantization)**: Làm tròn các con số của model để file nhỏ và chạy nhẹ hơn, đổi lại chất lượng giảm chút ít.
- **GGUF**: Định dạng file model dùng cho chương trình chạy trên máy cá nhân.
- **Chat template**: Khuôn định dạng hội thoại mà mỗi model yêu cầu. Dùng sai khuôn thì model trả lời lung tung.
- **KV cache**: Bộ nhớ lưu kết quả tính của các token đã đọc. Xem bài Transformer.
- **Base / instruct**: Base chỉ biết viết tiếp văn bản. Instruct đã được dạy làm theo yêu cầu.

## Bối cảnh thực tế
Lý do thường thấy để tự chạy model: dữ liệu **không được rời** hệ thống (quy định, hợp đồng), cần chạy **ngoại tuyến**/biên, muốn **kiểm soát chi phí** ở khối lượng rất lớn, hoặc muốn **tùy biến sâu** (tinh chỉnh). Lý do sai thường thấy: "nghe nói miễn phí". Chạy model cục bộ có chi phí thật: phần cứng, vận hành, kỹ sư, và thường **chất lượng thấp hơn** model API hàng đầu ở tác vụ khó. Quyết định tốt dựa trên số liệu, không trên cảm giác.

## Open-weight là gì (và không phải là gì)
Model **open-weight** công bố trọng số để tải về chạy và tinh chỉnh. Điều đó **không** đồng nghĩa với mã nguồn mở theo định nghĩa chặt: giấy phép có thể có điều kiện sử dụng, ràng buộc phân phối và chính sách sử dụng chấp nhận được (Llama dùng giấy phép riêng của Meta). **Hãy đọc giấy phép** trước khi đưa vào sản phẩm thương mại. Họ Llama 3 có nhiều kích cỡ (ví dụ 8B và 70B tham số) và biến thể **instruct** đã tinh chỉnh để trò chuyện; biến thể **base** chỉ biết "viết tiếp" và không nên dùng làm trợ lý.

## Quyết định: API hay tự vận hành
| Tiêu chí | API | Tự vận hành (open-weight) |
|---|---|---|
| Chất lượng ở tác vụ khó | Thường cao nhất | Thường thấp hơn, tùy cỡ model |
| Quyền riêng tư dữ liệu | Dữ liệu ra ngoài (theo hợp đồng) | Dữ liệu ở lại hệ thống của bạn |
| Chi phí khối lượng nhỏ | Rất thấp, trả theo dùng | Cao (phần cứng nhàn rỗi) |
| Chi phí khối lượng rất lớn, ổn định | Có thể cao | Có thể rẻ hơn khi tận dụng tốt phần cứng |
| Vận hành | Nhà cung cấp lo | Bạn lo: cập nhật, mở rộng, giám sát |
| Tùy biến (tinh chỉnh) | Hạn chế | Toàn quyền |
| Tính năng (tool calling, structured outputs) | Phong phú, ổn định | Tùy model/runtime, thường kém chắc chắn hơn |
| Độ trễ | Phụ thuộc mạng và tải | Kiểm soát được nếu đủ phần cứng |
Cách ra quyết định: **thử cả hai trên cùng bộ đánh giá**, so chất lượng, độ trễ, chi phí **tổng** (kể cả nhân công), rồi cân nhắc ràng buộc dữ liệu. Nhiều hệ thống thực dùng **kết hợp**: model nhỏ cục bộ cho việc đơn giản/nhạy cảm, API cho việc khó.

## Bộ nhớ: bạn cần bao nhiêu RAM/VRAM
Hai thành phần chính:
1. **Trọng số** ≈ số tham số × số bit / 8. Llama 3 8B ở 16 bit ≈ 15 GiB; ở 8 bit ≈ 7,5 GiB; ở ~4,5 bit (lượng tử hóa kiểu Q4) ≈ 4,2 GiB.
2. **KV cache** (bộ nhớ chú ý cho các token đã xử lý) tăng **tuyến tính theo độ dài ngữ cảnh và số yêu cầu đồng thời**: `2 × số_lớp × số_đầu_KV × kích_thước_đầu × số_token × số_byte`. Với Llama 3 8B (32 lớp, 8 đầu KV, đầu 128 chiều, giá trị fp16): khoảng 128 KiB mỗi token, tức khoảng 1 GiB cho 8.192 token, cho **mỗi** hội thoại đồng thời.

Cộng thêm ~10% dự phòng cho bộ đệm và runtime. `lab_model_sizing.py` tính sẵn: 8B ở ~4,5 bit và ngữ cảnh 8.192 cần khoảng 5-6 GiB; 70B ở 16 bit gần 150 GiB (nhiều GPU), ở ~4,5 bit cỡ 42-43 GiB. Đây là ước lượng bậc độ lớn: số lớp và đầu KV phải lấy từ `config.json` của model bạn dùng. Nếu không vừa VRAM, runtime có thể đẩy một phần lớp sang CPU (chậm đi nhiều).

**Tốc độ sinh** bị giới hạn chủ yếu bởi **băng thông bộ nhớ** (mỗi token phải đọc lại toàn bộ trọng số): GPU thường nhanh hơn CPU nhiều lần; model lượng tử hóa nhỏ hơn thì nhanh hơn. Đo bằng số token/giây trên máy của bạn.

## Lượng tử hóa và định dạng GGUF
- **Lượng tử hóa** giảm độ chính xác số của trọng số (16 bit → 8, 5, 4, ... bit) để giảm bộ nhớ và tăng tốc, **đổi lại một ít chất lượng** (giảm nhiều dần khi xuống dưới ~4 bit và với model nhỏ).
- **GGUF** là định dạng tệp của hệ sinh thái llama.cpp, gói trọng số đã lượng tử hóa cùng siêu dữ liệu (kể cả chat template). Tên kiểu `Q4_K_M`, `Q5_K_M`, `Q8_0` chỉ mức và kiểu lượng tử hóa; `Q4_K_M` thường là điểm cân bằng phổ biến, `Q8_0` gần như không mất chất lượng nhưng nặng gấp đôi.
- Quy tắc: bắt đầu ở Q4_K_M hoặc Q5_K_M, **đo chất lượng trên bộ đánh giá của bạn**, tăng bit nếu chất lượng chưa đủ và còn bộ nhớ.

## Chọn runtime
| Công cụ | Điểm mạnh | Khi dùng |
|---|---|---|
| `llama.cpp` / `llama-cpp-python` | Chạy CPU/GPU, GGUF, nhẹ, dễ nhúng trong Python | Phát triển, máy cá nhân, triển khai nhỏ |
| Ollama | Cài và chạy đơn giản, có máy chủ cục bộ tương thích kiểu OpenAI | Thử nhanh, nhiều model, tích hợp công cụ |
| vLLM và các máy chủ chạy model (inference server) GPU khác | Thông lượng cao, xử lý đồng thời (continuous batching) | Phục vụ nhiều người dùng trên GPU |
Khi runtime có điểm cuối **tương thích kiểu OpenAI**, bạn có thể dùng chính SDK `openai` bằng cách đổi `base_url`; code ứng dụng gần như không đổi. Đó là lợi ích lớn của việc gom lời gọi vào một module.

## Dùng llama-cpp-python đúng cách
```python
import os

from llama_cpp import Llama

llm = Llama(
    model_path=os.environ["LLAMA_MODEL_PATH"],   # tệp .gguf của bản INSTRUCT
    n_ctx=4096,          # cửa sổ ngữ cảnh: cũng quyết định KV cache
    n_gpu_layers=-1,     # đẩy tối đa lớp lên GPU nếu có; 0 = chỉ CPU
    verbose=False,
)

chat = llm.create_chat_completion(
    messages=[
        {"role": "system", "content": "Trả lời ngắn gọn bằng tiếng Việt."},
        {"role": "user", "content": "Pod trong Kubernetes là gì?"},
    ],
    temperature=0.2, top_p=0.9, max_tokens=200,
)
print(chat["choices"][0]["message"]["content"])
```
**Chat template là bẫy số một.** Model instruct được huấn luyện với định dạng token đặc biệt (với Llama 3: các thẻ như `<|start_header_id|>`, `<|eot_id|>`). `create_chat_completion` áp template lấy từ siêu dữ liệu GGUF, nên **hãy dùng nó** cho hội thoại. Nếu bạn gọi `llm("Q: ...\nA:")` (completion thô) với model instruct hoặc dùng sai template, kết quả thường lan man, lặp, hoặc không dừng đúng chỗ. Dấu hiệu: model "tự hỏi tự đáp" tiếp các lượt người dùng.

Khác biệt định dạng phản hồi: completion thô trả `choices[0]["text"]`; chat trả `choices[0]["message"]["content"]`. Gặp `KeyError`, **in cả phản hồi ra**.

**Tham số lấy mẫu** (xem bài LLM hoạt động thế nào): `temperature` thấp cho trích xuất/phân loại; `top_p`, `top_k` cắt đuôi; `max_tokens` giới hạn độ dài; `stop` để dừng; `repeat_penalty` giảm lặp; `seed` cho tái lập (chỉ đúng khi cùng phần cứng/cấu hình).

**Ngữ cảnh**: `n_ctx` đặt cố định khi nạp model; vượt quá thì lỗi hoặc cắt. Hội thoại dài cần cửa sổ trượt hoặc tóm tắt, và nhớ rằng KV cache tốn bộ nhớ theo `n_ctx`.

## Đầu ra có cấu trúc từ model cục bộ
Model cục bộ thường không có Structured Outputs kiểu API. Có hai công cụ:
1. **Giải mã có ràng buộc (grammar/JSON mode)**: `response_format={"type": "json_object"}` ép đầu ra là **JSON đúng cú pháp** bằng cách giới hạn token được chọn. Tùy phiên bản có thể truyền cả schema để ràng buộc chặt hơn; kiểm tra tài liệu. Nó bảo đảm cú pháp, **không** bảo đảm giá trị đúng ý nghĩa.
2. **Validate và sửa**: `json.loads` + Pydantic; sai thì gửi lại thông báo lỗi (như `extract()` ở bài 02), tối đa vài lần; cuối cùng rơi về giá trị mặc định an toàn (`"other"`, hoặc đưa cho người duyệt).
Nhãn cố định nên được kiểm tra bằng **danh sách cho phép**: `parse_label` trong `a06` trả `"other"` cho mọi đầu ra không hợp lệ thay vì để lỗi lan xuống tầng sau.

## Thiết kế Assignment 05: sinh CV bằng Llama 3
Rủi ro trung tâm: **bịa thành tích**. Thiết kế:
1. Dữ liệu hồ sơ là **nguồn sự thật có cấu trúc** (tên, vai trò, kỹ năng, kinh nghiệm); prompt: "chỉ dùng dữ liệu trong `<profile>`, không thêm công ty, con số hay chứng chỉ".
2. Mẫu đầu ra cố định (các mục Markdown); kiểm tra bằng code các mục có mặt.
3. **Kiểm tra chống bịa**: mọi con số và tên riêng trong CV có xuất hiện trong hồ sơ không? (Cùng ý với `unsupported_numbers` trong `lab_rag_eval.py`.) Phát hiện thì sinh lại hoặc gắn cờ.
4. `temperature` thấp-vừa (0,2-0,4): đủ tự nhiên mà vẫn bám dữ liệu.
5. Có người đọc lại trước khi gửi đi: CV là tài liệu có hệ quả với người thật.

## Thiết kế Assignment 06: phân loại nguyên nhân trễ từ log bảo trì
1. **Baseline trước**: `keyword_label` trong `a06` phân loại bằng từ khóa. Model chỉ đáng dùng nếu **đánh bại baseline** trên bộ đánh giá; nhiều bài toán hóa ra không cần LLM.
2. Nhãn cố định: `mechanical`, `electrical`, `weather`, `parts_shortage`, `other`. Định nghĩa từng nhãn kèm **quy tắc ưu tiên** khi một log có nhiều nguyên nhân ("xe hỏng bơm, chờ phụ tùng": nguyên nhân chính là gì?). Điều này phải được thống nhất với người gán nhãn trước.
3. Giải mã có ràng buộc + `parse_label` + `temperature=0`.
4. Bộ đánh giá: 40-100 log thật (đã ẩn danh), gán nhãn bởi người; báo cáo độ chính xác, precision/recall từng nhãn, confusion matrix (dùng `lab_prompt_eval.evaluate`), so với baseline.
5. Dữ liệu log thường lẫn ngôn ngữ, viết tắt, mã nội bộ: đưa **từ điển viết tắt** vào prompt hoặc ví dụ few-shot.
6. Với log mơ hồ, cho phép nhãn `other` và theo dõi tỷ lệ `other`: tăng đột ngột là dấu hiệu dữ liệu đổi.

## Sai lầm thực tế
| Sai lầm | Triệu chứng | Cách xử lý |
|---|---|---|
| Dùng base model hoặc sai template | Lan man, tự đối thoại, không dừng | Dùng bản instruct và `create_chat_completion` |
| `n_ctx` quá lớn | Hết bộ nhớ | Tính KV cache; giảm `n_ctx` hoặc lượng tử hóa |
| Chọn lượng tử hóa quá thấp | Câu trả lời tệ, lỗi định dạng | Đo; tăng bit |
| Không có baseline | Dùng LLM cho bài toán từ khóa giải được | Luôn so với baseline |
| Tin JSON mode là đúng nghĩa | Cú pháp đúng nhưng nhãn bịa | Danh sách cho phép + fallback |
| Quên giấy phép | Rủi ro pháp lý khi thương mại hóa | Đọc và ghi lại điều kiện |
| Không đo token/giây | Hứa độ trễ sai | Đo thực tế trên phần cứng đích |

## Lab
1. Chạy `lab_model_sizing.py`. Máy của bạn có bao nhiêu RAM/VRAM? Chọn model/mức lượng tử hóa/`n_ctx` vừa vặn và giải thích bằng số.
2. Viết 8 test cho `parse_label` và `keyword_label` (nhãn hợp lệ, rác, JSON thiếu khóa, kiểu sai, log có hai nguyên nhân).
3. Chuẩn bị bộ đánh giá 30 log tự soạn; chấm `keyword_label` bằng `lab_prompt_eval.evaluate` (đổi `LABELS`/dữ liệu cho phù hợp); ghi confusion matrix.
4. (Nếu có model) Chạy `a06` bằng Llama 3, so với baseline; báo cáo độ chính xác, tốc độ token/giây, bộ nhớ đỉnh.
5. Viết 1 trang "ADR" (quyết định kiến trúc): API hay tự vận hành cho bài toán 06, kèm số liệu và rủi ro.

Tiêu chí đạt: có số liệu so với baseline; có ước lượng bộ nhớ và đo thật; quyết định có lập luận thay vì cảm tính; mọi đầu ra qua `parse_label`.

## Câu hỏi phỏng vấn
- *"Bạn cần bao nhiêu bộ nhớ để chạy Llama 3 8B?"* Trọng số ≈ tham số × bit/8 (≈ 4-5 GiB ở Q4, ≈ 15 GiB ở fp16) cộng KV cache tỷ lệ với ngữ cảnh và số hội thoại đồng thời (≈ 1 GiB mỗi 8K token cho bản 8B) cộng dự phòng.
- *"Khi nào chọn open-weight thay vì API?"* Ràng buộc dữ liệu, ngoại tuyến, khối lượng rất lớn ổn định, cần tinh chỉnh; không phải vì "miễn phí". Luôn so trên cùng bộ đánh giá, tính chi phí tổng.
- *"Vì sao model instruct trả lời lan man khi gọi completion thô?"* Sai chat template: nó không thấy các token ranh giới lượt mà nó đã được huấn luyện.

## Tự kiểm tra
- [ ] Tính được bộ nhớ trọng số và KV cache cho một cấu hình
- [ ] Giải thích được vì sao chat template quan trọng
- [ ] Biết vì sao phải đặt baseline trước khi dùng LLM cho phân loại
