# fpt-ai-112026

[![CI/CD](https://github.com/luongdang082021/fpt-ai-112026/actions/workflows/ci-cd.yml/badge.svg)](https://github.com/luongdang082021/fpt-ai-112026/actions/workflows/ci-cd.yml)

Trang web: https://luongdang082021.github.io/fpt-ai-112026/

Sổ tay học khóa AI Application Engineer: Tuần 0 cho người mới hoàn toàn (13 bài nền tảng), lộ trình 5 tuần, 40 bài học chiều sâu (gồm Transformer, huấn luyện, đa phương thức, AI có trách nhiệm, triển khai, MCP, use case và ROI) (mỗi bài có mục tiêu đo được, lỗi thực tế, vận hành, lab có tiêu chí đạt, câu hỏi phỏng vấn), 17 lab chạy offline, code mẫu cho 6 assignment, dự án tổng hợp, từ điển 185 thuật ngữ, 99 câu quiz và Mock Interview.

## Xem trang web
Clone repo rồi mở `index.html` bằng trình duyệt, hoặc:

    python -m http.server 8000     # http://localhost:8000

## Cấu trúc
- `content/` - bài học (Markdown), `quiz.json` và `glossary.json` (từ điển)
- `assets/` - giao diện; `data.js` được sinh tự động
- `examples/` - code mẫu Assignment 01-06 và các `lab_*.py` / `w0_*.py` chạy offline
- `tests/` - pytest cho bài học, lab và bài tập
- `build.py` - sau khi sửa `content/`: `pip install markdown && python build.py`

## Lưu ý
- Tuần 1-2 bám lịch khóa học; tuần 3-5 là phần tự đề xuất.
- Code mẫu là gợi ý, chưa phải đáp án chính thức. Không commit API key.

## CI/CD
Workflow `.github/workflows/ci-cd.yml`:
- Mỗi push và pull request: `ruff`, `pytest`, kiểm tra JavaScript và kiểm tra `assets/data.js` đã được build lại.
- Push vào `main` và test đạt: tự triển khai lên GitHub Pages.

Chạy kiểm tra ở máy: `pip install -r requirements-dev.txt && ruff check . && pytest`

## Dành cho người mới hoàn toàn
Bắt đầu từ bài **Bắt đầu từ đây** (Tuần 0). Các ví dụ `examples/w0_01` đến `w0_05` chạy được mà không cần API key; chỉ `w0_06_first_call.py` cần `OPENAI_API_KEY`. Nội dung Tuần 0 và từ điển là phần tự biên soạn, không thuộc lịch chính thức của khóa.
