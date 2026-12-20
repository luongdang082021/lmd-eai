"""Lab: so sánh chiến lược chia chunk bằng số liệu, không bằng cảm tính.
Truy xuất dùng BM25 (offline). Metric: hit@k = top-k chunk có chứa chuỗi đáp án hay không.
Chạy: python lab_chunking.py
"""

from __future__ import annotations

from lab_bm25 import BM25

CORPUS = """# Quy định nội bộ công ty ABC

## Nghỉ phép
Nhân viên chính thức được hưởng 12 ngày nghỉ phép năm có lương. Mỗi năm thâm niên tăng thêm 1 ngày, tối đa 18 ngày. Ngày phép chưa dùng được chuyển sang quý một của năm sau, tối đa 5 ngày.

Nghỉ ốm cần giấy xác nhận của cơ sở y tế nếu kéo dài từ 3 ngày liên tiếp trở lên. Công ty trả 100% lương cho 5 ngày nghỉ ốm đầu tiên trong năm.

## Công tác phí
Chuyến công tác trong nước được hoàn ứng trong vòng 10 ngày làm việc kể từ khi nộp đủ chứng từ. Khoản chi trên 2 triệu đồng phải có hóa đơn giá trị gia tăng. Vé máy bay hạng phổ thông được duyệt tự động nếu chuyến đi đã được quản lý phê duyệt.

Phụ cấp ăn uống khi công tác là 300 nghìn đồng mỗi ngày. Chi phí khách sạn tối đa 1,2 triệu đồng mỗi đêm tại Hà Nội và Thành phố Hồ Chí Minh, các tỉnh khác tối đa 800 nghìn đồng.

## Làm việc từ xa
Nhân viên được làm việc từ xa tối đa hai ngày mỗi tuần sau khi hoàn thành thử việc. Ngày làm việc từ xa phải đăng ký trước 17 giờ của ngày hôm trước trên hệ thống nhân sự. Các buổi họp toàn công ty vào thứ Tư yêu cầu có mặt tại văn phòng.

## Bảo mật thông tin
Mật khẩu phải có tối thiểu 14 ký tự và được đổi mỗi 180 ngày. Máy tính công ty bắt buộc bật mã hóa ổ đĩa. Mọi sự cố mất thiết bị phải báo cho bộ phận bảo mật trong vòng 2 giờ kể từ khi phát hiện.

Dữ liệu khách hàng không được tải lên dịch vụ AI bên ngoài khi chưa được bộ phận pháp chế phê duyệt bằng văn bản. Ngoại lệ chỉ áp dụng cho dữ liệu đã được ẩn danh hóa.

## Đào tạo
Ngân sách đào tạo mỗi nhân viên là 10 triệu đồng mỗi năm. Khóa học trên 5 triệu đồng cần cam kết ở lại công ty 12 tháng sau khi hoàn thành.
"""

# (câu hỏi, chuỗi đáp án phải xuất hiện trong chunk được truy xuất)
QUERIES = [
    ("Một năm được nghỉ phép bao nhiêu ngày", "12 ngày nghỉ phép"),
    ("Tối đa bao nhiêu ngày phép được chuyển sang năm sau", "tối đa 5 ngày"),
    ("Bao lâu thì được hoàn ứng công tác phí", "10 ngày làm việc"),
    ("Khách sạn ở Hà Nội tối đa bao nhiêu một đêm", "1,2 triệu đồng mỗi đêm"),
    ("Đăng ký làm việc từ xa trước mấy giờ", "trước 17 giờ"),
    ("Mật khẩu phải dài tối thiểu bao nhiêu ký tự", "14 ký tự"),
    ("Mất laptop phải báo trong bao lâu", "trong vòng 2 giờ"),
    ("Có được tải dữ liệu khách hàng lên ChatGPT không", "chưa được bộ phận pháp chế"),
    ("Ngân sách đào tạo mỗi năm là bao nhiêu", "10 triệu đồng mỗi năm"),
    ("Khóa học trên 5 triệu phải cam kết ở lại bao lâu", "12 tháng"),
]


def fixed_words(text: str, size: int, overlap: int = 0) -> list[str]:
    """Chia theo số từ. Đơn giản nhưng cắt ngang câu và ngang ý."""
    if not 0 <= overlap < size:
        raise ValueError("cần 0 <= overlap < size")
    words, step, chunks = text.split(), size - overlap, []
    for start in range(0, len(words), step):
        chunks.append(" ".join(words[start : start + size]))
        if start + size >= len(words):
            break
    return chunks


def by_section(text: str, max_words: int = 80) -> list[str]:
    """Tôn trọng cấu trúc: tách theo đoạn, gộp đoạn liền kề tới max_words, gắn tiêu đề mục vào mỗi chunk."""
    heading, chunks, current, size = "", [], [], 0

    def flush() -> None:
        nonlocal current, size
        if current:
            chunks.append((heading + "\n" if heading else "") + "\n".join(current))
        current, size = [], 0

    for block in (b.strip() for b in text.split("\n\n")):
        if not block:
            continue
        for line in block.splitlines():
            if line.startswith("#"):
                flush()
                heading = line.lstrip("# ").strip()
                block = block.replace(line, "").strip()
        if not block:
            continue
        n = len(block.split())
        if size + n > max_words:
            flush()
        current.append(block)
        size += n
    flush()
    return chunks


def evaluate(chunks: list[str], queries=QUERIES, k: int = 2) -> dict[str, float]:
    index = BM25(chunks, fold_accents=True)
    hits = 0
    for question, answer in queries:
        top = [chunks[i] for i, _ in index.search(question, k)]
        hits += any(answer.lower() in c.lower().replace("\n", " ") for c in top)
    avg_words = sum(len(c.split()) for c in chunks) / len(chunks)
    return {
        "chunks": len(chunks),
        "avg_words": round(avg_words, 1),
        f"hit@{k}": hits / len(queries),
        "context_words": round(avg_words * k),
    }


if __name__ == "__main__":
    configs = {
        "fixed 25 từ, overlap 0": fixed_words(CORPUS, 25, 0),
        "fixed 25 từ, overlap 8": fixed_words(CORPUS, 25, 8),
        "fixed 60 từ, overlap 0": fixed_words(CORPUS, 60, 0),
        "fixed 60 từ, overlap 12": fixed_words(CORPUS, 60, 12),
        "fixed 150 từ, overlap 0": fixed_words(CORPUS, 150, 0),
        "theo mục + đoạn (80 từ)": by_section(CORPUS, 80),
    }
    for k in (1, 2):
        print(f"--- k = {k}")
        for name, chunks in configs.items():
            print(f"{name:<26}", evaluate(chunks, k=k))
