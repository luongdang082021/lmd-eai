"""Tuần 0 - Đếm token. Cài thêm `pip install tiktoken` để đếm thật; không có thì ước lượng."""

TEXTS = ["Hello world", "Xin chào thế giới", "Kubernetes là hệ thống điều phối container"]


def make_counter():
    try:
        import tiktoken

        encoding = tiktoken.get_encoding("o200k_base")
        encoding.encode("test")  # lần đầu có thể cần tải từ điển, lỗi mạng sẽ rơi xuống nhánh dưới
        return (lambda text: len(encoding.encode(text))), "tiktoken (đếm thật)"
    except Exception:
        return (lambda text: len(text.split())), "ước lượng theo số từ (kém chính xác)"


if __name__ == "__main__":
    count, mode = make_counter()
    print("Cách đếm:", mode)
    for text in TEXTS:
        print(f"{count(text):>3} token | {len(text):>3} ký tự | {text}")
