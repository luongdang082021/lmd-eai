---
title: Python thực chiến - thiết kế công cụ dòng lệnh đáng tin cậy (Assignment 01)
week: 1
session: Session 1
official: yes
---
## Mục tiêu học tập
- Biến một yêu cầu mơ hồ thành **đặc tả có thể kiểm thử**: hành vi, trường hợp biên, mã thoát.
- Tách **lõi nghiệp vụ** khỏi **giao diện** để test được không cần chạy dòng lệnh.
- Lưu dữ liệu an toàn: ghi nguyên tử, phiên bản hóa schema, xử lý file hỏng.
- Viết test `pytest` cho cả lõi và CLI, dùng `tmp_path`.

Mã mẫu: [a01_task_manager.py](examples/a01_task_manager.py). Đây là gợi ý tự soạn; hãy đối chiếu đề chính thức khi nộp. Nếu thấy khó, hãy ôn [Python từ con số 0](#/lesson/00c-python-zero) và [Python cho kỹ sư AI](#/lesson/00d-python-for-ai).

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **CLI**: Chương trình chạy bằng dòng lệnh, không có giao diện đồ họa.
- **Lõi nghiệp vụ**: Phần code xử lý logic chính, tách khỏi phần nhập xuất, nên test được dễ dàng.
- **Test đơn vị (unit test)**: Đoạn code nhỏ tự kiểm tra một hàm có chạy đúng không.
- **Type hint**: Chú thích kiểu dữ liệu (số, chữ) giúp đọc và kiểm tra code dễ hơn.

## Bối cảnh thực tế
Công cụ dòng lệnh nhỏ như thế này là bài kiểm tra tốt về **kỷ luật kỹ thuật**: nó đơn giản nên không có chỗ che giấu. Người review nhìn vào đó và thấy ngay bạn có nghĩ đến dữ liệu hỏng, dữ liệu rỗng, hai tiến trình ghi cùng lúc, hay chỉ làm "đường vui vẻ" (happy path). Những thói quen này chuyển thẳng sang việc xây hệ thống LLM: xử lý đầu ra sai định dạng, lưu trạng thái hội thoại, ghi log an toàn.

## Từ yêu cầu đến đặc tả
Yêu cầu gốc: "thêm, liệt kê, hoàn thành, xóa công việc; lưu vào JSON". Trước khi viết code, hãy hỏi cho rõ và **ghi quyết định ra giấy**:

| Câu hỏi | Quyết định trong bản mẫu | Lý do |
|---|---|---|
| Id sinh thế nào? Xóa task #3 rồi thêm mới có lấy lại #3 không? | Dùng bộ đếm `next_id` lưu trong file, **không bao giờ dùng lại id** | Id dùng lại làm "task #3" ở log cũ trỏ nhầm sang việc khác |
| Tiêu đề rỗng hoặc toàn dấu cách? | Từ chối, mã thoát 1, báo lỗi ra `stderr` | Dữ liệu rác là nợ kỹ thuật |
| Tiêu đề quá dài? | Giới hạn 200 ký tự | Chặn dữ liệu bất thường sớm |
| `done 99` khi không có task #99? | Lỗi rõ ràng, mã thoát 1 | Script gọi được CLI cần dựa vào mã thoát |
| File dữ liệu hỏng (JSON sai)? | Dừng và báo, **không tự ghi đè** | Ghi đè sẽ mất dữ liệu người dùng còn cứu được |
| Mất điện khi đang ghi? | Ghi nguyên tử (file tạm + đổi tên) | File cũ vẫn nguyên vẹn |
| Cấu trúc file đổi trong tương lai? | Có trường `version` | Cho phép nâng cấp dần |

Một đặc tả tốt còn nêu **điều ngoài phạm vi**: ví dụ "không hỗ trợ nhiều người ghi đồng thời". Ghi ra điều đó là trung thực và giúp người sau.

## Kiến trúc: lõi và giao diện
```text
CLI (argparse, print, mã thoát)  ──►  TaskStore (thêm/hoàn thành/xóa, validate, lưu)
        dễ thay (web, bot)                    thuần logic, test trực tiếp
```
Nguyên tắc: **lõi không `print` và không `sys.exit`**; nó trả giá trị hoặc ném ngoại lệ nghiệp vụ (`TaskError`). Giao diện bắt ngoại lệ, in thông báo, chọn mã thoát. Cùng một nguyên tắc sẽ dùng khi tách "gọi LLM" khỏi "xử lý kết quả".

## Ghi dữ liệu nguyên tử
```python
import json
import os
import tempfile
from pathlib import Path


def atomic_write_json(path: Path, payload: dict) -> None:
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")   # cùng thư mục => đổi tên là nguyên tử
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
        os.replace(tmp, path)                                    # thay thế nguyên tử
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise
```
Ghi trực tiếp `path.write_text(...)` nghĩa là nếu tiến trình chết giữa chừng, bạn còn một file cụt, và lần chạy sau đọc ra `JSONDecodeError`. Ghi nguyên tử là mẫu bạn sẽ gặp lại khi lưu chỉ mục vector, checkpoint và cache.

**Giới hạn cần nói thẳng:** hai lệnh chạy **đồng thời** vẫn có thể ghi đè lẫn nhau (đọc-sửa-ghi không có khóa). Nếu cần, dùng khóa file hoặc chuyển sang SQLite. Biết giới hạn của giải pháp là một phần của thiết kế.

## Test lõi và CLI
```python
import json
import subprocess
import sys

import pytest

from a01_task_manager import TaskError, TaskStore


def test_ids_are_never_reused(tmp_path):
    store = TaskStore(tmp_path / "t.json")
    first = store.add("A")["id"]
    store.delete(first)
    assert store.add("B")["id"] == first + 1


@pytest.mark.parametrize("title", ["", "   ", "x" * 201])
def test_rejects_bad_titles(tmp_path, title):
    with pytest.raises(TaskError):
        TaskStore(tmp_path / "t.json").add(title)


def test_corrupt_file_is_not_overwritten(tmp_path):
    path = tmp_path / "t.json"
    path.write_text("{khong phai json", encoding="utf-8")
    with pytest.raises(TaskError):
        TaskStore(path)
    assert path.read_text(encoding="utf-8") == "{khong phai json"


def test_vietnamese_round_trip(tmp_path):
    path = tmp_path / "t.json"
    store = TaskStore(path)
    store.add("Học RAG và Agent")
    store.save()
    assert "Học RAG" in path.read_text(encoding="utf-8")        # ensure_ascii=False
    assert TaskStore(path).tasks[0]["title"] == "Học RAG và Agent"


def test_cli_exit_codes(tmp_path):
    script = "examples/a01_task_manager.py"
    base = [sys.executable, script, "--db", str(tmp_path / "t.json")]
    assert subprocess.run([*base, "add", "X"]).returncode == 0
    assert subprocess.run([*base, "done", "99"]).returncode == 1
```
Điểm đáng chú ý: test **tên theo hành vi**, một test một ý, có ca xấu (rỗng, quá dài, file hỏng) chứ không chỉ ca đẹp.

## Sai lầm thực tế
| Sai lầm | Hậu quả | Cách tránh |
|---|---|---|
| `max(id)+1` để sinh id | Xóa task cuối rồi thêm lại ra id trùng | Bộ đếm lưu trong file |
| `except Exception: pass` khi đọc file | Nuốt lỗi, rồi ghi đè dữ liệu cũ bằng danh sách rỗng | Bắt lỗi cụ thể, dừng và báo |
| `print` trong lõi | Không dùng lại được, test khó | Trả giá trị; để giao diện in |
| Quên `encoding="utf-8"` | Tiếng Việt hỏng trên Windows | Luôn chỉ rõ encoding |
| Đường dẫn tương đối `tasks.json` cố định | Dữ liệu nằm lẫn lộn tùy thư mục chạy | Cho phép `--db` hoặc biến môi trường |
| Không có test cho ca lỗi | Lỗi chỉ lộ ra ở máy người dùng | Mỗi nhánh lỗi một test |

## Vận hành và chất lượng
- `ruff check .` sạch, mọi hàm có gợi ý kiểu và docstring một dòng.
- Thông báo lỗi nói **điều gì sai** và **người dùng làm gì tiếp**.
- README có ví dụ chạy và mô tả mã thoát.
- Không commit `tasks.json` của riêng bạn (đã có trong `.gitignore`).

## Lab (Assignment 01 mở rộng)
Hoàn thành yêu cầu gốc, rồi thêm **3 tính năng** từ danh sách (chọn theo độ khó tăng dần):
1. Lệnh `edit <id> "<tiêu đề mới>"`.
2. Hạn chót `--due 2026-12-31` và `list --overdue` (xử lý ngày sai định dạng).
3. Mức ưu tiên và sắp xếp theo ưu tiên.
4. Lệnh `search <từ>` không phân biệt hoa thường và dấu tiếng Việt.
5. Xuất ra CSV bằng thư viện chuẩn.
6. Chuyển lưu trữ sang SQLite và giữ nguyên giao diện lõi.

Tiêu chí đạt (chấm 100 điểm): hành vi đúng đặc tả (30); xử lý lỗi và ca biên (25); test, gồm ca xấu và CLI (25); thiết kế tách lõi/giao diện và ghi dữ liệu an toàn (10); README và chất lượng code (10).

## Câu hỏi phỏng vấn
- *"Vì sao ghi file bằng cách ghi file tạm rồi đổi tên?"* Đổi tên trong cùng hệ thống file là nguyên tử, nên người đọc thấy hoặc bản cũ nguyên vẹn hoặc bản mới hoàn chỉnh, không bao giờ thấy file dang dở.
- *"Làm sao mở rộng để nhiều người dùng đồng thời?"* Chuyển sang cơ sở dữ liệu có giao dịch (SQLite/PostgreSQL) hoặc dùng khóa; tách lớp lưu trữ khỏi lõi để thay không ảnh hưởng nghiệp vụ.
- *"Khác gì giữa lỗi nghiệp vụ và lỗi lập trình?"* Nghiệp vụ là do đầu vào người dùng và có thể báo thân thiện (`TaskError`); lập trình là bug cần traceback để sửa; không gộp chung.

## Tự kiểm tra
- [ ] Viết được đặc tả có bảng quyết định cho một yêu cầu mơ hồ
- [ ] Giải thích được ghi nguyên tử và giới hạn còn lại của nó
- [ ] Có test cho ít nhất 3 ca lỗi, không chỉ ca đẹp
