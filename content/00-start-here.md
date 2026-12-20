---
title: Bắt đầu từ đây - bản đồ khóa học và cách học
week: 0
session: Nền tảng
official: no
---
Tuần 0 và các bài gắn nhãn "Tự đề xuất" là nội dung **tự biên soạn**; lịch chính thức của khóa chỉ gồm Tuần 1-2. Tài liệu này giả định bạn học để **đi làm được**, nên bài nào cũng đi từ "vì sao" đến "chạy thật" đến "hỏng ở đâu".

## Cách đọc thuật ngữ trong khóa này
- Thuật ngữ chuyên ngành được **giữ nguyên tiếng Anh** (ví dụ prompt, token, embedding, RAG), vì bạn sẽ gặp đúng các từ này ở mọi tài liệu và công cụ.
- Toàn bộ thuật ngữ được giải thích ở **một trang riêng**: [Từ điển thuật ngữ](#/glossary). Mỗi từ có từ gốc, nghĩa tiếng Việt dễ hiểu và tuần bắt đầu dùng.
- Gặp từ lạ giữa bài: mở trang đó (nút "Từ điển" trên thanh menu), gõ từ cần tìm.

## Mục tiêu năng lực sau khóa
Khóa này là **một lộ trình duy nhất** đi từ nền tảng (máy học, LLM hoạt động thế nào, dùng AI hằng ngày) đến xây và vận hành ứng dụng LLM, rồi áp dụng có trách nhiệm vào công việc thật. Người không viết code vẫn đi cùng lộ trình: đọc lướt phần code, làm các lab "không cần code" và tập trung vào mô hình tư duy, kiểm chứng, rủi ro, ROI. Có ba tầng năng lực, và mỗi tuần nhắm vào một tầng:

| Tầng | Bạn làm được | Bằng chứng |
|---|---|---|
| Dùng được | Gọi API, viết prompt rõ ràng, nhận kết quả có cấu trúc | Chạy được ví dụ, hiểu từng tham số |
| Làm đúng | Kiểm soát lỗi, chi phí, độ trễ, an toàn; có test và đo lường | Có bộ test, có số liệu trước/sau khi sửa |
| Thiết kế được | Chọn kiến trúc (prompt, RAG, agent, fine-tune) và giải thích đánh đổi | Viết được tài liệu thiết kế 1 trang cho một yêu cầu mới |

Người tuyển dụng và đồng nghiệp đánh giá bạn ở tầng 2 và 3. Tầng 1 chỉ là điều kiện đủ để bắt đầu.

## Lộ trình và sản phẩm đầu ra
| Tuần | Nội dung | Sản phẩm bạn phải có | Thời lượng gợi ý |
|---|---|---|---|
| 0 | Nền tảng: môi trường, Python cho AI, HTTP/JSON, LLM hoạt động ra sao | Repo cá nhân chạy được `w0_06_first_call.py`, có test | 5-7 ngày |
| 1 | Python và OpenAI API, prompt engineering, [Transformer và attention](#/lesson/02c-transformer-attention), [huấn luyện và căn chỉnh](#/lesson/02d-huan-luyen-can-chinh) | Assignment 01-03 + bộ đánh giá prompt có số liệu | 7-10 ngày |
| 2 | Function calling, an toàn, production, Llama 3 | Assignment 04-06 + vòng lặp tool có test | 7-10 ngày |
| 3 | Embeddings, ChromaDB, Pinecone, [đa phương thức và OCR](#/lesson/08b-da-phuong-thuc) | Công cụ tìm kiếm ngữ nghĩa + báo cáo recall@k | 7-10 ngày |
| 4 | LangChain, RAG | Chatbot hỏi đáp tài liệu có trích dẫn | 7-10 ngày |
| 5 | RAG nâng cao, đánh giá, [AI có trách nhiệm](#/lesson/14b-ai-co-trach-nhiem), [triển khai](#/lesson/14c-trien-khai), agent, [MCP và trợ lý lập trình](#/lesson/15b-mcp-tro-ly-code), [use case và ROI](#/lesson/14d-use-case-roi) | Bộ đánh giá RAG + agent có giới hạn bước | 7-10 ngày |
| Cuối | [Dự án tổng hợp](#/lesson/17-capstone), [Mock Interview](#/lesson/16-mock-interview), [Thiết kế hệ thống](#/lesson/18-interview-system-design) | Capstone + tài liệu thiết kế | 5-7 ngày |

## Cấu trúc mỗi bài và cách đọc
Mỗi bài kỹ thuật có cùng một khung để bạn biết tìm gì ở đâu:
1. **Mục tiêu học tập**: kết thúc bài bạn làm được việc gì (đo được).
2. **Bối cảnh thực tế**: vấn đề này xuất hiện khi nào trong công việc.
3. **Mô hình tư duy**: cách nghĩ đúng, trước khi nhớ API.
4. **Kiến thức cốt lõi và code**: giải thích cơ chế, rồi mới đến cú pháp.
5. **Sai lầm thực tế**: lỗi hay gặp và cách tìm ra nguyên nhân.
6. **Vận hành**: chi phí, độ trễ, an toàn, kiểm thử.
7. **Lab**: bài làm có tiêu chí hoàn thành rõ ràng.
8. **Câu hỏi phỏng vấn** kèm hướng trả lời.

## Chu trình học: Chạy → Phá → Đo → Giải thích
1. **Chạy** ví dụ nguyên bản, xác nhận nó hoạt động.
2. **Phá** nó có chủ đích: đổi tham số, đưa dữ liệu xấu, ngắt mạng, sửa prompt. Bạn hiểu cơ chế khi dự đoán đúng nó sẽ hỏng thế nào.
3. **Đo**: ghi lại con số (độ chính xác, token, thời gian, chi phí) trước và sau mỗi thay đổi. Không có số thì chưa gọi là cải thiện.
4. **Giải thích** bằng lời của bạn, viết 3-5 câu vào nhật ký. Nếu không giải thích được, quay lại bước 2.

Giữ một file **nhật ký lỗi**: mỗi lỗi ghi triệu chứng, nguyên nhân gốc, cách xác minh, cách phòng. Sau 5 tuần đây là tài sản lớn nhất của bạn.

## Dùng trợ lý AI khi học: nên và không nên
| Nên | Không nên |
|---|---|
| Nhờ giải thích khái niệm theo cách khác khi chưa hiểu | Dán đề bài để lấy đáp án rồi nộp |
| Nhờ review code **sau khi** bạn đã tự viết | Chép code không hiểu từng dòng |
| Nhờ sinh test case biên để thử code của bạn | Tin số liệu, tên hàm, tên tham số mà không kiểm tra trong tài liệu chính thức |
| Hỏi "điều gì có thể sai ở đây?" | Dán API key, dữ liệu khách hàng, tài liệu mật |

Quy tắc kiểm chứng: **mọi tên hàm, tham số, số liệu AI đưa ra đều phải đối chiếu tài liệu chính thức hoặc chạy thử**. Thư viện AI đổi rất nhanh, nên kiến thức cũ trong đầu bạn (và trong mô hình) có thể đã lỗi thời.

## Chuẩn bị và kiểm soát chi phí
- Máy có Python 3.10 trở lên, Git, tài khoản GitHub.
- Từ Tuần 1: API key của OpenAI hoặc Azure OpenAI. **Đặt giới hạn chi tiêu hằng tháng thấp** ngay khi tạo tài khoản, và dùng model nhỏ khi thử nghiệm. Giá thay đổi, hãy xem trang giá chính thức.
- Mọi lab quan trọng đều có phiên bản **chạy offline** để bạn học cơ chế mà không tốn tiền.
- Tuần 2: chạy Llama 3 trên máy cần RAM và dung lượng tương xứng với bản lượng tử hóa. Máy yếu thì dùng model nhỏ hơn hoặc dịch vụ lưu trữ.

## Quy tắc nghề từ ngày đầu
1. **Không bao giờ commit bí mật** (API key, token, `.env`). Lộ thì thu hồi ngay, không phải "xóa commit".
2. **Không gửi dữ liệu mật** của công ty hay khách hàng cho dịch vụ chưa được phê duyệt.
3. **Mọi đầu ra của LLM là đầu vào không tin cậy**: kiểm tra trước khi dùng, nhất là khi nó quyết định hành động.
4. **Đo trước khi tối ưu**: tối ưu thứ chưa đo là đoán mò.

## Thang điểm tự đánh giá cuối khóa
| Tiêu chí | Điểm | Câu hỏi tự hỏi |
|---|---|---|
| Đúng và chạy được | 25 | Chạy sạch từ máy mới theo README? |
| Có đo lường | 25 | Có bộ dữ liệu đánh giá và số liệu trước/sau? |
| Độ tin cậy và an toàn | 20 | Xử lý lỗi, retry, giới hạn bước, che dữ liệu nhạy cảm? |
| Thiết kế và đánh đổi | 20 | Giải thích được vì sao chọn cách này thay vì cách khác? |
| Tài liệu và trình bày | 10 | Người khác hiểu và chạy lại được? |

Dưới 60 điểm: lặp lại tuần yếu nhất. Từ 80 điểm trở lên: bạn sẵn sàng cho phỏng vấn và dự án thật.

## Thứ tự các bài Tuần 0 (13 bài)
1. [AI, Machine Learning, LLM là gì](#/lesson/00a-ai-basics)
2. [Cài môi trường và quy trình làm việc](#/lesson/00b-setup)
3. [Python từ con số 0](#/lesson/00c-python-zero)
4. [Python cho kỹ sư AI](#/lesson/00d-python-for-ai)
5. [HTTP, API và JSON](#/lesson/00e-api-json)
6. [LLM hoạt động thế nào](#/lesson/00f-how-llm-works)
7. [Lần đầu gọi API](#/lesson/00g-first-call)
8. [Prompt cho người mới](#/lesson/00h-prompt-starter)
9. [Toán tối thiểu cho embeddings](#/lesson/00i-math-lite)
10. [Lỗi thường gặp và cách tự gỡ lỗi](#/lesson/00j-faq-loi-thuong-gap)
11. [Máy học cơ bản](#/lesson/00k-ml-co-ban)
12. [Dùng AI trong công việc và đời sống](#/lesson/00l-ai-trong-cong-viec)
13. [Bản đồ công cụ AI](#/lesson/00m-cong-cu-ai)

Từ điển thuật ngữ: [tra khi cần](#/glossary).

## Tự kiểm tra trước khi sang Tuần 1
- [ ] Tạo được môi trường ảo, cài thư viện, chạy test bằng `pytest`
- [ ] Viết được hàm có kiểu dữ liệu, xử lý ngoại lệ, đọc/ghi JSON
- [ ] Giải thích được token, context window, temperature và vì sao mô hình có thể bịa
- [ ] Phân biệt được lỗi 400, 401, 429, 5xx và biết cái nào nên thử lại
- [ ] Biết cất API key ở biến môi trường và đã đặt giới hạn chi tiêu
- [ ] Chạy thành công `examples/w0_06_first_call.py` hoặc hiểu rõ vì sao chưa chạy được
