---
title: Toán tối thiểu cho embeddings
week: 0
session: Nền tảng
official: no
---
**Mục tiêu:** hiểu vector và độ tương đồng đủ để học Tuần 3. Chạy [w0_04_cosine.py](examples/w0_04_cosine.py).

## Vector là gì
Vector là một **danh sách số**. Trong 2 chiều, nó là một điểm hoặc một mũi tên:
```python
pho = (0.9, 0.1)       # (mức "đồ ăn", mức "công nghệ")
laptop = (0.05, 0.95)
```
Embedding thật có hàng trăm đến hàng nghìn chiều (ví dụ `text-embedding-3-small` mặc định 1536), nhưng cách tính y hệt.

## Ý tưởng
Một mô hình embedding biến văn bản thành vector sao cho **nghĩa gần nhau thì vector gần nhau**. Ví dụ "phở" gần "bún" hơn gần "laptop". Tìm kiếm theo ngữ nghĩa chỉ là: tìm vector gần vector câu hỏi nhất.

Các vector trong file ví dụ là **đồ chơi tự đặt** để dễ hình dung, không phải embedding thật.

## Đo "gần" bằng cosine
Cosine similarity đo **góc** giữa hai vector:
| Cosine similarity | Nghĩa |
|---|---|
| gần 1 | cùng hướng, rất giống |
| gần 0 | không liên quan |
| gần -1 | ngược hướng |

**Cosine distance = 1 - cosine similarity.** Distance nhỏ nghĩa là giống. Vì vậy ở Tuần 3 bạn chọn kết quả có distance **nhỏ nhất**.

```python
import math

def dot(a, b):
    return sum(x * y for x, y in zip(a, b))

def cosine_similarity(a, b):
    return dot(a, b) / (math.sqrt(dot(a, a)) * math.sqrt(dot(b, b)))
```

## Trung bình vector
Muốn đại diện cho sở thích của người dùng qua nhiều sản phẩm, lấy trung bình từng chiều. Đó là `np.mean(vectors, axis=0)` ở bài gợi ý sản phẩm.

## Checklist
- [ ] Giải thích được vì sao cosine distance nhỏ nghĩa là giống
- [ ] Biết `dimension` của index phải bằng số chiều của embedding
