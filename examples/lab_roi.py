"""Lab: ước lượng ROI của một dự án AI trước khi làm. Số liệu mẫu là GIẢ ĐỊNH, hãy thay bằng của bạn.
Công thức: lợi ích = giờ tiết kiệm x chi phí giờ x tỷ lệ chấp nhận; chi phí = vận hành + xây dựng/duy trì.
Chạy: python lab_roi.py
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Scenario:
    tasks_per_month: int
    minutes_before: float          # thời gian xử lý một việc khi chưa có AI
    minutes_after: float           # thời gian khi có AI (gồm cả thời gian người kiểm tra)
    hourly_cost: float             # chi phí giờ công (đơn vị tiền bất kỳ, nhất quán)
    adoption: float                # tỷ lệ việc thực sự dùng AI (0-1)
    error_rate: float              # tỷ lệ việc AI làm sai và phải làm lại
    rework_minutes: float          # thời gian xử lý một ca sai
    run_cost_per_task: float       # chi phí gọi model, hạ tầng mỗi việc
    build_cost: float              # chi phí xây một lần
    maintain_per_month: float      # chi phí duy trì hằng tháng (người, đánh giá, cập nhật)


def monthly_benefit(s: Scenario) -> float:
    used = s.tasks_per_month * s.adoption
    saved_minutes = used * (s.minutes_before - s.minutes_after) - used * s.error_rate * s.rework_minutes
    return saved_minutes / 60 * s.hourly_cost


def monthly_cost(s: Scenario) -> float:
    return s.tasks_per_month * s.adoption * s.run_cost_per_task + s.maintain_per_month


def payback_months(s: Scenario) -> float | None:
    net = monthly_benefit(s) - monthly_cost(s)
    return None if net <= 0 else s.build_cost / net


def sensitivity(s: Scenario, field: str, factors=(0.5, 1.0, 1.5)) -> list[tuple[float, float | None]]:
    out = []
    for f in factors:
        t = Scenario(**{**s.__dict__, field: getattr(s, field) * f})
        out.append((f, payback_months(t)))
    return out


BASE = Scenario(tasks_per_month=2000, minutes_before=12, minutes_after=4, hourly_cost=8.0,
                adoption=0.7, error_rate=0.08, rework_minutes=20, run_cost_per_task=0.03,
                build_cost=6000, maintain_per_month=400)

if __name__ == "__main__":
    print(f"Lợi ích/tháng: {monthly_benefit(BASE):,.0f}   Chi phí/tháng: {monthly_cost(BASE):,.0f}")
    pb = payback_months(BASE)
    print("Hoàn vốn:", "không bao giờ" if pb is None else f"{pb:.1f} tháng")
    for field in ("adoption", "error_rate", "minutes_after"):
        row = ", ".join(f"x{f}: {('∞' if p is None else f'{p:.1f}')}" for f, p in sensitivity(BASE, field))
        print(f"Độ nhạy theo {field:14} -> hoàn vốn (tháng) {row}")
