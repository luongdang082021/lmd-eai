"""Assignment 01: quản lý công việc bằng dòng lệnh (bản thiết kế chắc chắn).
python a01_task_manager.py add "Học RAG" | list | done 1 | delete 1
Tách LÕI (TaskStore, không in ra, không thoát chương trình) khỏi GIAO DIỆN (argparse/print)
để lõi test được mà không cần chạy dòng lệnh.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

SCHEMA_VERSION = 1
MAX_TITLE = 200


class TaskError(Exception):
    """Lỗi nghiệp vụ mà người dùng sửa được (không phải lỗi lập trình)."""


class TaskStore:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.tasks: list[dict] = []
        self.next_id = 1
        self._load()

    def _load(self) -> None:
        if not self.path.exists():
            return
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if isinstance(data, list):  # tương thích bản cũ: chỉ là danh sách
                data = {
                    "version": 1,
                    "next_id": 1 + max((t["id"] for t in data), default=0),
                    "tasks": data,
                }
            self.tasks, self.next_id = data["tasks"], data["next_id"]
        except (json.JSONDecodeError, KeyError, TypeError) as error:
            raise TaskError(
                f"File dữ liệu hỏng ({self.path}): {error}. Hãy sao lưu rồi xóa file."
            ) from error

    def save(self) -> None:
        """Ghi nguyên tử: ghi file tạm rồi đổi tên. Mất điện giữa chừng không làm hỏng file cũ."""
        payload = {"version": SCHEMA_VERSION, "next_id": self.next_id, "tasks": self.tasks}
        fd, tmp = tempfile.mkstemp(dir=self.path.parent or ".", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(payload, handle, ensure_ascii=False, indent=2)
            os.replace(tmp, self.path)
        except BaseException:
            Path(tmp).unlink(missing_ok=True)
            raise

    def add(self, title: str) -> dict:
        title = title.strip()
        if not title:
            raise TaskError("Tiêu đề không được để trống")
        if len(title) > MAX_TITLE:
            raise TaskError(f"Tiêu đề quá dài (tối đa {MAX_TITLE} ký tự)")
        task = {"id": self.next_id, "title": title, "done": False}
        self.next_id += 1  # id không bao giờ được dùng lại
        self.tasks.append(task)
        return task

    def get(self, task_id: int) -> dict:
        for task in self.tasks:
            if task["id"] == task_id:
                return task
        raise TaskError(f"Không có task #{task_id}")

    def complete(self, task_id: int) -> dict:
        task = self.get(task_id)
        task["done"] = True
        return task

    def delete(self, task_id: int) -> None:
        self.tasks.remove(self.get(task_id))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Task manager")
    parser.add_argument(
        "--db", default=os.getenv("TASKS_DB", "tasks.json"), help="đường dẫn file dữ liệu"
    )
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("add").add_argument("title")
    sub.add_parser("list")
    for name in ("done", "delete"):
        sub.add_parser(name).add_argument("id", type=int)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        store = TaskStore(Path(args.db))
        if args.cmd == "list":
            for t in store.tasks:
                print(f"[{'x' if t['done'] else ' '}] {t['id']}. {t['title']}")
            return 0
        if args.cmd == "add":
            print(f"Đã thêm #{store.add(args.title)['id']}")
        elif args.cmd == "done":
            store.complete(args.id)
            print("OK")
        else:
            store.delete(args.id)
            print("OK")
        store.save()
        return 0
    except TaskError as error:
        print(f"Lỗi: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
