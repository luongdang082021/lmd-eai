---
title: Pinecone - vector database được quản lý
week: 3
session: Tự đề xuất
official: no
---
## Mục tiêu học tập
- Tạo index đúng (dimension, metric, spec) và hiểu những gì **không thể đổi sau khi tạo**.
- Dùng **namespace**, metadata filter, upsert theo lô, fetch/update/delete.
- Xử lý **nhất quán cuối cùng** (eventual consistency) và giới hạn dịch vụ.
- Ước lượng chi phí và quyết định giữa dịch vụ quản lý và tự vận hành.

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **Index**: Một cơ sở dữ liệu vector trong Pinecone.
- **Namespace**: Ngăn riêng trong một index, thường dùng tách dữ liệu theo khách hàng.
- **Serverless**: Pinecone lo hạ tầng, bạn trả theo mức dùng.
- **Eventual consistency (nhất quán cuối cùng)**: Dữ liệu vừa ghi có thể chưa tìm thấy ngay, vài giây sau mới thấy.
- **Metadata filter**: Lọc kết quả theo thông tin đi kèm.

## Bối cảnh thực tế
Khi nhiều dịch vụ cần truy vấn vector, cần sẵn sàng cao và không muốn vận hành hạ tầng, dịch vụ quản lý như Pinecone giảm gánh nặng. Đổi lại: chi phí định kỳ, dữ liệu ở bên thứ ba (cần phê duyệt bảo mật), phụ thuộc nhà cung cấp, giới hạn dịch vụ. Đây là quyết định kinh doanh và bảo mật, không chỉ kỹ thuật.

Lưu ý phiên bản: SDK và gói giá thay đổi. Mọi con số giới hạn dưới đây là **minh họa**; kiểm tra tài liệu Pinecone hiện hành trước khi dựa vào.

## Mô hình tư duy
- **Index**: một tập vector cùng số chiều và metric. `dimension` và `metric` (`cosine`, `euclidean`, `dotproduct`) **cố định khi tạo**; sai thì tạo lại index.
- **Namespace**: phân vùng logic trong index; truy vấn chỉ nhìn một namespace. Hợp với **đa người thuê** (mỗi khách một namespace) và tách môi trường/phiên bản dữ liệu.
- **Record**: `id`, `values`, `metadata`. Metadata dùng để **lọc** và trả kèm; có giới hạn kích thước, nên **đừng nhét cả văn bản dài**: lưu văn bản ở kho khác, metadata giữ khóa tham chiếu (hoặc đoạn ngắn).
- **Serverless**: tạo index với `ServerlessSpec(cloud, region)`; trả theo dung lượng lưu và đơn vị đọc/ghi.

## Kiến thức cốt lõi
```python
import itertools
import os

from pinecone import Pinecone, ServerlessSpec

pc = Pinecone(api_key=os.environ["PINECONE_API_KEY"])
NAME = "policies-te3small-v1"
if NAME not in pc.list_indexes().names():
    pc.create_index(
        name=NAME, dimension=1536, metric="cosine",
        spec=ServerlessSpec(cloud="aws", region="us-east-1"),
        deletion_protection="enabled",           # chống xóa nhầm
    )
index = pc.Index(NAME)


def batched(items, size=100):
    it = iter(items)
    while batch := tuple(itertools.islice(it, size)):
        yield batch


records = [{"id": f"hr:{i}", "values": vec, "metadata": {"doc_id": "hr", "year": 2025, "genre": "policy"}}
           for i, vec in enumerate(vectors)]
for batch in batched(records, 100):                 # lô nhỏ: tránh vượt giới hạn kích thước request
    index.upsert(vectors=list(batch), namespace="tenant-a")
```
**Truy vấn có lọc**
```python
res = index.query(
    vector=query_vec, top_k=5, namespace="tenant-a", include_metadata=True,
    filter={"$and": [{"doc_id": {"$eq": "hr"}}, {"year": {"$gte": 2024}}]},
)
for m in res["matches"]:
    print(m["id"], round(m["score"], 3), m["metadata"].get("doc_id"))
```
- Với metric `cosine`, `score` là **độ giống** (**lớn là gần**), ngược với Chroma trả khoảng cách. Đọc đúng chiều.
- Toán tử lọc: `$eq`, `$ne`, `$gt`, `$gte`, `$lt`, `$lte`, `$in`, `$nin`, `$and`, `$or`.
- **Cập nhật/xóa/đọc**:
```python
index.update(id="hr:3", set_metadata={"year": 2026}, namespace="tenant-a")
index.fetch(ids=["hr:3"], namespace="tenant-a")
index.delete(ids=["hr:3"], namespace="tenant-a")
index.delete(filter={"doc_id": {"$eq": "hr"}}, namespace="tenant-a")   # xóa theo bộ lọc (tùy loại index)
print(index.describe_index_stats())       # số vector theo namespace
```
Một số thao tác (như xóa theo bộ lọc) **không khả dụng ở mọi loại index**: kiểm tra tài liệu. Cách an toàn chung: lưu danh sách id theo văn bản trong kho của bạn để xóa theo id.

## Nhất quán cuối cùng (bẫy hay gặp)
Sau `upsert`, bản ghi **chưa chắc truy vấn được ngay**: có độ trễ lan truyền. Hệ quả: test "ghi rồi truy vấn ngay" chập chờn; ứng dụng "tải lên rồi hỏi liền" thấy thiếu dữ liệu. Cách xử lý: trong test, **chờ có điều kiện** (thăm dò `describe_index_stats`/`fetch` tới khi thấy hoặc hết thời gian) thay vì `sleep` cố định; trong sản phẩm, hiển thị trạng thái "đang lập chỉ mục".

## Thiết kế đa người thuê
| Cách | Ưu | Nhược |
|---|---|---|
| Một namespace mỗi khách | Cách ly tốt, xóa dữ liệu một khách dễ (xóa namespace), truy vấn không lẫn | Nhiều namespace: kiểm tra giới hạn dịch vụ |
| Một namespace chung + metadata `tenant_id` | Ít namespace | **Một lỗi quên bộ lọc là rò rỉ dữ liệu giữa khách** |
Khuyên dùng namespace cho cách ly cứng; **tầng dịch vụ** luôn tự đặt namespace từ danh tính đã xác thực, không nhận từ đầu vào người dùng.

## Chi phí và giới hạn (cách nghĩ)
Chi phí gồm lưu trữ (số vector × số chiều × byte), đọc (mỗi truy vấn), ghi. Giảm bằng: giảm số chiều (`dimensions` của embedding), xóa dữ liệu thừa, tránh truy vấn thừa (cache), không lưu metadata lớn. **Tính trước** bằng công thức: ví dụ 1 triệu vector 1536 chiều float32 ≈ 6 GB dữ liệu thô (1,0e6 × 1536 × 4 byte) chưa tính chỉ mục và metadata; rồi đối chiếu bảng giá hiện hành. Giới hạn (kích thước lô, kích thước metadata, số namespace, tốc độ yêu cầu) có trong tài liệu: thiết kế **có xử lý lỗi 429** bằng retry/backoff (bài Production).

## Vận hành
- Đặt tên index mang phiên bản (`...-te3small-v1`) và dựng index mới khi đổi model.
- Bật bảo vệ xóa; tách khóa API theo môi trường; quyền tối thiểu.
- Theo dõi độ trễ, lỗi, số vector, chi phí; cảnh báo ngân sách.
- Có kế hoạch **khôi phục**: nguồn là sự thật, có thể dựng lại.
- Phê duyệt bảo mật/pháp lý: vị trí dữ liệu (region), hợp đồng xử lý dữ liệu.

## Sai lầm thực tế
| Sai lầm | Hậu quả |
|---|---|
| `dimension` không khớp model | Lỗi khi upsert |
| Metric không phù hợp model | Xếp hạng kém, âm thầm |
| Test ghi-rồi-đọc ngay | Test chập chờn do nhất quán cuối cùng |
| Nhét văn bản dài vào metadata | Vượt giới hạn, tốn kém |
| Một namespace chung + quên lọc tenant | Rò rỉ dữ liệu giữa khách hàng |
| Upsert từng vector một | Chậm, dễ chạm giới hạn |
| Quên xử lý 429/5xx | Lập chỉ mục hàng loạt thất bại giữa chừng |
| Không bảo vệ xóa | Xóa nhầm index production |

## Lab
1. Viết lớp `VectorStore` với giao diện `upsert/query/delete_doc` và hai cài đặt: bộ nhớ (dùng `FlatIndex` từ `lab_vector_index.py`) và Pinecone. Test cùng bộ test cho cả hai (cài đặt Pinecone chỉ chạy khi có khóa).
2. Viết bộ test "cách ly khách": dữ liệu khách A không bao giờ xuất hiện khi truy vấn với danh tính khách B (cả hai mô hình namespace).
3. Viết `wait_until(predicate, timeout)` và dùng nó trong test thay cho `sleep`.
4. Tính chi phí lưu trữ thô cho 100.000, 1 triệu vector ở 1536, 768, 256 chiều; ghi vào bảng.

Tiêu chí đạt: giao diện trừu tượng cho phép đổi backend; có test cách ly; test không phụ thuộc `sleep` cố định.

## Câu hỏi phỏng vấn
- *"Làm sao phục vụ nhiều khách hàng an toàn?"* Namespace mỗi khách do tầng dịch vụ đặt từ danh tính; test cách ly; nếu dùng metadata thì bộ lọc bắt buộc ở một chỗ duy nhất.
- *"Vì sao truy vấn ngay sau upsert không thấy dữ liệu?"* Nhất quán cuối cùng; thiết kế trạng thái chờ và kiểm thử có thăm dò.
- *"Làm sao đổi model embedding?"* Index mới có phiên bản, lập lại từ nguồn, so sánh bằng bộ đánh giá, chuyển lưu lượng, xóa index cũ.

## Tự kiểm tra
- [ ] Biết điều gì không thể đổi sau khi tạo index
- [ ] Phân biệt score (Pinecone) và distance (Chroma)
- [ ] Nêu được hai cách thiết kế đa người thuê và rủi ro của từng cách
