---
title: Python từ con số 0
week: 0
session: Nền tảng
official: no
---
**Mục tiêu:** đủ Python để làm Assignment 01. Code chạy được ở [w0_01_python_basics.py](examples/w0_01_python_basics.py).

## Biến và kiểu dữ liệu
```python
name = "Lan"          # str (chuỗi)
age = 25              # int (số nguyên)
price = 9.5           # float (số thực)
is_done = False       # bool (đúng/sai)
print(f"{name} {age} tuổi")      # f-string: chèn biến vào chuỗi
```

## Điều kiện
```python
score = 7
if score >= 8:
    print("Giỏi")
elif score >= 5:
    print("Đạt")
else:
    print("Chưa đạt")
```
Python dùng **thụt đầu dòng** (4 dấu cách) để chia khối. Thụt sai là lỗi.

## Danh sách và vòng lặp
```python
skills = ["Python", "API", "RAG"]
skills.append("Agent")
for s in skills:
    print(s)
for i, s in enumerate(skills):
    print(i, s)
print(len(skills), skills[0], skills[-1])   # -1 là phần tử cuối
```

## Từ điển (dict) - nền tảng của JSON
```python
task = {"id": 1, "title": "Học Python", "done": False}
print(task["title"])
task["done"] = True
print(task.get("owner"))        # None nếu không có khóa, không báo lỗi
```
Danh sách các dict là cấu trúc bạn sẽ gặp mọi nơi:
```python
tasks = [{"id": 1, "title": "A", "done": True},
         {"id": 2, "title": "B", "done": False}]
open_titles = [t["title"] for t in tasks if not t["done"]]   # list comprehension
```

## Hàm
```python
def average(numbers):
    if not numbers:
        return 0
    return sum(numbers) / len(numbers)

print(average([6, 8, 10]))   # 8.0
```

## Import và thư viện
```python
import json
import os
from pathlib import Path
```

## Đọc và ghi file JSON
```python
import json
from pathlib import Path

data = {"tasks": [{"id": 1, "title": "Học RAG"}]}
Path("data.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
loaded = json.loads(Path("data.json").read_text(encoding="utf-8"))
print(loaded["tasks"][0]["title"])
```

## Lỗi và cách đọc traceback
```text
Traceback (most recent call last):
  File "demo.py", line 3, in <module>
    print(task["owner"])
KeyError: 'owner'
```
Đọc từ **dòng cuối**: loại lỗi (`KeyError`) và chi tiết (`'owner'`). Dòng ngay trên cho biết file và số dòng. Xử lý lỗi dự đoán được:
```python
try:
    value = int("abc")
except ValueError:
    value = 0
```

## Bài tập tự làm
1. Hàm `average(numbers)` trả trung bình, danh sách rỗng trả 0.
2. Hàm `count_words(text)` trả dict đếm số lần mỗi từ (không phân biệt hoa thường).
3. Hàm `open_titles(tasks)` trả tiêu đề các task chưa xong.
4. Hàm `is_palindrome(text)` bỏ qua dấu cách và dấu câu (sẽ dùng làm tool ở Tuần 5).
5. Ghi một list các dict ra file JSON rồi đọc lại.

Tự làm trước, rồi so với đáp án ở [w0_01b_python_solutions.py](examples/w0_01b_python_solutions.py).

## Checklist
- [ ] Phân biệt được list và dict
- [ ] Viết được hàm có `return`
- [ ] Đọc được dòng cuối của traceback
