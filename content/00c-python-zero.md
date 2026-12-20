---
title: Python từ con số 0
week: 0
session: Nền tảng
official: no
---
## Mục tiêu học tập
- Viết được chương trình Python có biến, điều kiện, vòng lặp, hàm, xử lý lỗi, đọc/ghi file JSON.
- Hiểu mô hình dữ liệu đủ để tránh các lỗi kinh điển (đối tượng khả biến, tham chiếu, tham số mặc định).
- Đọc traceback, gỡ lỗi có hệ thống, và tự kiểm chứng code bằng `assert`.

Code chạy được: [w0_01_python_basics.py](examples/w0_01_python_basics.py). Đáp án bài tập: [w0_01b_python_solutions.py](examples/w0_01b_python_solutions.py) (tự làm trước khi xem).

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **Biến**: Cái hộp có tên để cất một giá trị.
- **Hàm (function)**: Đoạn code có tên, gọi nhiều lần được.
- **List / dict**: List là danh sách có thứ tự. Dict là bảng tra cứu theo tên (khóa → giá trị).
- **Exception**: Lỗi xảy ra khi chạy. Có thể bắt bằng try/except để chương trình không sập.
- **Mutable / immutable**: Mutable (khả biến) là có thể sửa tại chỗ như list. Immutable (bất biến) là không sửa được như chuỗi.

## Bối cảnh thực tế
Công việc AI engineer có khoảng 80% là Python "thường": nhận JSON, làm sạch, gọi API, kiểm tra kết quả, ghi log. Ít khi bạn viết thuật toán phức tạp; bạn viết **keo dán đáng tin cậy** giữa các hệ thống. Điều làm bạn chậm không phải cú pháp mà là các lỗi tinh vi về dữ liệu.

## Giá trị và kiểu dữ liệu
```python
name = "Lan"           # str: chuỗi không đổi (immutable)
age = 25               # int
price = 9.5            # float - cẩn thận sai số: 0.1 + 0.2 != 0.3
is_done = False        # bool
nothing = None         # "không có giá trị", kiểm tra bằng `is None`
print(f"{name} {age} tuổi, giá {price:.2f}")   # f-string, định dạng 2 chữ số thập phân
```
- Kiểu **bất biến** (immutable): `int`, `float`, `str`, `tuple`. Kiểu **khả biến** (mutable): `list`, `dict`, `set`.
- Đây là gốc rễ của lỗi tham chiếu bên dưới.

## Điều kiện và vòng lặp
```python
score = 7
if score >= 8:
    label = "Giỏi"
elif score >= 5:
    label = "Đạt"
else:
    label = "Chưa đạt"

for i, skill in enumerate(["Python", "API", "RAG"], start=1):
    print(i, skill)

total = 0
while total < 10:
    total += 3
```
Python dùng **thụt đầu dòng** (4 dấu cách) để chia khối. `elif` chỉ chạy khi các nhánh trước sai. Giá trị "falsy": `0`, `""`, `[]`, `{}`, `None` đều coi như sai, nên `if not items:` là cách kiểm tra rỗng chuẩn.

## Danh sách, từ điển, tập hợp
```python
skills = ["Python", "API", "RAG"]
skills.append("Agent")
print(skills[0], skills[-1], skills[1:3], len(skills))   # chỉ số, phần tử cuối, cắt lát

task = {"id": 1, "title": "Học Python", "done": False}
print(task["title"], task.get("owner"), task.get("owner", "chưa gán"))

unique = {"a", "b", "a"}                # set: không trùng, kiểm tra thuộc rất nhanh
pairs = [(1, "x"), (2, "y")]            # tuple: bộ giá trị cố định
first, second = pairs                   # unpacking
```
`dict[khóa]` ném `KeyError` nếu thiếu, `dict.get(khóa)` trả `None`. Chọn có chủ đích: lỗi to khi dữ liệu **phải** có, `get` khi tùy chọn.

**Comprehension** là cách viết gọn việc lọc/biến đổi:
```python
tasks = [{"id": 1, "title": "A", "done": True}, {"id": 2, "title": "B", "done": False}]
open_titles = [t["title"] for t in tasks if not t["done"]]
by_id = {t["id"]: t for t in tasks}                    # dict comprehension
ranked = sorted(tasks, key=lambda t: t["title"], reverse=True)
```

## Hàm
```python
def average(numbers: list[float]) -> float:
    """Trung bình cộng; danh sách rỗng trả 0."""
    if not numbers:
        return 0.0
    return sum(numbers) / len(numbers)


def greet(name: str, *, polite: bool = True) -> str:
    return f"Chào {name}" + (", rất vui được gặp" if polite else "")
```
- Gợi ý kiểu (`list[float]`, `-> float`) không bắt buộc lúc chạy nhưng giúp trình soạn thảo và người đọc hiểu; ta sẽ dùng nhiều.
- Tham số sau dấu `*` là **bắt buộc đặt tên** khi gọi, giúp code gọi rõ ràng (`greet("An", polite=False)`).

## Ba lỗi kinh điển về dữ liệu khả biến
```python
# 1) Tham số mặc định khả biến: danh sách được DÙNG CHUNG giữa các lần gọi
def add_bad(item, bucket=[]):
    bucket.append(item)
    return bucket

print(add_bad(1), add_bad(2))      # [1, 2] [1, 2]  <- bất ngờ!

def add_good(item, bucket=None):
    bucket = [] if bucket is None else bucket
    bucket.append(item)
    return bucket

# 2) Gán không sao chép: hai tên cùng trỏ một danh sách
a = [1, 2]
b = a
b.append(3)
print(a)                           # [1, 2, 3]
c = a.copy()                       # sao chép nông (shallow); lồng nhau cần copy.deepcopy

# 3) Sửa danh sách trong khi lặp qua nó
nums = [1, 2, 3, 4]
nums = [n for n in nums if n % 2 == 0]   # tạo danh sách mới thay vì xóa trong vòng lặp
```
Khi `messages` của chatbot "tự dưng có tin nhắn lạ", 9/10 là một trong ba lỗi này.

## Chuỗi, file và mã hóa
```python
text = "  Xin chào, thế giới  "
print(text.strip().lower().split(","))
print(", ".join(["a", "b", "c"]))
print("chào" in text, text.replace("chào", "hi"))

import json
from pathlib import Path

data = {"tasks": [{"id": 1, "title": "Học RAG"}]}
path = Path("data.json")
path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
loaded = json.loads(path.read_text(encoding="utf-8"))
print(loaded["tasks"][0]["title"])
```
Luôn chỉ rõ `encoding="utf-8"` (đặc biệt trên Windows) và `ensure_ascii=False` để giữ tiếng Việt đọc được trong JSON.

## Lỗi, ngoại lệ và traceback
```text
Traceback (most recent call last):
  File "demo.py", line 3, in <module>
    print(task["owner"])
KeyError: 'owner'
```
Đọc **từ dòng cuối**: loại lỗi và chi tiết; dòng ngay trên cho biết file và số dòng. Xử lý lỗi **dự đoán được**, và chỉ bắt lỗi cụ thể:
```python
def parse_int(text: str, default: int = 0) -> int:
    try:
        return int(text)
    except ValueError:        # KHÔNG dùng `except:` trần: sẽ che cả lỗi thật
        return default


def load_config(path: str) -> dict:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise RuntimeError(f"Không thấy file cấu hình: {path}") from error
```
`raise ... from error` giữ nguyên nguyên nhân gốc trong traceback. Quy tắc: **bắt lỗi ở nơi bạn biết cách xử lý**, còn lại để nổi lên.

## Gỡ lỗi có hệ thống
1. Tái hiện lỗi ổn định, thu nhỏ ví dụ (xóa dần cho đến khi còn đoạn ngắn nhất vẫn lỗi).
2. In giá trị trung gian hoặc đặt `breakpoint()` để dừng và kiểm tra biến.
3. Nêu giả thuyết, **dự đoán** kết quả, rồi chạy kiểm chứng. Sai dự đoán nghĩa là mô hình tinh thần của bạn về code chưa đúng.
4. Sửa nguyên nhân gốc, thêm một `assert` hoặc test để lỗi không quay lại.

## Mô-đun và chạy như chương trình
```python
import sys


def main(argv: list[str]) -> int:
    print("Xin chào", argv[1] if len(argv) > 1 else "bạn")
    return 0


if __name__ == "__main__":      # chỉ chạy khi file được chạy trực tiếp, không chạy khi bị import
    sys.exit(main(sys.argv))
```

## Lab
Tự viết (đáp án ở file solutions, chạy `python w0_01b_python_solutions.py`; không in gì là đạt):
1. `average(numbers)` trả trung bình, rỗng trả 0.
2. `count_words(text)` đếm số lần mỗi từ, không phân biệt hoa thường.
3. `open_titles(tasks)` trả tiêu đề các task chưa xong.
4. `is_palindrome(text)` bỏ qua dấu cách và dấu câu.
5. `save_and_load(items, path)` ghi list dict ra JSON rồi đọc lại, giữ nguyên tiếng Việt.
6. Mở rộng: viết thêm 3 `assert` cho **trường hợp biên** của mỗi hàm (rỗng, một phần tử, ký tự đặc biệt).

Tiêu chí đạt: mọi `assert` đạt; không có `except:` trần; mọi hàm có docstring một dòng và gợi ý kiểu.

## Câu hỏi phỏng vấn
- *"Vì sao `def f(x, items=[])` nguy hiểm?"* Giá trị mặc định được tạo **một lần** khi định nghĩa hàm và dùng chung giữa các lần gọi; phải dùng `None` rồi tạo mới trong thân hàm.
- *"Khác biệt `is` và `==`?"* `==` so sánh giá trị, `is` so sánh danh tính đối tượng; dùng `is` cho `None`.

## Tự kiểm tra
- [ ] Giải thích được ba lỗi kinh điển về dữ liệu khả biến
- [ ] Đọc traceback từ dưới lên và chỉ ra file, dòng, loại lỗi
- [ ] Viết được `try/except` bắt đúng lỗi cụ thể
