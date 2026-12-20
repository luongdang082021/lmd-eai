---
title: Hugging Face - hệ sinh thái, pipeline, tinh chỉnh hay không tinh chỉnh
week: 2
session: Ôn tập bổ sung
official: no
---
## Mục tiêu học tập
- Hiểu các mảnh của hệ sinh thái: Hub, `transformers`, tokenizer, `datasets`, `sentence-transformers`, PEFT.
- Dùng `pipeline` cho tác vụ nhanh và biết khi nào phải hạ xuống `AutoModel` + tokenizer.
- Quyết định đúng giữa **prompt, RAG, tinh chỉnh** cho một vấn đề cụ thể.
- Nhận ra rủi ro an toàn khi tải model/mã từ bên ngoài.

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **Hugging Face Hub**: Kho chia sẻ model và dữ liệu, giống GitHub của AI.
- **Tokenizer**: Bộ cắt văn bản thành token. Mỗi model có bộ riêng và phải dùng đúng.
- **LoRA / QLoRA**: Cách tinh chỉnh model mà chỉ huấn luyện một phần nhỏ các con số, tiết kiệm bộ nhớ.
- **Model card**: Trang mô tả model: dùng làm gì, dữ liệu, giới hạn, giấy phép.
- **safetensors**: Định dạng file model an toàn hơn vì không chạy code khi mở.

## Bối cảnh thực tế
Hugging Face là "GitHub của model": hàng trăm nghìn model, bộ dữ liệu và demo. Nó có mặt ở hầu hết dự án AI thực tế: mô hình embedding cục bộ, bộ phân loại nhỏ, mô hình dịch, bộ xếp hạng lại (reranker), thậm chí LLM đầy đủ. Kỹ năng quan trọng không phải thuộc API mà là **chọn model đúng, kiểm tra giấy phép, đo chất lượng, và dùng an toàn**.

## Các mảnh ghép
| Thành phần | Vai trò |
|---|---|
| Hub | Nơi lưu model, dataset, Space; mỗi model có **model card** (mô tả, dữ liệu huấn luyện, giới hạn, giấy phép) |
| `transformers` | Thư viện nạp và chạy model (PyTorch, v.v.) |
| Tokenizer | Biến văn bản thành token id và ngược lại; **luôn dùng đúng tokenizer của model** |
| `datasets` | Nạp và xử lý dữ liệu lớn hiệu quả |
| `sentence-transformers` | Model embedding và cross-encoder cho tìm kiếm/xếp hạng |
| PEFT (LoRA, QLoRA) | Tinh chỉnh tiết kiệm bằng cách huấn luyện một phần nhỏ tham số |

## pipeline: cách nhanh nhất để chạy thử
```python
from transformers import pipeline

clf = pipeline("text-classification", model="distilbert-base-uncased-finetuned-sst-2-english")
print(clf("The deployment went smoothly."))

gen = pipeline("text-generation", model="distilgpt2")
print(gen("DevOps is", max_new_tokens=20, do_sample=False)[0]["generated_text"])
```
Luôn **chỉ rõ `model=`**: pipeline không chỉ định model sẽ chọn mặc định có thể thay đổi giữa các phiên bản, làm kết quả không tái lập. `do_sample=False` cho đầu ra xác định. `pipeline` ẩn nhiều bước; khi cần kiểm soát hơn (xử lý theo lô, chỉnh số học, truy cập logits), hạ xuống mức thấp:
```python
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

name = "distilbert-base-uncased-finetuned-sst-2-english"
tokenizer = AutoTokenizer.from_pretrained(name)
model = AutoModelForSequenceClassification.from_pretrained(name).eval()

batch = tokenizer(["Great release!", "The build is broken."], padding=True, truncation=True,
                  return_tensors="pt")
with torch.no_grad():                                   # suy luận không cần gradient
    logits = model(**batch).logits
probs = torch.softmax(logits, dim=-1)
labels = [model.config.id2label[int(i)] for i in probs.argmax(dim=-1)]
```
Điểm cần nhớ: `padding=True` để gộp lô, `truncation=True` để tránh vượt độ dài tối đa của model, `torch.no_grad()` tiết kiệm bộ nhớ, `.eval()` tắt dropout.

## Embedding cục bộ cho tiếng Việt và đa ngôn ngữ
Nếu dữ liệu không được gửi ra ngoài hoặc cần chi phí cố định, dùng model embedding cục bộ:
```python
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("BAAI/bge-m3")             # model đa ngôn ngữ; kiểm tra giấy phép và kích thước
vectors = model.encode(["Nghỉ phép năm có lương", "Công tác phí"], normalize_embeddings=True)
print(vectors.shape)
```
Chọn theo **bảng xếp hạng cho ngôn ngữ và tác vụ của bạn** (ví dụ MTEB có phần đa ngôn ngữ) rồi **đo trên dữ liệu thật** của bạn: bảng xếp hạng chung không đảm bảo tốt trên miền của bạn. Một số model yêu cầu **tiền tố** khác nhau cho truy vấn và tài liệu (đọc model card), và có độ dài đầu vào tối đa riêng.

## Tinh chỉnh, prompt hay RAG?
Đây là quyết định kiến trúc hay bị làm sai: người ta tinh chỉnh để "dạy kiến thức", thứ vốn nên giải quyết bằng RAG.
| Vấn đề | Giải pháp phù hợp | Lý do |
|---|---|---|
| Model thiếu **kiến thức** (dữ liệu riêng, mới) | **RAG** | Kiến thức đổi thường xuyên, cần trích nguồn, cập nhật không cần huấn luyện lại |
| Model làm sai **định dạng/giọng điệu/nhiệm vụ** ổn định | **Prompt + ví dụ** trước; **tinh chỉnh** nếu vẫn không đạt hoặc cần giảm chi phí/độ trễ | Tinh chỉnh dạy **hành vi**, không dạy sự thật |
| Cần model **nhỏ rẻ** làm một việc hẹp rất tốt (phân loại) | Tinh chỉnh model nhỏ trên dữ liệu có nhãn | Rẻ khi suy luận, nhanh |
| Cần cả hai | RAG + (tùy chọn) tinh chỉnh hành vi | Kết hợp |
Thứ tự nên thử: **prompt tốt → few-shot → RAG → tinh chỉnh**. Tinh chỉnh cần dữ liệu chất lượng (hàng trăm đến hàng nghìn ví dụ đã duyệt), quy trình đánh giá, và vòng đời (phải làm lại khi đổi model nền). **LoRA** thêm các ma trận hạng thấp nhỏ vào model đóng băng; **QLoRA** làm vậy trên model đã lượng tử hóa, cho phép tinh chỉnh model lớn trên phần cứng khiêm tốn. Cả hai tiết kiệm bộ nhớ nhưng **không loại bỏ** nhu cầu dữ liệu và đánh giá tốt.

## Lưu và nạp model
```python
model.save_pretrained("mydir")
tokenizer.save_pretrained("mydir")
model = AutoModelForSequenceClassification.from_pretrained("mydir")
tokenizer = AutoTokenizer.from_pretrained("mydir")
```
Luôn lưu **cả hai**. Khi nạp từ Hub, **cố định (pin) `revision`** (mã commit hoặc thẻ) để tái lập: nếu không, bạn nhận bản mới nhất của repo model, vốn có thể đổi.

## An toàn khi dùng model từ bên ngoài
- Ưu tiên định dạng **`safetensors`**: chỉ chứa tensor. Tệp dạng pickle (`.bin` cũ, `.pt`) **có thể thực thi mã tùy ý khi nạp**.
- **`trust_remote_code=True`** nghĩa là chạy mã Python do tác giả model cung cấp trên máy bạn. Chỉ bật khi bạn **đã đọc mã** hoặc tin nguồn; cố định (pin) `revision` để mã không đổi sau lưng bạn.
- Đọc **giấy phép** (thương mại hay không, hạn chế sử dụng) và **model card** (giới hạn, thiên lệch, dữ liệu huấn luyện).
- Không đưa dữ liệu nhạy cảm vào Space/dịch vụ chạy hộ nếu chưa được phê duyệt.

## Dùng trong LangChain
```python
from langchain_huggingface import HuggingFacePipeline

llm = HuggingFacePipeline.from_model_id(
    model_id="distilgpt2", task="text-generation",
    pipeline_kwargs={"max_new_tokens": 20, "do_sample": False},
)
print(llm.invoke("Hugging Face is"))
```
`distilgpt2` là model rất nhỏ và **không** theo chỉ dẫn; ví dụ chỉ minh họa kết nối. Với ứng dụng thật, chọn model instruct phù hợp hoặc dùng điểm cuối suy luận.

## Sai lầm thực tế
- Dùng `pipeline` không chỉ định model rồi so sánh kết quả giữa các máy.
- Tokenizer và model **không khớp** (do nạp từ hai nguồn khác nhau): kết quả vô nghĩa mà không báo lỗi.
- Quên `.eval()` và `no_grad()`: kết quả không ổn định, tốn bộ nhớ.
- Tinh chỉnh để thêm kiến thức rồi ngạc nhiên khi nó bịa vì hiểu sai "dạy sự thật".
- Bật `trust_remote_code` cho mọi model theo thói quen.
- Chọn model theo bảng xếp hạng chung, không đo trên dữ liệu của mình.

## Lab
1. Chạy `pipeline` phân loại cảm xúc trên 10 câu (5 tiếng Anh, 5 tiếng Việt); ghi nhận chất lượng và giải thích kết quả tiếng Việt.
2. Viết hàm `classify_batch(texts, batch_size)` dùng tokenizer + model, chạy theo lô; đo thời gian lô 1, 8, 32.
3. (Nếu có) So sánh embedding cục bộ với API trên bộ 20 truy vấn-tài liệu tiếng Việt: dùng `lab_retrieval_metrics.py` tính hit@3 và MRR cho từng cách.
4. Viết một ADR 1 trang: với bài toán "trả lời câu hỏi chính sách nội bộ", chọn prompt/RAG/tinh chỉnh và giải thích bằng bảng quyết định.

Tiêu chí đạt: có số liệu, ghim revision/phiên bản, lập luận quyết định rõ ràng.

## Câu hỏi phỏng vấn
- *"Khi nào tinh chỉnh, khi nào RAG?"* RAG cho kiến thức riêng/đổi thường xuyên/cần trích nguồn; tinh chỉnh cho hành vi, định dạng, giọng điệu hoặc nén một tác vụ hẹp vào model nhỏ rẻ. Không dùng tinh chỉnh để "nạp tài liệu".
- *"Rủi ro khi nạp model từ Hub?"* Pickle thực thi mã, `trust_remote_code`, giấy phép, bản cập nhật ngoài ý muốn nếu không cố định phiên bản revision.

## Tự kiểm tra
- [ ] Giải thích được vì sao tokenizer phải khớp model
- [ ] Nêu thứ tự thử: prompt → few-shot → RAG → tinh chỉnh, và lý do
- [ ] Biết 3 rủi ro an toàn khi dùng model từ bên ngoài
