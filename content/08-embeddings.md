---
title: Embeddings và tìm kiếm ngữ nghĩa - chọn, dùng, đo, vận hành
week: 3
session: Tự đề xuất
official: no
---
## Mục tiêu học tập
- Giải thích embedding **học được gì và không học được gì**, từ đó biết khi nào nó thất bại.
- Dùng API embeddings đúng cách: gộp lô, `dimensions`, chuẩn hóa, ước lượng chi phí.
- **Đánh giá** một hệ tìm kiếm bằng hit@k, MRR, nDCG thay vì cảm tính.
- Hiểu đánh đổi của tìm kiếm gần đúng (ANN) và các quyết định vận hành: phiên bản embedding, đổi model, quyền riêng tư.

Mã: [lab_vector_index.py](examples/lab_vector_index.py), [lab_retrieval_metrics.py](examples/lab_retrieval_metrics.py), [w0_04_cosine.py](examples/w0_04_cosine.py). Nền toán: [Toán tối thiểu](#/lesson/00i-math-lite).

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **Embedding**: Dãy số biểu diễn ý nghĩa của đoạn văn. Hai đoạn gần nghĩa thì dãy số gần nhau.
- **Cosine similarity**: Cách đo hai embedding gần nhau đến đâu.
- **Số chiều**: Độ dài của dãy số, ví dụ 1536.
- **Brute force**: So sánh với mọi mục một cách thẳng thừng. Đủ nhanh khi dữ liệu nhỏ.
- **ANN (xấp xỉ láng giềng gần nhất)**: Cách tìm nhanh các mục gần nhất mà chấp nhận sai chút ít.
- **Chuẩn hóa**: Co độ dài vector về 1 để so sánh công bằng.

## Bối cảnh thực tế
Tìm kiếm từ khóa thất bại ở chỗ người dùng không dùng đúng từ trong tài liệu: hỏi "lấy lại quyền truy cập" nhưng tài liệu ghi "đặt lại mật khẩu". Embedding giải quyết đúng điểm đó và là nền của RAG, gợi ý, phân cụm, loại trùng. Nhưng nó cũng có điểm mù: mã lỗi, tên riêng, số, phủ định. Kỹ sư giỏi biết **cả hai mặt** và biết đo.

## Mô hình tư duy
Một mô hình embedding ánh xạ văn bản vào không gian vector sao cho văn bản **được huấn luyện coi là tương tự** thì gần nhau. Nó thường được huấn luyện bằng **học tương phản**: kéo gần các cặp (câu hỏi, đoạn trả lời; câu, câu diễn đạt lại) và đẩy xa các cặp ngẫu nhiên. Hệ quả:
- "Tương tự" nghĩa là **cùng chủ đề / cùng ý theo cách model đã thấy**, không phải "ngữ nghĩa" theo nghĩa logic. "Hạn hoàn tiền là 14 ngày" và "Hạn hoàn tiền là 30 ngày" gần như trùng nhau trong không gian vector dù mâu thuẫn.
- Embedding **nén** cả đoạn văn vào một điểm: chi tiết nhỏ (một con số, một phủ định) dễ bị "hòa tan", đặc biệt với đoạn dài.
- Chất lượng **phụ thuộc miền và ngôn ngữ** mà model đã học.

## Gọi API đúng cách
```python
import os

from openai import OpenAI

client = OpenAI(timeout=30.0)
EMBED_MODEL = os.getenv("EMBED_MODEL", "text-embedding-3-small")


def embed(texts: list[str], dimensions: int | None = None, batch_size: int = 256) -> list[list[float]]:
    """Gộp lô; kết quả giữ ĐÚNG thứ tự đầu vào. Chuỗi rỗng bị API từ chối nên bỏ/thay trước."""
    out: list[list[float]] = []
    kwargs = {"dimensions": dimensions} if dimensions else {}
    for start in range(0, len(texts), batch_size):
        batch = [t.replace("\n", " ").strip() or " " for t in texts[start:start + batch_size]]
        res = client.embeddings.create(model=EMBED_MODEL, input=batch, **kwargs)
        out.extend(d.embedding for d in sorted(res.data, key=lambda d: d.index))
    return out
```
Điểm kỹ thuật:
- **Số chiều**: `text-embedding-3-small` mặc định 1536 chiều, `text-embedding-3-large` mặc định 3072. Hai model này hỗ trợ tham số `dimensions` để **rút ngắn** vector (huấn luyện dạng Matryoshka: phần đầu vector vẫn mang thông tin), đổi chất lượng lấy dung lượng/tốc độ. **Phải đo** trên dữ liệu của bạn.
- **Giới hạn đầu vào**: khoảng 8K token mỗi đoạn (kiểm tra tài liệu); vượt thì lỗi. Chia đoạn trước.
- **Chuẩn hóa**: theo tài liệu OpenAI, vector trả về đã chuẩn hóa độ dài 1, nên cosine = tích vô hướng. Với model khác (đặc biệt cục bộ), hãy kiểm tra hoặc tự chuẩn hóa (`normalize_embeddings=True`).
- **Chi phí**: tính theo token vào, **rẻ hơn nhiều so với sinh văn bản** (giá theo triệu token trên trang giá; vài cent đến vài chục cent mỗi triệu token tùy model, hãy xem giá hiện hành). Chi phí lập chỉ mục là một lần; chi phí truy vấn nhỏ. Nhưng đổi model nghĩa là **lập lại toàn bộ**.
- **Thứ tự**: dùng `index` của mỗi phần tử để chắc chắn khớp đầu vào.

## Chọn model embedding
| Tiêu chí | Câu hỏi |
|---|---|
| **Ngôn ngữ** | Có hỗ trợ tiếng Việt tốt? (đo, không tin quảng cáo) |
| **Miền** | Pháp lý, y tế, code có model chuyên dụng không? |
| **Độ dài tối đa** | Đoạn của bạn dài bao nhiêu token? |
| **Số chiều** | Chi phí lưu trữ và tốc độ tìm tỷ lệ với số chiều |
| **Chi phí và độ trễ** | API trả theo token; cục bộ cần phần cứng |
| **Dữ liệu có được rời hệ thống không** | Nếu không, bắt buộc model cục bộ |
| **Tính ổn định** | Nhà cung cấp có ngừng model không? Bạn có kế hoạch lập lại chỉ mục? |
| **Giấy phép** | Dùng thương mại được không? |
Quy trình: chọn 2-3 ứng viên → xây **bộ kiểm tra truy xuất** (30-100 cặp câu hỏi - đoạn đúng, lấy từ câu hỏi thật) → so hit@k, MRR → xét thêm chi phí/độ trễ → chọn. Bảng xếp hạng công khai chỉ để thu hẹp danh sách.

## Cái gì được nhúng (và nhúng thế nào)
Chất lượng tìm kiếm phụ thuộc vào **chuỗi bạn nhúng** nhiều như model:
- Gộp **tiêu đề + mục + nội dung** của đoạn vào chuỗi nhúng; một đoạn "Mức phạt là 5%" vô nghĩa nếu thiếu việc nó nói về hợp đồng nào. Sản phẩm: gộp tên, mô tả, danh mục, tính năng.
- **Bất đối xứng truy vấn - tài liệu**: câu hỏi ngắn, tài liệu dài. Một số model yêu cầu tiền tố/chỉ dẫn khác nhau cho truy vấn và tài liệu (E5, BGE: đọc model card). Dùng sai làm giảm chất lượng mà không báo lỗi.
- **Độ dài đoạn**: quá ngắn thiếu ngữ cảnh, quá dài "hòa tan" chi tiết (xem bài RAG).
- **Làm sạch**: bỏ rác (menu, chân trang lặp), chuẩn hóa khoảng trắng, nhưng đừng cắt mất số liệu.

## Ứng dụng
| Bài toán | Cách làm | Lưu ý |
|---|---|---|
| Tìm kiếm ngữ nghĩa | Nhúng truy vấn, lấy k gần nhất | Kết hợp từ khóa khi có mã/tên riêng (hybrid) |
| Gợi ý | Nhúng các mục đã xem, **lấy trung bình**, tìm gần nhất, **loại các mục đã xem** | Bắt đầu lạnh (cold start); đa dạng hóa |
| Phân loại zero-shot | Nhúng **mô tả** từng nhãn, chọn nhãn gần nhất | Viết mô tả nhãn tốt; kiểm tra bằng tập có nhãn; thường kém bộ phân loại huấn luyện |
| Loại trùng/gom cụm | Gom các vector gần nhau theo ngưỡng/thuật toán cụm | Chọn ngưỡng bằng phân bố, không đoán |
| Phát hiện bất thường | Điểm xa mọi cụm | Cần đánh giá cẩn thận |
| Trực quan hóa | t-SNE/UMAP chiếu xuống 2 chiều | **Chỉ để minh họa**: khoảng cách trong ảnh 2D bóp méo thực tế, đừng rút kết luận định lượng |
```python
import numpy as np


def top_k(query_vec, matrix, ids, k=3, exclude=()):
    """Cosine bằng nhân ma trận (vector đã chuẩn hóa). Trả về [(id, điểm)] từ cao xuống thấp."""
    scores = matrix @ query_vec
    order = np.argsort(-scores)
    return [(ids[i], float(scores[i])) for i in order if ids[i] not in exclude][:k]


def recommend(viewed_vectors, matrix, ids, viewed_ids, k=3):
    centroid = np.mean(viewed_vectors, axis=0)
    centroid /= np.linalg.norm(centroid)
    return top_k(centroid, matrix, ids, k, exclude=set(viewed_ids))
```
`scipy.spatial.distance.cosine` trả **khoảng cách** (nhỏ là giống), còn tích vô hướng trên vector chuẩn hóa là **độ tương đồng** (lớn là giống): đừng lẫn chiều khi xếp hạng.

## Điểm mù cần nhớ
| Điểm mù | Ví dụ | Cách xử lý |
|---|---|---|
| Mã/ID/tên riêng hiếm | "ERR-4021", "SKU A100" | Hybrid với BM25 (bài RAG nâng cao) |
| Phủ định, số, điều kiện | "không được hoàn tiền" vs "được hoàn tiền" | Truy xuất rộng rồi **xếp hạng lại**; kiểm tra ở bước sinh |
| Đoạn dài nhiều ý | Chi tiết bị hòa tan | Chia nhỏ hợp lý |
| Từ viết tắt nội bộ | "KPI Q3 của P&L" | Mở rộng viết tắt khi lập chỉ mục, từ điển |
| Ngữ cảnh thiếu | "Mức phạt là 5%" | Gắn tiêu đề/ngữ cảnh vào chuỗi nhúng |
| Tiếng Việt không dấu, lỗi gõ | "nghi phep nam" | Chuẩn hóa/hybrid; kiểm thử riêng |

## Tìm kiếm gần đúng (ANN): đánh đổi thật
Với N vector và d chiều, tìm chính xác tốn `O(N·d)` mỗi truy vấn. Từ cỡ triệu vector, người ta dùng **chỉ mục gần đúng**: HNSW (đồ thị nhiều tầng), IVF (chia cụm, chỉ tìm ở vài cụm gần nhất), lượng tử hóa tích (PQ) để nén. Chúng đổi **một phần recall** lấy **tốc độ lớn**, với tham số điều chỉnh (`ef_search` của HNSW, `nprobe` của IVF).

`lab_vector_index.py` tự cài IVF: trên dữ liệu có cụm chồng lấn, `nprobe=1` chỉ so khoảng 6% số vector nhưng recall@10 chỉ cỡ 0,4; `nprobe=8` so 41% và recall@10 ≈ 0,95. Hãy chạy và quan sát đường cong. Hai bài học: (1) ANN **không** cho kết quả y hệt tìm chính xác, nên **đo recall của chính chỉ mục** so với brute force trên mẫu của bạn; (2) với vài chục nghìn vector, **brute force bằng NumPy thường đủ nhanh** và đơn giản hơn, đừng thêm cơ sở dữ liệu vector khi chưa cần.

## Vận hành
- **Lưu kèm metadata phiên bản**: tên model, `dimensions`, ngày, phiên bản tiền xử lý, id văn bản nguồn. Bạn sẽ cần để biết chỉ mục nào cũ khi đổi model.
- **Không trộn embedding của nhiều model** trong cùng chỉ mục. Đổi model → lập chỉ mục mới song song, so sánh bằng bộ đánh giá, chuyển lưu lượng, rồi xóa chỉ mục cũ.
- **Lập chỉ mục tăng dần**: dùng id xác định (hash của nguồn + vị trí) để chạy lại không tạo bản sao; xóa các đoạn cũ khi văn bản đổi.
- **Ước lượng trước**: số token tổng × giá, thời gian theo giới hạn tốc độ.
- **Quyền riêng tư**: embedding **không phải dữ liệu đã ẩn danh**; có nghiên cứu cho thấy có thể khôi phục một phần nội dung từ vector. Coi chỉ mục vector chứa dữ liệu nhạy cảm với cùng mức bảo vệ như văn bản gốc.
- **Theo dõi** chất lượng truy xuất theo thời gian bằng bộ đánh giá cố định; dữ liệu mới có thể làm đổi phân bố.

## Sai lầm thực tế
| Sai lầm | Hậu quả |
|---|---|
| Trộn model/số chiều trong một chỉ mục | Kết quả vô nghĩa hoặc lỗi |
| Metric của chỉ mục không khớp model | Xếp hạng kém, không báo lỗi |
| Đặt ngưỡng "điểm > 0,8" từ một ví dụ | Bỏ sót hoặc lấy rác; phải xem phân bố điểm |
| Nhúng cả tài liệu dài một vector | Chi tiết bị hòa tan |
| Không có bộ đánh giá truy xuất | Không biết thay đổi tốt hay xấu |
| Dùng ANN rồi tin là "chính xác" | Mất recall mà không biết |
| Coi embedding là ẩn danh | Rò rỉ dữ liệu |

## Lab
1. Chạy `lab_vector_index.py`; thay `NOISE` (0,6 và 2,5) và `n_lists`; viết 5 dòng giải thích đường cong recall-chi phí.
2. Viết `evaluate_retrieval(search_fn, cases, k)` dùng `lab_retrieval_metrics.py`, trả hit@k, MRR, nDCG@k. Test bằng `search_fn` giả.
3. (Cần key hoặc model cục bộ) Chuẩn bị 30 cặp (câu hỏi, đoạn đúng) tiếng Việt từ tài liệu thật; so `text-embedding-3-small` ở 1536 và 512 chiều (và một model cục bộ nếu có) theo hit@3 và MRR; ghi kết luận.
4. Cài `recommend()` và kiểm tra: kết quả không chứa mục đã xem; thử với 1 và 5 mục đã xem.
5. Tìm 5 cặp câu mà embedding coi là rất gần nhưng nghĩa trái ngược (phủ định, số khác nhau). Giải thích hệ quả cho RAG.

Tiêu chí đạt: có bảng số liệu đánh giá truy xuất; có giải thích bằng số đường cong ANN; biết nêu 3 điểm mù và cách giảm thiểu.

## Câu hỏi phỏng vấn
- *"Embedding đo cái gì? Có thể tin điểm cosine không?"* Mức tương tự theo cách model được huấn luyện; điểm không có ngưỡng tuyệt đối, phụ thuộc model và dữ liệu; phủ định và số có thể không phân biệt được; cần đo bằng bộ đánh giá.
- *"Làm sao đổi model embedding trong hệ thống đang chạy?"* Lập chỉ mục mới song song với metadata phiên bản; so trên bộ đánh giá; chuyển dần lưu lượng; giữ đường quay lại; xóa cái cũ sau.
- *"Khi nào không cần vector database?"* Vài chục nghìn vector trở xuống, bộ nhớ đủ: NumPy/brute force là đủ, đơn giản hơn và chính xác.

## Tự kiểm tra
- [ ] Nêu được 4 điểm mù của embedding và cách xử lý
- [ ] Giải thích được vì sao ANN cần đo recall của chính nó
- [ ] Biết vì sao không được trộn embedding của hai model
