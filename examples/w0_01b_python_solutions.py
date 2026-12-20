"""Đáp án bài tập Python Tuần 0. Hãy tự làm trước khi xem.
   Chạy: python w0_01b_python_solutions.py  (không in gì nghĩa là mọi kiểm tra đều đạt)
"""
import json
import tempfile
from pathlib import Path


def average(numbers):
    return sum(numbers) / len(numbers) if numbers else 0


def count_words(text):
    counts = {}
    for word in text.lower().split():
        counts[word] = counts.get(word, 0) + 1
    return counts


def open_titles(tasks):
    return [t["title"] for t in tasks if not t["done"]]


def is_palindrome(text):
    cleaned = "".join(c.lower() for c in text if c.isalnum())
    return cleaned == cleaned[::-1]


def save_and_load(items, path):
    Path(path).write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    return json.loads(Path(path).read_text(encoding="utf-8"))


if __name__ == "__main__":
    assert average([6, 8, 10]) == 8 and average([]) == 0
    assert count_words("Go go GO stop") == {"go": 3, "stop": 1}
    assert open_titles([{"title": "A", "done": True}, {"title": "B", "done": False}]) == ["B"]
    assert is_palindrome("Never odd or even") and not is_palindrome("hello")
    with tempfile.TemporaryDirectory() as folder:
        data = [{"id": 1, "title": "Học RAG"}]
        assert save_and_load(data, Path(folder) / "t.json") == data
