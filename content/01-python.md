---
title: Python cho lập trình viên
week: 1
session: Session 1
official: yes
---
**Mục tiêu:** đủ Python để viết công cụ dòng lệnh và gọi API.

## Kiểu dữ liệu hay dùng
| Kiểu | Ví dụ | Dùng khi |
|---|---|---|
| list | `[1, 2, 3]` | danh sách có thứ tự |
| dict | `{"id": 1, "title": "Học"}` | bản ghi, JSON |
| tuple | `("a", 1)` | cặp giá trị không đổi |
| set | `{"a", "b"}` | loại trùng |

```python
tasks = [{"id": 1, "title": "Học Python", "done": False}]
titles = [t["title"] for t in tasks if not t["done"]]   # list comprehension

for i, t in enumerate(tasks):
    print(i, t["title"])
```

## Hàm, lỗi và file JSON
```python
import json
from pathlib import Path

def load(path: str) -> list[dict]:
    file = Path(path)
    if not file.exists():
        return []
    try:
        return json.loads(file.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise SystemExit(f"File hỏng: {e}")
```

## Môi trường và bí mật
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r examples/requirements.txt
export OPENAI_API_KEY="..."      # không ghi key vào code, không commit
```

**Bài tập:** Assignment 01 - `examples/a01_task_manager.py`.
