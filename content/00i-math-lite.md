---
title: Toán tối thiểu cho embeddings và xác suất
week: 0
session: Nền tảng
official: no
---
## Mục tiêu học tập
- Tính tay được tích vô hướng, độ dài vector, cosine similarity cho vector nhỏ.
- Giải thích được vì sao chuẩn hóa vector làm cosine, tích vô hướng và khoảng cách Euclid tương đương về thứ hạng.
- Hiểu trực giác về không gian nhiều chiều và vì sao tìm kiếm gần đúng (ANN) cần thiết.
- Dùng được xác suất cơ bản và entropy để đọc kết quả lấy mẫu của LLM.

Chạy: [w0_04_cosine.py](examples/w0_04_cosine.py), [w0_08_sampling.py](examples/w0_08_sampling.py). Các vector trong file là **đồ chơi 2 chiều tự đặt**, không phải embedding thật.

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **Vector**: Dãy số, ví dụ [0,2; -0,5; 0,9]. Embedding là vector biểu diễn ý nghĩa.
- **Cosine similarity**: Đo hai vector chỉ cùng hướng đến đâu: 1 là giống hệt hướng, 0 là không liên quan.
- **Tích vô hướng (dot product)**: Nhân từng cặp số rồi cộng lại. Dùng để đo độ giống.
- **Precision / recall**: Precision: trong số cái hệ thống tìm ra, bao nhiêu phần đúng. Recall: trong số cái đáng tìm, tìm ra được bao nhiêu phần.
- **Phân phối xác suất**: Danh sách các khả năng kèm xác suất, cộng lại bằng 1.

## Bối cảnh thực tế
Bạn sẽ không phải chứng minh định lý, nhưng khi tìm kiếm ngữ nghĩa trả kết quả lạ, bạn cần biết: có chuẩn hóa vector chưa? metric của index có khớp metric mà model embedding được huấn luyện cho không? số chiều có khớp không? Những câu hỏi này đều là toán rất nhẹ.

## Vector là gì
Vector là danh sách số có thứ tự, một **điểm** hoặc **mũi tên** trong không gian. Embedding của một đoạn văn là vector với hàng trăm đến hàng nghìn chiều (ví dụ model `text-embedding-3-small` mặc định cho 1536 chiều, bản `large` cho 3072 chiều), nhưng mọi phép tính giống hệt trường hợp 2 chiều.

Ý tưởng: mô hình embedding đặt văn bản vào không gian sao cho **nghĩa gần nhau thì vector gần nhau**. "Phở" gần "bún" hơn gần "laptop". Tìm kiếm ngữ nghĩa chỉ là: biến câu hỏi thành vector, tìm các vector tài liệu **gần nhất**.

## Ba phép tính cốt lõi, có ví dụ số
Cho `a = (3, 4)`, `b = (4, 3)`.

1. **Tích vô hướng:** `a·b = 3×4 + 4×3 = 24`.
2. **Độ dài (chuẩn L2):** `|a| = √(3²+4²) = 5`, `|b| = 5`.
3. **Cosine similarity:** `cos(a,b) = a·b / (|a||b|) = 24/25 = 0,96`.

Cosine đo **góc** giữa hai vector, bỏ qua độ dài:
| cos | Ý nghĩa |
|---|---|
| gần 1 | cùng hướng, rất giống |
| gần 0 | vuông góc, không liên quan |
| gần -1 | ngược hướng |

**Cosine distance = 1 − cosine similarity.** Khoảng cách càng nhỏ càng giống, nên cơ sở dữ liệu vector hay trả "distance" nhỏ nhất. Đừng nhầm chiều: nếu bạn nhận `score` mà metric là cosine similarity thì **lớn hơn là tốt hơn**; nếu là distance thì **nhỏ hơn là tốt hơn**.
```python
import math


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def norm(a):
    return math.sqrt(dot(a, a))


def cosine_similarity(a, b):
    return dot(a, b) / (norm(a) * norm(b))


print(cosine_similarity((3, 4), (4, 3)))          # 0.96
print(cosine_similarity((3, 4), (6, 8)))          # 1.0: cùng hướng dù độ dài khác nhau
```

## Chuẩn hóa và ba metric
Chuẩn hóa là chia vector cho độ dài để được vector **độ dài 1**. Khi mọi vector đã chuẩn hóa:
- `cosine = a·b` (tích vô hướng là cosine).
- Khoảng cách Euclid bình phương `|a−b|² = 2 − 2·cos(a,b)`.
Hệ quả: với vector đã chuẩn hóa, **ba metric cho cùng thứ hạng kết quả**. Nhiều model embedding trả vector đã chuẩn hóa (hãy kiểm tra tài liệu của model), và khi đó dùng tích vô hướng thường nhanh nhất. Khi vector **chưa** chuẩn hóa, ba metric cho thứ hạng khác nhau, và chọn sai metric làm kết quả kém mà không báo lỗi. Quy tắc: **dùng metric mà model embedding được tài liệu khuyến nghị**, và nhất quán giữa lúc lập chỉ mục với lúc truy vấn.

## Trực giác về nhiều chiều
- Trong không gian nhiều chiều, hầu hết các cặp vector ngẫu nhiên gần như **vuông góc**; cosine tập trung quanh 0. Khoảng cách giữa các điểm cũng **co cụm về cùng một giá trị** (hiện tượng "lời nguyền số chiều"). Vì vậy một điểm số 0,35 không tự nó "cao" hay "thấp": phải so với phân bố điểm của dữ liệu của bạn.
- Tìm chính xác (so với mọi vector) tốn `O(N·d)` mỗi truy vấn. Với hàng triệu vector, ta dùng **ANN (xấp xỉ láng giềng gần nhất)** như HNSW, đổi một ít độ chính xác (recall) lấy tốc độ lớn. Đây là lý do metric `recall` của chính chỉ mục cũng cần được đo.
- Có thể **giảm số chiều** (ví dụ tham số `dimensions` của model embedding mới) để tiết kiệm lưu trữ và tốc độ, đổi lại một ít chất lượng; phải đo trên dữ liệu của bạn.

## Xác suất đủ dùng
- **Phân phối xác suất:** các số không âm, tổng bằng 1. Softmax biến điểm thô (logit) thành phân phối.
- **Entropy** `H = −Σ p·log₂ p` đo mức "phân vân": phân phối nhọn (một token áp đảo) entropy thấp; phân phối phẳng entropy cao. Trong `w0_08_sampling.py` bạn thấy T tăng thì entropy tăng.
- **Kỳ vọng và phương sai** giúp đọc kết quả đo: một kết quả đánh giá đúng 8/10 ví dụ **chưa** nói được nhiều. Với tập nhỏ, sai số rất lớn; cần đủ mẫu và báo cáo khoảng tin cậy khi có thể.
- **Precision và recall** (dùng ở Tuần 5): precision = trong cái hệ thống lấy ra, bao nhiêu đúng; recall = trong cái đáng lấy, hệ thống lấy được bao nhiêu.

## Ma trận và lô (batch), đủ để đọc code
Một lô embedding là **ma trận** `N×d`. Điểm tương đồng của một truy vấn với N tài liệu là một phép nhân ma trận-vector. Thư viện như NumPy làm việc này rất nhanh nhờ vector hóa; vòng lặp Python thuần chậm hơn hàng chục đến hàng trăm lần.
```python
import numpy as np

docs = np.array([[0.9, 0.1], [0.05, 0.95], [0.85, 0.15]])
query = np.array([0.8, 0.2])
docs_n = docs / np.linalg.norm(docs, axis=1, keepdims=True)
query_n = query / np.linalg.norm(query)
scores = docs_n @ query_n                     # cosine với cả N tài liệu trong một phép nhân
top = np.argsort(-scores)[:2]                 # chỉ số của 2 tài liệu giống nhất
print(top, scores[top])
```

## Sai lầm thực tế
- Index dùng `euclidean` trong khi model được tối ưu cho `cosine` hoặc ngược lại.
- Số chiều của index không khớp số chiều embedding: lỗi ngay khi ghi.
- **Trộn embedding của hai model khác nhau** trong cùng một index: so sánh vô nghĩa. Đổi model nghĩa là phải embed lại toàn bộ.
- Đặt ngưỡng cứng kiểu "cosine > 0,8" dựa trên một ví dụ, mà không đo phân bố điểm.
- Quên rằng "distance" nhỏ mới tốt.

## Lab
1. Tự tính tay cosine của `(1,2,3)` và `(2,4,6)`, `(1,0)` và `(0,1)`, `(1,1)` và `(-1,-1)`; rồi kiểm tra bằng code.
2. Chứng minh bằng số: chuẩn hóa hai vector bất kỳ, tính `|a−b|²` và `2−2cos`; chúng phải bằng nhau (sai số làm tròn).
3. Với 4 vector của `w0_04_cosine.py`, thêm 4 từ mới tự đặt và kiểm tra từ nào gần nhất. Giải thích vì sao các vector "đồ chơi" này **không** thể phân biệt nghĩa tinh vi như embedding thật.
4. Sinh 1000 vector ngẫu nhiên 1536 chiều (chuẩn hóa), tính cosine của 1000 cặp, vẽ histogram hoặc in trung bình và độ lệch chuẩn; nhận xét.

Tiêu chí đạt: kết quả tay và code khớp; viết được 3 câu giải thích vì sao ba metric trùng thứ hạng khi đã chuẩn hóa.

## Câu hỏi phỏng vấn
- *"Khi nào cosine và dot product cho cùng kết quả?"* Khi các vector đã được chuẩn hóa độ dài 1.
- *"Vì sao không thể trộn embedding của hai model trong cùng index?"* Mỗi model tạo không gian riêng; vị trí và số chiều không có ý nghĩa chung, nên khoảng cách giữa chúng vô nghĩa.

## Tự kiểm tra
- [ ] Tính tay được cosine của hai vector nhỏ
- [ ] Giải thích được vì sao chuẩn hóa làm ba metric tương đương về thứ hạng
- [ ] Biết "distance nhỏ" mới là tốt và điểm tương đồng lớn mới là tốt
