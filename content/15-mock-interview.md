---
title: Mock Interview 2 - câu hỏi và gợi ý trả lời
week: 2
session: Mock Interview
official: yes
---
Hình thức theo lịch khóa: phỏng vấn với AI qua LinkedIn Learning. Câu hỏi dưới đây là **tự soạn** theo phạm vi được công bố. Hãy tự trả lời bằng tiếng Anh trước khi xem gợi ý.

## Developing AI Systems with OpenAI
**Best practices khi dùng API?** Giữ key bí mật, timeout và retry, giới hạn token, theo dõi chi phí, ghim phiên bản model.

**Moderation dùng khi nào?** Kiểm tra cả đầu vào lẫn đầu ra trước khi hiển thị.

**Validation và testing?** Kiểm schema đầu ra, bộ câu hỏi hồi quy, test đối kháng.

**Function calling hoạt động thế nào?** Model đề xuất lời gọi, ứng dụng thực thi, kết quả gửi lại model.

**Kết nối hệ thống ngoài an toàn?** Quyền tối thiểu, validate tham số, xác nhận trước hành động ghi/xóa.

**Thiết kế production-ready?** Retry, rate limit, cache, logging, fallback, human-in-the-loop.

## Llama 3
**Cài đặt và chạy local?** llama-cpp-python với file GGUF; chọn quantization theo RAM/VRAM.

**Điều chỉnh prompt?** Vai trò system, ví dụ few-shot, yêu cầu định dạng.

**Hội thoại theo ngữ cảnh?** Lưu lịch sử messages, cắt hoặc tóm tắt khi dài.

**Thích ứng đầu ra?** temperature, top_p, max_tokens, stop.

**Sinh dữ liệu có cấu trúc?** response_format JSON và validate.

**Tinh chỉnh câu trả lời?** Cho model tự rà soát theo tiêu chí, hoặc lặp có giới hạn khi validate thất bại.
