"""Assignment 01: quản lý công việc bằng dòng lệnh.
   python a01_task_manager.py add "Học RAG" | list | done 1 | delete 1
"""
import argparse
import json
from pathlib import Path

DB = Path("tasks.json")


def load() -> list[dict]:
    return json.loads(DB.read_text(encoding="utf-8")) if DB.exists() else []


def save(tasks: list[dict]) -> None:
    DB.write_text(json.dumps(tasks, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Task manager")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("add").add_argument("title")
    sub.add_parser("list")
    for name in ("done", "delete"):
        sub.add_parser(name).add_argument("id", type=int)
    args = parser.parse_args()
    tasks = load()

    if args.cmd == "add":
        new_id = max((t["id"] for t in tasks), default=0) + 1
        tasks.append({"id": new_id, "title": args.title, "done": False})
        print(f"Đã thêm #{new_id}")
    elif args.cmd == "list":
        for t in tasks:
            print(f"[{'x' if t['done'] else ' '}] {t['id']}. {t['title']}")
        return
    else:
        task = next((t for t in tasks if t["id"] == args.id), None)
        if task is None:
            raise SystemExit(f"Không có task #{args.id}")
        if args.cmd == "done":
            task["done"] = True
        else:
            tasks.remove(task)
        print("OK")
    save(tasks)


if __name__ == "__main__":
    main()
