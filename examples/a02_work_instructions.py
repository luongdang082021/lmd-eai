"""Assignment 02: sinh hướng dẫn công việc cho mẫu xe mới bằng prompt."""

import os

from openai import OpenAI

SYSTEM = """Bạn là kỹ sư quy trình lắp ráp ô tô.
Viết hướng dẫn công việc gồm: An toàn, Dụng cụ, Các bước đánh số, Kiểm tra chất lượng.
Chỉ dùng thông tin trong <spec>. Thiếu thông số (ví dụ lực siết) thì ghi "CẦN XÁC NHẬN"."""

SPEC = """Mẫu xe: EV demo. Công việc: lắp cụm pin dưới sàn.
Dụng cụ: bàn nâng, súng siết lực điện tử. 12 bu lông M10."""


def main() -> None:
    client = OpenAI()
    res = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        temperature=0,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"<spec>\n{SPEC}\n</spec>"},
        ],
    )
    print(res.choices[0].message.content)
    print("\n-- Bản nháp: cần kỹ sư duyệt trước khi dùng tại xưởng --")


if __name__ == "__main__":
    main()
