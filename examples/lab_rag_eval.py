"""Lab: kiểm tra một câu trả lời RAG bằng heuristic rẻ, chạy offline.
Đây KHÔNG thay thế đánh giá bằng LLM-judge/Ragas hay người, mà là lớp kiểm tra nhanh để bắt lỗi rõ ràng
(trích dẫn không tồn tại, câu trả lời chứa nhiều ý không có trong ngữ cảnh, không biết mà vẫn trả lời).
Chạy: python lab_rag_eval.py
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from lab_bm25 import tokenize

STOP = set(
    [
        "là",
        "và",
        "của",
        "có",
        "cho",
        "các",
        "một",
        "những",
        "được",
        "trong",
        "khi",
        "này",
        "đó",
        "thì",
        "để",
        "với",
        "không",
        "bị",
        "tại",
        "từ",
    ]
)
ABSTAIN = ("không có thông tin", "không tìm thấy", "tôi không biết", "không đủ thông tin")


def content_words(text: str) -> set[str]:
    return {w for w in tokenize(text) if w not in STOP and len(w) > 1 and not w.isdigit()}


def numbers(text: str) -> set[str]:
    return set(re.findall(r"\d+(?:[.,]\d+)?", text))


def grounding_score(answer: str, contexts: list[str]) -> float:
    """Tỷ lệ từ nội dung của câu trả lời xuất hiện trong ngữ cảnh. Thấp = nghi ngờ bịa."""
    words = content_words(answer)
    if not words:
        return 1.0
    ctx = set().union(*(content_words(c) for c in contexts)) if contexts else set()
    return len(words & ctx) / len(words)


def unsupported_numbers(answer: str, contexts: list[str]) -> set[str]:
    """Con số xuất hiện trong câu trả lời nhưng không có trong ngữ cảnh: dấu hiệu bịa rất đáng tin."""
    ctx_numbers = set().union(*(numbers(c) for c in contexts)) if contexts else set()
    return {n for n in numbers(answer) if n not in ctx_numbers and not re.fullmatch(r"\[\d+\]", n)}


def bad_citations(answer: str, n_contexts: int) -> list[int]:
    """Trích dẫn dạng [3] trỏ tới nguồn không tồn tại."""
    return sorted(
        {int(m) for m in re.findall(r"\[(\d+)\]", answer) if not 1 <= int(m) <= n_contexts}
    )


@dataclass
class Verdict:
    ok: bool
    problems: list[str]


def check_answer(
    answer: str, contexts: list[str], answerable: bool = True, min_grounding: float = 0.6
) -> Verdict:
    problems: list[str] = []
    abstained = any(a in answer.lower() for a in ABSTAIN)
    if not answerable and not abstained:
        problems.append("câu hỏi không có đáp án trong tài liệu nhưng hệ thống vẫn trả lời")
    if answerable and abstained:
        problems.append("có đáp án trong tài liệu nhưng hệ thống từ chối (có thể do truy xuất sót)")
    if not abstained:
        score = grounding_score(answer, contexts)
        if score < min_grounding:
            problems.append(f"độ bám ngữ cảnh thấp ({score:.2f})")
        fake = unsupported_numbers(re.sub(r"\[\d+\]", "", answer), contexts)
        if fake:
            problems.append(f"số liệu không có trong ngữ cảnh: {sorted(fake)}")
        if bad := bad_citations(answer, len(contexts)):
            problems.append(f"trích dẫn không tồn tại: {bad}")
    return Verdict(not problems, problems)


if __name__ == "__main__":
    ctx = ["Nhân viên chính thức được hưởng 12 ngày nghỉ phép năm có lương."]
    cases = [
        ("Nhân viên chính thức có 12 ngày nghỉ phép năm có lương [1].", True),
        ("Nhân viên có 15 ngày nghỉ phép và được thưởng thêm tiền mặt [2].", True),
        ("Công ty cho nghỉ thai sản 6 tháng.", False),
        ("Không có thông tin về nghỉ thai sản trong tài liệu.", False),
    ]
    for answer, answerable in cases:
        print(check_answer(answer, ctx, answerable), "<-", answer)
