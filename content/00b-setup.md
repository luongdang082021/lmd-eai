---
title: Cài môi trường - Python, VS Code, terminal, Git
week: 0
session: Nền tảng
official: no
---
**Mục tiêu:** có một thư mục dự án chạy được Python trong môi trường ảo, đã kết nối Git.

## 1. Cài Python
- Tải từ python.org, chọn 3.10 trở lên.
- **Windows:** ở màn hình cài đặt, tick **Add python.exe to PATH**.
- **macOS:** dùng lệnh `python3`. **Linux:** `sudo apt install python3 python3-venv python3-pip`.

Kiểm tra (Windows dùng `python` hoặc `py`, macOS/Linux thường là `python3`):
```bash
python --version
```

## 2. Cài VS Code
Cài từ code.visualstudio.com, rồi cài extension **Python** của Microsoft.

## 3. Terminal tối thiểu
| Việc | macOS / Linux | Windows PowerShell |
|---|---|---|
| Xem đang ở đâu | `pwd` | `pwd` |
| Liệt kê file | `ls` | `ls` |
| Vào thư mục | `cd ten-thu-muc` | `cd ten-thu-muc` |
| Lên thư mục cha | `cd ..` | `cd ..` |
| Tạo thư mục | `mkdir ten` | `mkdir ten` |

## 4. Môi trường ảo (virtual environment)
Mỗi dự án có bộ thư viện riêng, không lẫn với dự án khác.
```bash
mkdir hoc-ai && cd hoc-ai
python -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```
Thành công khi dòng lệnh có tiền tố `(.venv)`. Nếu PowerShell chặn script, chạy `Set-ExecutionPolicy -Scope Process RemoteSigned` rồi kích hoạt lại.

Cài thư viện (nhớ kích hoạt môi trường trước):
```bash
pip install openai
pip list
```

## 5. Chạy chương trình đầu tiên
Tạo file `hello.py`:
```python
print("Xin chào AI")
```
```bash
python hello.py
```

## 6. Git và GitHub
```bash
git config --global user.name "Tên của bạn"
git config --global user.email "email@example.com"

git clone https://github.com/luongdang082021/fpt-ai-112026
cd fpt-ai-112026

git status               # xem thay đổi
git add .                # chọn tất cả thay đổi
git commit -m "Mô tả ngắn"
git push                 # đẩy lên GitHub
```
Tạo file `.gitignore` chứa `.venv/` và `.env` **trước khi** commit để không đẩy môi trường ảo và bí mật lên mạng.

## 7. Biến môi trường (cất API key)
API key giống mật khẩu. **Không ghi vào code, không commit.** Ở Tuần 1 bạn sẽ đặt:
```bash
# macOS / Linux
export OPENAI_API_KEY="dán-key-của-bạn-vào-đây"

# Windows PowerShell (chỉ cho cửa sổ hiện tại)
$env:OPENAI_API_KEY="dán-key-của-bạn-vào-đây"
```
Trong Python: `os.getenv("OPENAI_API_KEY")`. Nếu lỡ lộ key, vào trang quản lý của nhà cung cấp để thu hồi và tạo key mới ngay.

## Checklist
- [ ] `python --version` ≥ 3.10
- [ ] Tạo được `.venv` và thấy `(.venv)` trong terminal
- [ ] `pip install openai` thành công
- [ ] Clone được repo này về máy
