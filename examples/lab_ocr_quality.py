"""Lab: đo chất lượng OCR / nhận dạng giọng nói bằng CER và WER (khoảng cách chỉnh sửa Levenshtein).
CER = lỗi mức ký tự / số ký tự chuẩn; WER = lỗi mức từ / số từ chuẩn. Càng thấp càng tốt.
Thêm `numbers_match` vì với chứng từ, sai một chữ số nghiêm trọng hơn sai một dấu.
Chạy: python lab_ocr_quality.py
"""
from __future__ import annotations

import re
import unicodedata


def edit_distance(a: list | str, b: list | str) -> int:
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", text)).strip()


def cer(reference: str, hypothesis: str) -> float:
    ref, hyp = normalize(reference), normalize(hypothesis)
    return edit_distance(ref, hyp) / max(1, len(ref))


def wer(reference: str, hypothesis: str) -> float:
    ref, hyp = normalize(reference).split(), normalize(hypothesis).split()
    return edit_distance(ref, hyp) / max(1, len(ref))


def strip_accents(text: str) -> str:
    base = unicodedata.normalize("NFD", text.replace("đ", "d").replace("Đ", "D"))
    return "".join(c for c in base if unicodedata.category(c) != "Mn")


def numbers_match(reference: str, hypothesis: str) -> bool:
    """Mọi con số (kể cả có dấu phân cách) trong bản chuẩn phải xuất hiện nguyên vẹn trong kết quả."""
    pattern = r"\d[\d.,]*\d|\d"
    return sorted(re.findall(pattern, reference)) == sorted(re.findall(pattern, hypothesis))


CASES = [
    ("Hóa đơn số 0012345, tổng tiền 1.250.000 đồng", "Hóa đơn số 0012345, tổng tiền 1.250.000 đồng"),
    ("Hóa đơn số 0012345, tổng tiền 1.250.000 đồng", "Hoa don so 0012345, tong tien 1.250.000 dong"),
    ("Hóa đơn số 0012345, tổng tiền 1.250.000 đồng", "Hóa đơn số 0012845, tổng tiền 1.250.000 đồng"),
    ("Hóa đơn số 0012345, tổng tiền 1.250.000 đồng", "Hóa đơn số 0012345 tổng tiền 1250000 đồng"),
]

if __name__ == "__main__":
    for ref, hyp in CASES:
        print(f"CER={cer(ref, hyp):.3f} WER={wer(ref, hyp):.3f} số_khớp={numbers_match(ref, hyp)}"
              f"  | {hyp}")
    print("\nNhận xét: ca 2 mất dấu nhưng số đúng (CER cao, rủi ro thấp); ca 3 chỉ sai 1 chữ số "
          "(CER thấp, rủi ro cao). Vì vậy cần kiểm tra riêng các trường quan trọng.")
