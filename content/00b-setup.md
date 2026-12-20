---
title: Cài môi trường và quy trình làm việc chuyên nghiệp
week: 0
session: Nền tảng
official: no
---
## Mục tiêu học tập
- Dựng một dự án Python tái lập được: môi trường ảo, `requirements`, `.gitignore`, cấu trúc thư mục, test.
- Quản lý bí mật đúng cách: biến môi trường, `.env`, không bao giờ commit key.
- Dùng Git theo quy trình làm việc nhóm: nhánh, commit nhỏ, pull request.

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **Biến môi trường**: Giá trị cài ở máy (ví dụ API key) để code đọc, khỏi viết thẳng trong file code.
- **Virtual environment (venv)**: Một thư mục Python riêng cho từng dự án, để các thư viện không lẫn vào nhau.
- **Pin (cố định phiên bản)**: Ghi rõ dùng đúng bản 1.2.3 của thư viện, để hôm nay chạy được thì mai cũng chạy được.
- **API key**: Mật khẩu để chương trình của bạn gọi dịch vụ. Lộ key là người khác dùng tiền của bạn.

## Bối cảnh thực tế
"Chạy được trên máy tôi" là câu tốn thời gian nhất của mọi đội. Dự án không tái lập được sẽ chết khi có người mới vào, khi đổi máy, hoặc khi CI chạy. Với dự án AI còn thêm một rủi ro: **API key lộ trên GitHub bị quét bởi bot trong vài phút** và có thể bị lạm dụng, tốn tiền và vi phạm dữ liệu. Thói quen đúng phải có từ ngày đầu.

## Python và môi trường ảo
Cài Python 3.10 trở lên từ python.org (Windows: tick **Add python.exe to PATH**; Linux: `python3`, `python3-venv`, `python3-pip`). Kiểm tra bằng `python --version` (hoặc `python3`, `py` trên Windows).

Môi trường ảo cô lập thư viện từng dự án, tránh xung đột phiên bản:
```bash
mkdir hoc-ai && cd hoc-ai
python -m venv .venv
source .venv/bin/activate          # macOS / Linux
.venv\Scripts\Activate.ps1         # Windows PowerShell
python -m pip install --upgrade pip
python -m pip install openai pytest ruff
python -m pip freeze > requirements.txt
```
Dùng `python -m pip` thay vì `pip` để chắc chắn cài vào đúng trình thông dịch. Nếu PowerShell chặn kích hoạt, chạy `Set-ExecutionPolicy -Scope Process RemoteSigned` rồi thử lại. Trên Windows, **WSL2** cho môi trường Linux gần với máy chủ thật, nên cân nhắc nếu bạn làm DevOps hay AI.

**Cố định phiên bản (pin).** `pip freeze` ghi chính xác phiên bản đang chạy. Thư viện AI (đặc biệt LangChain, SDK nhà cung cấp) đổi API nhanh; không cố định phiên bản thì dự án chạy hôm nay có thể hỏng tuần sau khi ai đó cài lại. Với dự án thật, tách `requirements.in` (thư viện bạn chọn) và file khóa phiên bản sinh ra từ nó.

## Cấu trúc dự án gợi ý
```text
my-ai-app/
  src/my_app/            # code chính
    __init__.py
    llm.py               # chỗ DUY NHẤT gọi API nhà cung cấp
    prompts.py
  tests/
    test_llm.py
  data/                  # dữ liệu mẫu nhỏ, không chứa bí mật
  .env.example           # mẫu biến môi trường, KHÔNG chứa giá trị thật
  .gitignore
  requirements.txt
  README.md
```
Nguyên tắc: gom lời gọi API vào **một module** để dễ thay model, dễ log, dễ giả lập khi test.

## Quản lý bí mật
```bash
# macOS / Linux, chỉ cho phiên terminal hiện tại
export OPENAI_API_KEY="dán-key-ở-đây"
# Windows PowerShell
$env:OPENAI_API_KEY="dán-key-ở-đây"
```
Hoặc dùng file `.env` (đã nằm trong `.gitignore`) và thư viện `python-dotenv`:
```python
import os

from dotenv import load_dotenv

load_dotenv()                      # đọc .env nếu có; biến thật của hệ thống vẫn được ưu tiên
api_key = os.environ["OPENAI_API_KEY"]   # KeyError rõ ràng nếu thiếu, tốt hơn là None bí ẩn
```
Quy tắc vàng:
1. `.env` luôn nằm trong `.gitignore` **trước** commit đầu tiên. Cung cấp `.env.example` chứa tên biến.
2. Không dán key vào chat, issue, ảnh chụp màn hình, notebook có lưu output.
3. **Lỡ commit key thì xóa commit không đủ** vì lịch sử vẫn còn và có thể đã bị sao chép. Việc đầu tiên là **thu hồi key** ở trang nhà cung cấp rồi tạo key mới. Sau đó mới dọn lịch sử.
4. Bật tính năng quét bí mật của GitHub (secret scanning, push protection) khi có thể.
5. Đặt giới hạn chi tiêu và cảnh báo ngân sách, để một key lộ không thành thảm họa tài chính.

## Git theo quy trình nhóm
```bash
git clone https://github.com/<tai-khoan>/<repo>.git && cd <repo>
git switch -c feature/ten-ngan-gon     # làm việc trên nhánh riêng
git status                              # luôn xem trước khi add
git add src/ tests/                     # chọn có chủ đích, tránh `git add .` khi chưa kiểm tra
git commit -m "Thêm bộ đánh giá phân loại ticket"
git push -u origin feature/ten-ngan-gon # rồi mở pull request
```
Thói quen tốt: commit nhỏ và có ý nghĩa (một thay đổi một commit), thông điệp mô tả **vì sao** chứ không chỉ "fix"; mở pull request để CI chạy test trước khi gộp; không đẩy thẳng vào `main`.

## Chất lượng ngay từ đầu
```bash
ruff check .          # lint: bắt lỗi và kiểu code kém
pytest -q             # chạy test
```
Một test đơn giản cũng quý hơn không có. Ở Tuần 1 bạn sẽ thấy: test là thứ cho phép bạn **đổi prompt hoặc model mà không sợ phá thứ đang chạy**.

## Sai lầm thực tế
| Triệu chứng | Nguyên nhân hay gặp | Cách xử lý |
|---|---|---|
| `ModuleNotFoundError` dù đã `pip install` | Cài vào Python khác với cái đang chạy | `python -m pip install ...`, kiểm tra `which python` |
| Chạy được ở máy bạn, hỏng ở CI | Thiếu thư viện trong `requirements.txt`, hoặc khác phiên bản | Cài từ file trong môi trường sạch để thử |
| `.env` bị commit | Thêm `.gitignore` sau khi đã `git add` | `git rm --cached .env`, **thu hồi key**, thêm vào `.gitignore` |
| Lỗi `UnicodeDecodeError` trên Windows | File không phải UTF-8 hoặc không chỉ rõ `encoding` | Luôn mở file với `encoding="utf-8"` |
| Biến môi trường "mất" khi mở terminal mới | `export` chỉ có hiệu lực trong phiên đó | Dùng `.env` hoặc cấu hình hồ sơ shell |

## Lab: dự án khung có test
1. Tạo repo `hoc-ai` với cấu trúc ở trên, môi trường ảo, `requirements.txt`.
2. Viết hàm `get_api_key()` trong `src/my_app/config.py`: đọc `OPENAI_API_KEY`, ném lỗi **rõ nghĩa** nếu thiếu, **không bao giờ in giá trị key** ra log.
3. Viết 2 test `pytest`: một khi biến có đặt, một khi thiếu (dùng `monkeypatch.setenv` / `delenv`).
4. Thêm `.gitignore` và `.env.example`, commit trên nhánh riêng, mở pull request.

Tiêu chí đạt: clone về máy sạch, làm theo README là chạy được `pytest`; `git log -p` không chứa chuỗi giống key.

## Câu hỏi phỏng vấn
- *"Bạn làm gì khi phát hiện đã commit API key?"* Thu hồi và tạo key mới ngay; kiểm tra log sử dụng xem có lạm dụng; sau đó mới dọn lịch sử (git filter-repo) và thêm biện pháp phòng ngừa (secret scanning, pre-commit hook).
- *"Vì sao cố định phiên bản (pin) thư viện?"* Để build tái lập được; thư viện AI hay thay đổi API phá vỡ tương thích giữa các bản.

## Tự kiểm tra
- [ ] Giải thích được vì sao dùng `python -m pip`
- [ ] Biết thứ tự đúng khi lộ key: thu hồi trước, dọn lịch sử sau
- [ ] Có repo khung chạy được `pytest` trên máy sạch
