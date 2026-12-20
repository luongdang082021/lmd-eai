"""Tuần 0 - Chatbot luật đơn giản, không cần API. Giúp hiểu vòng lặp hội thoại và `messages`.
   python w0_03_mini_chatbot.py           # chat thật, gõ 'thoat' để dừng
   python w0_03_mini_chatbot.py --demo    # chạy các câu hỏi mẫu
"""
import sys

RULES = [
    (("python",), "Python là ngôn ngữ chính của khóa học này."),
    (("token",), "Token là mẩu văn bản nhỏ mà mô hình xử lý, thường ngắn hơn một từ."),
    (("api", "key"), "API key giống mật khẩu: để trong biến môi trường, không commit lên git."),
]
DEMO_QUESTIONS = ["Python là gì?", "token là gì", "API key cất ở đâu?", "Thời tiết hôm nay?"]


def reply(text: str) -> str:
    words = text.lower().split()
    for keys, answer in RULES:
        if all(any(key in word for word in words) for key in keys):
            return answer
    return "Mình chưa biết. Thử hỏi về: python, token, api key."


def chat(questions=None) -> list[dict]:
    messages = [{"role": "system", "content": "Bạn là trợ lý của khóa học AI."}]
    scripted = iter(questions) if questions is not None else None
    while True:
        text = next(scripted, None) if scripted else input("Bạn: ")
        if text is None or text.strip().lower() == "thoat":
            break
        messages.append({"role": "user", "content": text})
        answer = reply(text)
        messages.append({"role": "assistant", "content": answer})
        print(f"Bạn: {text}\nBot: {answer}" if scripted else f"Bot: {answer}")
    return messages


if __name__ == "__main__":
    history = chat(DEMO_QUESTIONS if "--demo" in sys.argv else None)
    print(f"\nDanh sách messages có {len(history)} phần tử.")
    print("Chatbot 'nhớ' được nhờ gửi lại danh sách này ở mỗi lượt.")
