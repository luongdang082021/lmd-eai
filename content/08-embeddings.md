---
title: Embeddings, tìm kiếm ngữ nghĩa và gợi ý
week: 3
session: Tự đề xuất
official: no
---
Embedding biến văn bản thành vector. Nghĩa gần nhau thì vector gần nhau.

```python
def embed(texts):
    r = client.embeddings.create(model="text-embedding-3-small", input=texts)
    return [d.embedding for d in r.data]
```

## Cosine distance
Càng nhỏ càng giống (0 = cùng hướng, 2 = ngược hướng).
```python
from scipy.spatial import distance

def closest(query_vec, vectors, n=3):
    scored = [(distance.cosine(query_vec, v), i) for i, v in enumerate(vectors)]
    return sorted(scored)[:n]
```

## Ứng dụng
| Bài toán | Cách làm |
|---|---|
| Tìm kiếm | embed câu truy vấn, lấy n gần nhất |
| Gợi ý | embed sản phẩm đã xem; nhiều sản phẩm thì lấy trung bình; loại cái đã xem |
| Phân loại zero-shot | embed **mô tả** từng nhãn, chọn nhãn gần nhất |

Gộp tiêu đề, mô tả, danh mục, tính năng vào một chuỗi giúp kết quả tốt hơn.
