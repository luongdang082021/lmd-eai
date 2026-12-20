"""Lab: bộ đánh giá prompt (golden set) - đo thay vì cảm tính.
`classify` là hàm nhận văn bản, trả về nhãn. Ở đây dùng hai 'phiên bản prompt' giả lập bằng luật
để lab chạy offline; khi dùng thật, thay bằng hàm gọi LLM với từng phiên bản prompt.
Chạy: python lab_prompt_eval.py
"""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Callable

LABELS = ["billing", "technical", "account", "other"]
GOLDEN = [
    ("Tôi bị trừ tiền hai lần cho đơn hàng này", "billing"),
    ("Hóa đơn tháng này sai số tiền", "billing"),
    ("Tôi bị trừ tiền nhưng ứng dụng báo lỗi", "billing"),
    ("Xin hoàn tiền đơn hàng 123", "billing"),
    ("Ứng dụng bị treo khi mở màn hình thanh toán", "technical"),
    ("Không tải được file PDF, báo lỗi 500", "technical"),
    ("Đăng nhập xong thì trang trắng", "technical"),
    ("Tôi quên mật khẩu", "account"),
    ("Làm sao đổi email đăng nhập?", "account"),
    ("Tôi muốn xóa tài khoản", "account"),
    ("Cho tôi hỏi giờ làm việc của cửa hàng", "other"),
    ("Công ty có tuyển dụng không?", "other"),
    ("Cảm ơn đội ngũ hỗ trợ", "other"),
]


def v1(text: str) -> str:
    """Phiên bản 'prompt' đầu: chỉ nhìn từ khóa tiền."""
    t = text.lower()
    if "tiền" in t or "hóa đơn" in t:
        return "billing"
    if "lỗi" in t or "treo" in t:
        return "technical"
    if "mật khẩu" in t:
        return "account"
    return "other"


def v2(text: str) -> str:
    """Phiên bản cải tiến: thêm từ khóa, nhưng 'thanh toán' có thể kéo nhầm sang billing."""
    t = text.lower()
    if any(w in t for w in ("treo", "lỗi", "trang trắng", "không tải")):
        return "technical"
    if any(w in t for w in ("tiền", "hóa đơn", "hoàn tiền", "thanh toán")):
        return "billing"
    if any(w in t for w in ("mật khẩu", "tài khoản", "email đăng nhập")):
        return "account"
    return "other"


def evaluate(classify: Callable[[str], str], data=GOLDEN) -> dict:
    confusion: Counter[tuple[str, str]] = Counter()
    wrong = []
    for text, gold in data:
        pred = classify(text)
        confusion[(gold, pred)] += 1
        if pred != gold:
            wrong.append((text, gold, pred))
    per_class = {}
    for label in LABELS:
        tp = confusion[(label, label)]
        fp = sum(confusion[(g, label)] for g in LABELS if g != label)
        fn = sum(confusion[(label, p)] for p in LABELS if p != label)
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        per_class[label] = {"precision": round(precision, 2), "recall": round(recall, 2)}
    return {
        "accuracy": round(1 - len(wrong) / len(data), 3),
        "per_class": per_class,
        "confusion": dict(confusion),
        "wrong": wrong,
    }


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy ~95% cho tỷ lệ đúng. Tập mẫu nhỏ thì khoảng rất rộng: đừng kết luận vội."""
    if n == 0:
        return 0.0, 1.0
    p = successes / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return round(max(0.0, center - margin), 3), round(min(1.0, center + margin), 3)


def regressions(old: Callable[[str], str], new: Callable[[str], str], data=GOLDEN):
    """Các câu phiên bản cũ đúng nhưng phiên bản mới sai: chỉ số quan trọng khi sửa prompt."""
    return [(t, g) for t, g in data if old(t) == g and new(t) != g]


if __name__ == "__main__":
    for name, fn in [("v1", v1), ("v2", v2)]:
        r = evaluate(fn)
        print(name, "accuracy", r["accuracy"], r["per_class"])
        for text, gold, pred in r["wrong"]:
            print("   sai:", text, "| đúng:", gold, "| dự đoán:", pred)
    print("Hồi quy v1 -> v2:", regressions(v1, v2))
    n = len(GOLDEN)
    for name, fn in [("v1", v1), ("v2", v2)]:
        ok = sum(fn(t) == g for t, g in GOLDEN)
        print(f"{name}: {ok}/{n} đúng, khoảng tin cậy 95% = {wilson_interval(ok, n)}")
