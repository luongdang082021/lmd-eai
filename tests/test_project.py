import ast
import json
import pathlib
import subprocess
import sys
import types

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "examples"))


def test_python_files_and_lesson_snippets_compile():
    for f in [*ROOT.glob("examples/*.py"), ROOT / "build.py"]:
        ast.parse(f.read_text(encoding="utf-8"))
    for md in ROOT.glob("content/*.md"):
        text = md.read_text(encoding="utf-8")
        for block in text.split("```python\n")[1:]:
            compile(block.split("```")[0], str(md), "exec")


def test_quiz_is_well_formed():
    quiz = json.loads((ROOT / "content/quiz.json").read_text(encoding="utf-8"))
    assert quiz
    for topic, question, options, answer, why in quiz:
        assert topic and question and why
        assert len(options) == 4 and len(set(options)) == 4
        assert 0 <= answer < 4


def test_task_manager_cli(tmp_path):
    script = ROOT / "examples/a01_task_manager.py"

    def run(*args):
        return subprocess.run(
            [sys.executable, str(script), *args],
            cwd=tmp_path,
            capture_output=True,
            text=True,
            check=True,
        ).stdout

    run("add", "Học RAG")
    run("done", "1")
    assert "[x] 1. Học RAG" in run("list")
    run("delete", "1")
    assert run("list").strip() == ""


def test_tool_call_loop_uses_tool_result():
    import a04_tools_batch_retry as a04

    ns, seen = types.SimpleNamespace, []

    class Completions:
        def create(self, **kwargs):
            seen.append(list(kwargs["messages"]))
            if len(seen) == 1:
                call = ns(id="1", function=ns(arguments='{"sku": "A100"}'))
                return ns(choices=[ns(message=ns(content=None, tool_calls=[call]))])
            return ns(choices=[ns(message=ns(content="12", tool_calls=None))])

    client = ns(chat=ns(completions=Completions()))
    assert a04.answer(client, "m", "A100 còn bao nhiêu?") == "12"
    assert "12" in seen[1][-1]["content"]


def test_delay_label_parser_rejects_bad_output():
    from a06_delay_classifier import parse_label

    assert parse_label('{"label": "weather"}') == "weather"
    assert parse_label("không phải json") == "other"
    assert parse_label('{"label": "alien"}') == "other"
    assert parse_label("[1]") == "other"


def test_generated_data_is_up_to_date():
    data_js = ROOT / "assets/data.js"
    before = data_js.read_text(encoding="utf-8")
    subprocess.run([sys.executable, str(ROOT / "build.py")], check=True, capture_output=True)
    after = data_js.read_text(encoding="utf-8")
    assert after == before, "Chạy python build.py rồi commit assets/data.js"


def test_glossary_is_well_formed():
    import json

    items = json.loads((ROOT / "content/glossary.json").read_text(encoding="utf-8"))
    names = [i[0] for i in items]
    assert len(names) == len(set(names))
    assert all(len(i) == 3 and i[1].strip() and 0 <= i[2] <= 5 for i in items)


def test_lesson_links_resolve():
    import re

    ids = {p.stem for p in ROOT.glob("content/*.md")}
    for md in ROOT.glob("content/*.md"):
        text = md.read_text(encoding="utf-8")
        for target in re.findall(r"\(#/lesson/([^)]+)\)", text):
            assert target in ids, f"{md.name}: bài không tồn tại {target}"
        for target in re.findall(r"\((examples/[^)]+)\)", text):
            assert (ROOT / target).exists(), f"{md.name}: thiếu file {target}"


def test_week0_examples_run_offline():
    import subprocess

    scripts = [
        "w0_01_python_basics",
        "w0_01b_python_solutions",
        "w0_02_json_and_requests",
        "w0_03_mini_chatbot --demo",
        "w0_04_cosine",
        "w0_05_tokens",
    ]
    for script in scripts:
        name, *args = script.split()
        result = subprocess.run(
            [sys.executable, "-I", f"examples/{name}.py", *args],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert result.returncode == 0, f"{name}: {result.stderr}"


def test_week0_cosine_and_chatbot_behave():
    import w0_03_mini_chatbot as bot
    import w0_04_cosine as cos

    assert abs(cos.cosine_similarity((1, 0), (1, 0)) - 1) < 1e-9
    assert abs(cos.cosine_similarity((1, 0), (0, 1))) < 1e-9
    assert cos.nearest("phở")[0][1] == "bún"
    assert cos.nearest("laptop")[0][1] == "máy tính"
    assert "token" in bot.reply("token là gì").lower()
    assert "chưa biết" in bot.reply("thời tiết")
