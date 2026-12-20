---
title: Vector database với ChromaDB - lập chỉ mục, lọc, vận hành
week: 3
session: Tự đề xuất
official: no
---
## Mục tiêu học tập
- Dùng Chroma đúng: collection, id xác định, `upsert`, metadata, lọc, `query` và đọc kết quả.
- Chọn **metric khoảng cách** đúng và hiểu `distance` khác `similarity`.
- Thiết kế **lập chỉ mục idempotent** (chạy lại không tạo bản sao) và xử lý cập nhật/xóa.
- Quyết định khi nào Chroma đủ, khi nào cần hệ thống khác.

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **Vector database**: Cơ sở dữ liệu chuyên lưu embedding và tìm các mục gần nghĩa nhất.
- **Collection**: Một 'bảng' trong Chroma.
- **Metadata**: Thông tin kèm theo mỗi mục (nguồn, ngày, phòng ban) để lọc.
- **Upsert**: Thêm mới, hoặc ghi đè nếu id đã có.
- **Metric (khoảng cách)**: Cách đo xa hay gần. Với khoảng cách thì nhỏ là gần.

## Bối cảnh thực tế
Chroma là cơ sở dữ liệu vector nhúng được, chạy trong tiến trình Python hoặc dạng máy chủ: lý tưởng cho nguyên mẫu, công cụ nội bộ, bộ dữ liệu vừa. Nó giúp bạn khỏi tự viết lưu trữ, lọc và chỉ mục (xem `lab_vector_index.py` để hiểu bên dưới có gì). Giá trị thật nằm ở **thiết kế dữ liệu quanh nó**: id, metadata, phiên bản.

## Mô hình tư duy
Một **collection** = tập các bản ghi `(id, vector, document, metadata)` cùng một model embedding và một metric. Truy vấn: tìm k bản ghi gần nhất **sau khi lọc** theo metadata. Chroma có thể tự gọi hàm embedding (`embedding_function`) hoặc bạn đưa vector sẵn (`embeddings=`). Quy tắc vàng: **cùng một collection chỉ dùng một model embedding**, và dùng **đúng hàm đó** cho cả lập chỉ mục lẫn truy vấn.

## Kiến thức cốt lõi
```python
import os

import chromadb
from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction

ef = OpenAIEmbeddingFunction(api_key=os.environ["OPENAI_API_KEY"], model_name="text-embedding-3-small")
db = chromadb.PersistentClient(path="./chroma")
col = db.get_or_create_collection(
    "policies",
    embedding_function=ef,
    metadata={"hnsw:space": "cosine"},        # mặc định là l2; cosine hợp với văn bản
)
```
**Metric**: mặc định của Chroma là khoảng cách L2 bình phương. Với embedding văn bản thường dùng `cosine`, đặt qua `metadata={"hnsw:space": "cosine"}` **khi tạo collection** (tên khóa có thể khác giữa các phiên bản: kiểm tra tài liệu bản bạn dùng). Đổi metric sau khi tạo thường phải tạo lại collection. Kết quả trả **khoảng cách** (`distances`): **nhỏ là gần**, với cosine `distance = 1 - cosine_similarity`. Đừng sắp xếp ngược.

**Id xác định, upsert idempotent**
```python
import hashlib


def chunk_id(doc_id: str, position: int, text: str) -> str:
    """Id ổn định: cùng nội dung ở cùng vị trí => cùng id. Đổi nội dung => id đổi."""
    digest = hashlib.sha1(text.encode("utf-8")).hexdigest()[:10]
    return f"{doc_id}:{position}:{digest}"


def index_document(col, doc_id: str, chunks: list[str], version: str, source: str) -> int:
    # Xóa các đoạn cũ của văn bản này trước, rồi ghi bản mới: tránh "đoạn ma" khi văn bản ngắn đi.
    col.delete(where={"doc_id": doc_id})
    col.upsert(
        ids=[chunk_id(doc_id, i, c) for i, c in enumerate(chunks)],
        documents=chunks,
        metadatas=[{"doc_id": doc_id, "pos": i, "version": version, "source": source}
                   for i in range(len(chunks))],
    )
    return len(chunks)
```
- `add` thêm mới (id trùng sẽ lỗi/bị bỏ qua tùy phiên bản); **`upsert`** thêm hoặc ghi đè: dùng cho lập chỉ mục chạy lại nhiều lần.
- Bài học thực tế: khi một văn bản bị sửa và ngắn đi, nếu chỉ `upsert` thì các đoạn cuối cũ vẫn còn trong chỉ mục và trả về câu trả lời **đã lỗi thời**. Hãy xóa theo `doc_id` trước (hoặc so sánh tập id rồi xóa phần dư).
- Metadata chỉ nhận kiểu đơn giản (chuỗi, số, boolean); không lồng nhau. Thiết kế metadata cho việc **lọc**: `doc_id`, `source`, `version`, `department`, `year`, nhãn quyền truy cập.

**Truy vấn và lọc**
```python
res = col.query(
    query_texts=["Nghỉ phép năm được bao nhiêu ngày?"],
    n_results=4,
    where={"$and": [{"department": {"$eq": "hr"}}, {"year": {"$gte": 2024}}]},
    include=["documents", "metadatas", "distances"],
)
for text, meta, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0]):
    print(round(dist, 3), meta["doc_id"], text[:60])
```
- Toán tử: `$eq`, `$ne`, `$gt`, `$gte`, `$lt`, `$lte`, `$in`, `$nin`; kết hợp bằng `$and`, `$or`. Nhiều điều kiện **phải** bọc trong `$and`.
- `where` lọc theo metadata; `where_document={"$contains": "..."}` lọc theo nội dung chuỗi.
- Kết quả là **danh sách lồng** (một danh sách mỗi truy vấn): `res["documents"][0]` cho truy vấn đầu.
- Bộ lọc **không phải kiểm soát truy cập đáng tin** nếu mã phía gọi tự đặt: nhãn quyền phải được **áp bởi tầng dịch vụ từ danh tính đã xác thực**, không do người dùng/mô hình cung cấp.

**Cập nhật, xóa, đếm**
```python
col.update(ids=["x"], metadatas=[{"version": "2025-02"}])   # id phải tồn tại
col.delete(ids=["x"])                                         # hoặc where={...}
print(col.count())
print(col.get(where={"doc_id": "hr-policy"}, include=["metadatas"])["ids"][:3])
```

## Chọn Chroma hay hệ thống khác
| Nhu cầu | Gợi ý |
|---|---|
| Nguyên mẫu, công cụ nội bộ, vài trăm nghìn vector | Chroma (nhúng/cục bộ), hoặc chỉ NumPy |
| Nhiều dịch vụ cùng ghi/đọc, cần HA, sao lưu, quyền | Máy chủ vector chuyên dụng hoặc managed (Pinecone, v.v.), hoặc Postgres + pgvector nếu bạn đã có Postgres |
| Cần kết hợp lọc quan hệ phức tạp và join | pgvector/CSDL quan hệ |
| Cần hybrid (từ khóa + vector) tích hợp sẵn | Nền tảng tìm kiếm có hỗ trợ (OpenSearch/Elasticsearch, v.v.) hoặc tự ghép bằng RRF |
| Dữ liệu không được rời hệ thống | Tự lưu trữ (Chroma, pgvector, Qdrant, v.v.) |
Tiêu chí quyết định không phải "cái nào nổi tiếng" mà là: **quy mô, độ bền, quyền truy cập, quy trình vận hành của đội, chi phí, và thứ bạn đã có**. Thêm một hệ thống mới là thêm một thứ phải sao lưu, giám sát, vá lỗi.

## Vận hành
- **Sao lưu thư mục** `chroma/` (hoặc dùng máy chủ có sao lưu); có quy trình **dựng lại chỉ mục từ nguồn** (cách sao lưu tốt nhất: nguồn là sự thật, chỉ mục là bản dựng).
- Ghi **phiên bản chỉ mục** (model embedding, cấu hình tách đoạn, ngày) trong metadata collection hoặc tên: `policies_v3_te3small`. Đổi model → collection mới, chuyển đổi, xóa cũ.
- **Đồng thời**: `PersistentClient` trong nhiều tiến trình ghi cùng thư mục là rủi ro; dùng chế độ máy chủ cho nhiều ghi.
- **Đo**: độ trễ truy vấn, kích thước, recall của truy xuất bằng bộ đánh giá (`lab_retrieval_metrics.py`).
- **Xóa dữ liệu theo yêu cầu** (quyền được xóa): thiết kế `doc_id`/`owner_id` để xóa được toàn bộ bản ghi của một người.
- **Bí mật**: khóa API đặt trong biến môi trường, không đưa vào mã hay vào thư mục `chroma/` (đừng commit chỉ mục chứa dữ liệu nhạy cảm).

## Sai lầm thực tế
| Sai lầm | Hậu quả |
|---|---|
| Dùng `add` rồi chạy lại | Id trùng, lỗi hoặc bản sao |
| Không xóa đoạn cũ khi văn bản sửa | Trả lời bằng nội dung đã lỗi thời |
| Quên đặt metric `cosine` | Xếp hạng khác kỳ vọng (không thảm họa, nhưng so điểm sai) |
| Đọc `distance` như độ giống | Sắp xếp/ngưỡng ngược |
| Truy vấn bằng hàm embedding khác lúc lập chỉ mục | Kết quả vô nghĩa, không báo lỗi |
| `where` nhiều điều kiện không bọc `$and` | Lỗi cú pháp |
| Lưu id tự tăng/ngẫu nhiên | Không cập nhật/xóa được chính xác |
| Commit thư mục chroma lên Git | Rò rỉ dữ liệu, repo phình |

## Lab
1. Viết `index_document` ở trên với embedding giả (hàm băm thành vector) để test không cần khóa; kiểm tra: lập chỉ mục 2 lần số bản ghi không đổi; văn bản ngắn đi thì đoạn thừa biến mất.
2. Thêm 20 đoạn chính sách với `department`, `year`; viết 5 truy vấn có lọc; xác nhận kết quả đúng bộ lọc.
3. In `distance` và chuyển sang độ giống `1 - distance` với cosine; đặt ngưỡng dựa trên **phân bố** điểm của truy vấn đúng và truy vấn ngoài phạm vi.
4. Viết test: người dùng thuộc phòng ban A không bao giờ nhận đoạn của phòng ban B (bộ lọc quyền do tầng dịch vụ thêm vào).

Tiêu chí đạt: chạy lại không nhân bản; xóa/sửa phản ánh đúng; có test quyền truy cập; ngưỡng dựa trên dữ liệu.

## Câu hỏi phỏng vấn
- *"Văn bản chính sách được sửa hàng tuần. Làm sao giữ chỉ mục đúng?"* Id xác định + xóa theo `doc_id` rồi upsert; chạy theo lịch hoặc theo sự kiện; ghi phiên bản; có kiểm tra đếm so với nguồn.
- *"Làm sao áp quyền truy cập trong RAG?"* Gắn nhãn quyền vào metadata lúc lập chỉ mục; tầng dịch vụ thêm bộ lọc từ danh tính đã xác thực vào mọi truy vấn; không để mô hình/người dùng tự chọn; có test và nhật ký.
- *"Chroma hay Pinecone?"* Tùy quy mô, vận hành, ràng buộc dữ liệu; nêu tiêu chí thay vì chọn theo thương hiệu.

## Tự kiểm tra
- [ ] Giải thích vì sao phải xóa đoạn cũ khi cập nhật
- [ ] Phân biệt distance và similarity
- [ ] Nêu được 3 tiêu chí chọn giữa các vector database
