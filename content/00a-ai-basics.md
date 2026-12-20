---
title: AI, Machine Learning, LLM là gì
week: 0
session: Nền tảng
official: no
---
**Mục tiêu:** phân biệt các thuật ngữ hay bị nhầm và biết LLM làm tốt gì, kém gì.

## Các lớp khái niệm
| Thuật ngữ | Nghĩa ngắn gọn | Ví dụ |
|---|---|---|
| AI (trí tuệ nhân tạo) | Hệ thống làm việc cần "thông minh" | gợi ý phim, nhận diện giọng nói |
| Machine Learning | AI học quy luật từ dữ liệu thay vì viết luật tay | lọc thư rác |
| Deep Learning | Machine learning dùng mạng nơ-ron nhiều lớp | nhận diện ảnh, dịch máy |
| LLM (mô hình ngôn ngữ lớn) | Mạng nơ-ron rất lớn, học từ lượng văn bản khổng lồ | GPT, Llama |

Quan hệ: AI ⊃ Machine Learning ⊃ Deep Learning ⊃ LLM.

## LLM thực chất làm gì
Cho một đoạn văn bản, LLM **dự đoán phần tiếp theo** (từng token một, bài sau giải thích token). Sau đó mô hình được huấn luyện thêm để làm theo chỉ dẫn và trả lời hữu ích. Vì vậy nó viết, tóm tắt, dịch, giải thích code, phân loại... đều bằng cách sinh ra văn bản.

## Điểm mạnh và giới hạn
| Làm tốt | Hạn chế | Cách khóa học xử lý |
|---|---|---|
| Viết, tóm tắt, dịch, phân loại | **Bịa** thông tin nghe rất chắc chắn (hallucination) | Prompt rõ ràng, RAG, kiểm chứng |
| Hiểu chỉ dẫn bằng ngôn ngữ thường | Kiến thức dừng ở thời điểm huấn luyện | RAG, công cụ tìm kiếm |
| Làm nhiều việc với cùng một model | Không biết dữ liệu riêng của bạn | RAG, vector database |
| | Không tự chạy hàm hay hành động | Function calling, agent |
| | Câu trả lời có thể khác giữa các lần | temperature thấp, kiểm thử |

## Bản đồ: mỗi khái niệm được học ở đâu
| Bạn muốn | Học | Tuần |
|---|---|---|
| Hỏi AI trong code | OpenAI API, prompt | 1 |
| AI gọi hàm của bạn | Function calling | 2 |
| Dùng AI an toàn | Moderation, validation | 2 |
| Chạy AI trên máy | Llama 3 | 2 |
| Tìm theo nghĩa | Embeddings, vector DB | 3 |
| Hỏi đáp trên tài liệu riêng | RAG, LangChain | 4 |
| AI tự chọn công cụ | Agent, LangGraph | 5 |

## Quy tắc vàng khi dùng AI
- Coi đầu ra là **bản nháp cần kiểm tra**, nhất là số liệu, trích dẫn, code chạy thật.
- Không dán dữ liệu bí mật của công ty hay cá nhân vào dịch vụ mà bạn chưa được phép dùng.

## Thử ngay
Hỏi một chatbot AI bất kỳ một sự kiện rất mới hoặc một việc nội bộ của công ty bạn. Quan sát: nó từ chối, đoán, hay bịa? Đó là lý do tuần 3-4 dạy RAG.
