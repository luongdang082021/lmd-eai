"""Lab: kiểm tra công bằng theo nhóm trên một hệ thống chấm điểm giả định (dữ liệu tự tạo, minh họa).
Đo: tỷ lệ được chọn từng nhóm, recall (TPR) từng nhóm, tỷ lệ chênh lệch (disparate impact ratio).
Một chỉ số đẹp ở mức tổng có thể che giấu khác biệt giữa các nhóm. Chạy: python lab_fairness.py
"""
from __future__ import annotations

import random
from collections import defaultdict


def make_records(seed: int = 0, n: int = 4000):
    """Hai nhóm A và B có cùng năng lực thật, nhưng điểm của B bị lệch nhẹ (mô phỏng dữ liệu thiên lệch)."""
    rng = random.Random(seed)
    rows = []
    for _ in range(n):
        group = "A" if rng.random() < 0.7 else "B"
        qualified = rng.random() < 0.4                     # nhãn thật
        score = rng.gauss(0.65 if qualified else 0.35, 0.15)
        if group == "B":
            score -= 0.08                                  # thiên lệch trong dữ liệu/mô hình
        rows.append({"group": group, "qualified": qualified, "score": score})
    return rows


def metrics(rows, threshold: float = 0.5):
    stats = defaultdict(lambda: {"n": 0, "selected": 0, "pos": 0, "tp": 0})
    for r in rows:
        s = stats[r["group"]]
        pick = r["score"] >= threshold
        s["n"] += 1
        s["selected"] += pick
        s["pos"] += r["qualified"]
        s["tp"] += pick and r["qualified"]
    return {g: {"selection_rate": s["selected"] / s["n"],
                "recall": s["tp"] / s["pos"] if s["pos"] else 0.0} for g, s in stats.items()}


def disparate_impact(m, protected: str = "B", reference: str = "A") -> float:
    return m[protected]["selection_rate"] / m[reference]["selection_rate"]


def best_thresholds(rows, target_recall: float = 0.85):
    """Chọn ngưỡng riêng từng nhóm để cân recall (chỉ minh họa; việc dùng ngưỡng theo nhóm cần xem xét pháp lý)."""
    out = {}
    for g in {r["group"] for r in rows}:
        pos = sorted((r["score"] for r in rows if r["group"] == g and r["qualified"]), reverse=True)
        out[g] = pos[int(len(pos) * target_recall) - 1]
    return out


if __name__ == "__main__":
    rows = make_records()
    m = metrics(rows)
    for g, v in sorted(m.items()):
        print(f"Nhóm {g}: chọn {v['selection_rate']:.2%}, recall {v['recall']:.2%}")
    print(f"Tỷ lệ chênh lệch (B/A): {disparate_impact(m):.2f}  (quy tắc 4/5 tham khảo: dưới 0,80 cần xem xét)")
    print("Ngưỡng cân recall:", {g: round(t, 2) for g, t in sorted(best_thresholds(rows).items())})
    print("Lưu ý: độ chính xác tổng thể vẫn có thể trông tốt; cần xem theo nhóm.")
