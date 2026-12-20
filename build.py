"""Gộp content/*.md và quiz.json thành assets/data.js.  pip install markdown && python build.py"""
import json
import pathlib
import re

import markdown

root = pathlib.Path(__file__).parent
LIST_ITEM = re.compile(r"^\s*([-*+]|\d+\.)\s")


def blank_before_lists(text):
    """Python-Markdown cần dòng trống trước danh sách; thêm để danh sách không dính vào đoạn."""
    out, fence, prev = [], False, ""
    for line in text.split("\n"):
        if line.startswith("```"):
            fence = not fence
        elif not fence and LIST_ITEM.match(line) and prev.strip() and not LIST_ITEM.match(prev) \
                and not prev.startswith((" ", "\t", "|", "#", ">")):
            out.append("")
        out.append(line)
        prev = line
    return "\n".join(out)


lessons = []
for path in sorted((root / "content").glob("*.md")):
    _, head, body = path.read_text(encoding="utf-8").split("---\n", 2)
    meta = dict(line.split(": ", 1) for line in head.strip().splitlines())
    html = markdown.markdown(blank_before_lists(body), extensions=["tables", "fenced_code"])
    lessons.append({"id": path.stem, **meta, "week": int(meta["week"]),
                    "official": meta["official"] == "yes",
                    "html": html.replace("<li>[ ] ", "<li>☐ ")})
quiz = json.loads((root / "content/quiz.json").read_text(encoding="utf-8"))
glossary = json.loads((root / "content/glossary.json").read_text(encoding="utf-8"))
data = {"lessons": lessons, "quiz": quiz, "glossary": glossary}
(root / "assets/data.js").write_text(
    "window.DATA=" + json.dumps(data, ensure_ascii=False) + ";\n", encoding="utf-8")
print(len(lessons), "bài,", len(quiz), "câu quiz,", len(glossary), "thuật ngữ")
