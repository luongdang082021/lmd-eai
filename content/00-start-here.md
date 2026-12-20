---
title: Bắt đầu từ đây - bản đồ học AI từ con số 0
week: 0
session: Nền tảng
official: no
---
Phần Tuần 0 này là nội dung **tự biên soạn** để bạn vào khóa mà chưa cần biết AI hay lập trình. Lịch chính thức của khóa bắt đầu từ Tuần 1.

## Sau khóa bạn làm được gì
- Viết Python đủ để gọi mô hình AI qua API và xử lý kết quả.
- Viết prompt rõ ràng, để AI trả dữ liệu có cấu trúc và gọi được hàm của bạn.
- Chạy một mô hình mã nguồn mở (Llama 3) ngay trên máy.
- Làm chatbot hỏi đáp trên tài liệu riêng (RAG) và agent biết dùng công cụ.

## Lộ trình
Thời lượng chỉ là gợi ý, nếu học khoảng 1-2 giờ mỗi ngày.

| Tuần | Chủ đề | Xong tuần này bạn cần | Gợi ý |
|---|---|---|---|
| 0 | Nền tảng | Cài được môi trường, viết Python cơ bản, hiểu LLM, gọi API lần đầu | 5-7 ngày |
| 1 | Python & OpenAI API | Làm Assignment 01-03 | 1 tuần |
| 2 | API nâng cao & Llama 3 | Function calling, an toàn, Llama 3, Assignment 04-06 | 1 tuần |
| 3 | Embeddings & Vector DB | Tìm kiếm theo ngữ nghĩa, Chroma, Pinecone | 1 tuần |
| 4 | LangChain & RAG | Chatbot hỏi đáp trên tài liệu | 1 tuần |
| 5 | RAG nâng cao & Agent | Đánh giá RAG, Graph RAG, agent có bộ nhớ | 1 tuần |

## Cách học hiệu quả: Đọc → Chạy → Sửa → Tự viết lại
1. **Chạy trước** ví dụ của bài, thấy nó hoạt động rồi mới đọc kỹ.
2. **Đổi một thứ** (một số, một câu prompt) và đoán trước kết quả.
3. **Tự viết lại** không nhìn bài. Chỗ nào bí chính là chỗ cần học.
4. Làm **quiz** của chủ đề đó. Sai thì đọc phần giải thích rồi làm lại.
5. Gặp lỗi: đọc dòng **cuối cùng** của thông báo lỗi trước, rồi xem bài [Lỗi thường gặp](#/lesson/00j-faq-loi-thuong-gap).

## Cần chuẩn bị
- Máy tính Windows, macOS hoặc Linux, có internet.
- Python 3.10 trở lên (bài [Cài môi trường](#/lesson/00b-setup) hướng dẫn).
- Tài khoản GitHub.
- Tuần 1 trở đi: API key của OpenAI hoặc Azure OpenAI. API tính phí riêng với gói ChatGPT, hãy xem bảng giá hiện hành và đặt giới hạn chi tiêu.
- Tuần 2: chạy Llama 3 bản 8B lượng tử hóa cần khoảng 5 GB dung lượng và RAM tương ứng. Máy yếu hơn thì dùng model nhỏ hơn.

## Thứ tự các bài Tuần 0
1. [AI, Machine Learning, LLM là gì](#/lesson/00a-ai-basics)
2. [Cài môi trường](#/lesson/00b-setup)
3. [Python từ con số 0](#/lesson/00c-python-zero)
4. [API, HTTP và JSON](#/lesson/00d-api-json)
5. [LLM hoạt động thế nào](#/lesson/00e-how-llm-works)
6. [Lần đầu gọi API](#/lesson/00f-first-call)
7. [Prompt cho người mới](#/lesson/00g-prompt-starter)
8. [Toán tối thiểu cho embeddings](#/lesson/00h-math-lite)
9. [Lỗi thường gặp](#/lesson/00j-faq-loi-thuong-gap) và [Từ điển thuật ngữ](#/glossary) (tra khi cần)

## Tự kiểm tra trước khi sang Tuần 1
- [ ] Mở được terminal, chạy `python --version` ra số 3.10 trở lên
- [ ] Tạo và kích hoạt được môi trường ảo
- [ ] Viết được hàm, vòng lặp `for`, và đọc/ghi file JSON
- [ ] Giải thích được token, system/user/assistant và temperature
- [ ] Biết cất API key ở biến môi trường, không ghi vào code
- [ ] Chạy thành công `examples/w0_06_first_call.py`
