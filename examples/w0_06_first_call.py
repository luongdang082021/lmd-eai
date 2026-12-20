"""Tuần 0 - Lần đầu gọi OpenAI API. Cần biến môi trường OPENAI_API_KEY.
   python w0_06_first_call.py
"""
import os
import sys

from openai import APIConnectionError, AuthenticationError, NotFoundError, OpenAI, RateLimitError


def main() -> None:
    if not os.getenv("OPENAI_API_KEY"):
        sys.exit("Chưa có OPENAI_API_KEY. Xem bài 'Lần đầu gọi API' để đặt biến môi trường.")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    try:
        res = OpenAI().chat.completions.create(
            model=model,
            temperature=0,
            messages=[
                {"role": "system", "content": "Bạn là trợ lý, trả lời ngắn gọn bằng tiếng Việt."},
                {"role": "user", "content": "Token trong AI là gì? Trả lời trong 2 câu."},
            ],
        )
    except AuthenticationError:
        sys.exit("Lỗi 401: key sai, thừa khoảng trắng hoặc đã bị thu hồi.")
    except RateLimitError:
        sys.exit("Lỗi 429: gọi quá nhanh, hoặc hết credit/hạn mức. Kiểm tra phần thanh toán.")
    except NotFoundError:
        sys.exit(f"Lỗi 404: không tìm thấy model '{model}'. Đặt OPENAI_MODEL sang tên hợp lệ.")
    except APIConnectionError:
        sys.exit("Không kết nối được. Kiểm tra mạng, VPN hoặc proxy.")
    print(res.choices[0].message.content)
    print("Token đã dùng:", res.usage.total_tokens)


if __name__ == "__main__":
    main()
