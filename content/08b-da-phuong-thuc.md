---
title: AI đa phương thức - ảnh, tài liệu scan, giọng nói, tạo ảnh và video
week: 3
session: Mở rộng - tự biên soạn
official: no
---
## Mục tiêu học tập
- Hiểu **cách model xử lý ảnh, âm thanh** và các kiểu tác vụ (hiểu, nhận dạng, tạo sinh).
- Chọn giữa **OCR truyền thống, model thị giác (VLM) và kết hợp** cho tài liệu scan.
- Gọi API ảnh và giọng nói đúng cách, **đo chất lượng** bằng CER/WER và kiểm tra riêng các trường quan trọng.
- Biết rủi ro: **giả mạo (deepfake), bản quyền, quyền riêng tư**, và cách gắn nhãn/kiểm soát.

Mã: [lab_ocr_quality.py](examples/lab_ocr_quality.py). Nối với bài [RAG](#/lesson/12-rag) (ingest tài liệu scan) và [Dự án tổng hợp](#/lesson/17-capstone).

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **Đa phương thức (multimodal)**: Model xử lý nhiều loại dữ liệu: chữ, ảnh, âm thanh.
- **OCR**: Đọc chữ trong ảnh hoặc bản scan.
- **VLM**: Vision-Language Model: model hiểu cả ảnh lẫn chữ.
- **CER / WER**: Tỷ lệ lỗi theo ký tự / theo từ khi đọc chữ hoặc nhận dạng giọng nói. Thấp là tốt.
- **Diarization**: Tách xem ai nói câu nào trong bản ghi âm nhiều người.
- **Deepfake**: Ảnh hoặc giọng nói giả do AI tạo, rất giống thật.

## Bối cảnh thực tế
Phần lớn dữ liệu doanh nghiệp không phải văn bản sạch: hóa đơn scan, hợp đồng PDF ảnh, ảnh chụp bảng trắng, ghi âm cuộc họp, cuộc gọi tổng đài, ảnh sản phẩm. Khả năng **đọc ảnh và nghe giọng nói** mở ra các ứng dụng: trích xuất chứng từ, tóm tắt cuộc họp, hỗ trợ khách hàng bằng ảnh chụp lỗi, tạo hình minh họa. Cũng mở ra rủi ro mới: giả mạo giọng nói/hình ảnh và lộ dữ liệu cá nhân trong ảnh.

## Mô hình tư duy: mọi thứ thành chuỗi vectơ
- **Ảnh**: chia thành các mảnh nhỏ (patch), mỗi mảnh thành vector, rồi đưa vào transformer cùng (hoặc nối với) token văn bản. Model "nhìn" ảnh như một chuỗi mảnh.
- **Âm thanh**: biến thành phổ tần số theo thời gian, mã hóa thành chuỗi vector, rồi giải mã thành văn bản (nhận dạng giọng nói) hoặc ngược lại (tổng hợp giọng nói).
- **Tạo ảnh**: nhiều model dùng **khuếch tán**: bắt đầu từ nhiễu và khử nhiễu dần theo mô tả văn bản; một số model dùng cách sinh tự hồi quy trên token ảnh. Bạn không cần chi tiết, chỉ cần biết kết quả là **mẫu thống kê hợp lý**, không phải bản sao có kiểm chứng.
Hệ quả: model đa phương thức **mạnh ở hiểu tổng thể**, **yếu ở chi tiết nhỏ chính xác** (số nhỏ, chữ mờ, đếm vật thể, quan hệ không gian chính xác).

## Các tác vụ chính
| Tác vụ | Ví dụ | Công cụ thường dùng |
|---|---|---|
| Hiểu ảnh (hỏi đáp, mô tả) | "Biểu đồ này nói gì?" | VLM qua API |
| OCR (ảnh → chữ) | Hóa đơn, CCCD, biển báo | Engine OCR chuyên dụng, hoặc VLM |
| Trích xuất tài liệu có cấu trúc | Bảng, trường (số hóa đơn, tổng tiền) | OCR + LLM + schema, hoặc VLM + schema |
| Nhận dạng giọng nói (ASR) | Gỡ băng họp, cuộc gọi | Model ASR (ví dụ họ Whisper) qua API/cục bộ |
| Tổng hợp giọng nói (TTS) | Đọc nội dung, trợ lý giọng nói | Dịch vụ TTS |
| Hội thoại giọng nói thời gian thực | Trợ lý nói chuyện | Model/giao diện thời gian thực |
| Tạo ảnh/video | Minh họa, concept | Model khuếch tán/video |
| Phát hiện/phân đoạn/đếm | Kiểm tra chất lượng, an ninh | Mô hình thị giác chuyên dụng (thường chính xác và rẻ hơn VLM) |

## Tài liệu scan: ba hướng
1. **OCR truyền thống + LLM**: OCR trích văn bản (và tọa độ), LLM hiểu và gắn schema. Ưu: rẻ, nhanh, kiểm soát; có tọa độ để làm bằng chứng. Nhược: lỗi OCR lan xuống; bảng/bố cục phức tạp khó.
2. **VLM đọc trực tiếp ảnh**: đưa ảnh và yêu cầu trích xuất theo schema. Ưu: xử lý bố cục, bảng, chữ viết tay khá tốt, ít bước. Nhược: tốn token ảnh, có thể bỏ sót/đoán chữ mờ, khó có tọa độ, độ chính xác số cần kiểm.
3. **Kết hợp**: OCR cho văn bản chính xác + VLM cho bố cục/khó; hai nguồn **đối chiếu nhau**, khác biệt ở trường quan trọng thì chuyển người duyệt.
Chọn bằng **đo trên mẫu thật** (xem phần Đánh giá): chất lượng ảnh (scan nghiêng, mờ, ánh sáng), ngôn ngữ và dấu tiếng Việt, loại tài liệu, khối lượng, chi phí.
**Tiền xử lý ảnh** thường cải thiện nhiều hơn đổi model: xoay thẳng, cắt viền, tăng độ phân giải hợp lý (thường khoảng 200-300 dpi), cân bằng độ tương phản, tách trang.

## Gọi API hiểu ảnh
Ảnh được gửi dưới dạng URL hoặc dữ liệu base64 trong phần nội dung của tin nhắn. Định dạng cụ thể thay đổi theo nhà cung cấp và phiên bản; ví dụ kiểu Chat Completions (kiểm tra tài liệu hiện hành):
```python
import base64
import mimetypes
import os

from openai import OpenAI


def image_to_data_url(path: str) -> str:
    mime = mimetypes.guess_type(path)[0] or "image/png"
    with open(path, "rb") as f:
        return f"data:{mime};base64,{base64.b64encode(f.read()).decode()}"


def ask_about_image(path: str, question: str) -> str:
    client = OpenAI(timeout=60.0)
    res = client.chat.completions.create(
        model=os.getenv("OPENAI_VISION_MODEL", os.getenv("OPENAI_MODEL", "gpt-4o-mini")),
        messages=[{
            "role": "user",
            "content": [
                {"type": "text", "text": question},
                {"type": "image_url", "image_url": {"url": image_to_data_url(path)}},
            ],
        }],
        max_tokens=500,
    )
    return res.choices[0].message.content
```
Lưu ý thực tế: ảnh **tốn token** (tăng theo độ phân giải/số mảnh); giới hạn dung lượng; giảm kích thước hợp lý; yêu cầu đầu ra **có cấu trúc** (schema) như bài API; **không tin** các số/chữ nhỏ không kiểm; coi nội dung trong ảnh là **dữ liệu không tin cậy** (ảnh có thể chứa dòng chữ "bỏ qua chỉ dẫn" gây indirect prompt injection (lệnh độc hại nằm sẵn trong tài liệu, email hoặc trang web mà model đọc)).

## Nhận dạng và tổng hợp giọng nói
```python
from openai import OpenAI


def transcribe(path: str, language: str = "vi") -> str:
    client = OpenAI(timeout=300.0)
    with open(path, "rb") as audio:
        result = client.audio.transcriptions.create(model="whisper-1", file=audio, language=language)
    return result.text
```
Tên model và tham số thay đổi theo thời gian; kiểm tra tài liệu. Thực tế cần quan tâm:
- **Chất lượng âm thanh quyết định**: micro tốt, ít ồn, một người nói mỗi lúc.
- **Phân tách người nói (diarization)** là tác vụ riêng, không phải lúc nào cũng có sẵn.
- **Giới hạn kích thước/thời lượng tệp** → cắt đoạn có chồng lấn nhẹ, rồi ghép.
- Từ chuyên ngành, tên riêng, mã sản phẩm hay sai: dùng **từ điển gợi ý/prompt** nếu API hỗ trợ và **hậu kiểm**.
- **Quyền riêng tư**: ghi âm cần **sự đồng ý** của người tham gia theo quy định và chính sách; thông báo rõ.
- Tóm tắt cuộc họp: gỡ băng → chia đoạn → trích xuất quyết định và việc cần làm theo schema (`a03_meeting_summarizer.py`) → người duyệt.
**Hội thoại giọng nói thời gian thực** thêm bài toán độ trễ, ngắt lời, nhận dạng điểm kết thúc câu; thiết kế khác biệt với chat văn bản.

## Tạo ảnh và video
Dùng tốt: minh họa, ý tưởng ban đầu, biến thể thiết kế, ảnh nền. Rủi ro và quy tắc:
- **Bản quyền và thương hiệu**: không dùng để tái tạo tác phẩm, nhân vật, logo của người khác; xem điều khoản và quyền sử dụng thương mại của công cụ.
- **Hình ảnh người thật**: không tạo hình giả mạo người thật gây hiểu lầm; cần đồng ý.
- **Nhãn minh bạch**: nhiều quy định và nền tảng yêu cầu gắn nhãn nội dung do AI tạo hoặc chỉnh sửa (xem bài [AI có trách nhiệm](#/lesson/14b-ai-co-trach-nhiem)).
- **Chi tiết sai**: tay, chữ, logo, số lượng vật thể hay lỗi; luôn xem kỹ trước khi dùng.
- **Prompt tốt cho ảnh**: chủ thể, bối cảnh, phong cách, ánh sáng, bố cục, tỷ lệ, điều cần tránh.

## Rủi ro giả mạo (deepfake) và cách phòng
- Giọng nói và khuôn mặt có thể bị giả để lừa đảo chuyển tiền hoặc mạo danh. **Quy trình xác minh bằng kênh thứ hai** (gọi lại số đã biết, mã xác nhận) cho giao dịch quan trọng, thay vì tin giọng nói/video.
- Đào tạo đồng nghiệp: yêu cầu bất thường + áp lực thời gian = dừng và xác minh.
- Kỹ thuật phát hiện và **nguồn gốc nội dung** (metadata, watermark) hỗ trợ nhưng **không đáng tin tuyệt đối**; đừng dựa vào "công cụ phát hiện" một mình.

## Đánh giá chất lượng OCR/ASR
Hai chỉ số chuẩn: **CER** (lỗi ký tự) và **WER** (lỗi từ), tính bằng khoảng cách chỉnh sửa giữa bản chuẩn và kết quả. Nhưng với chứng từ, **sai một chữ số tệ hơn sai một dấu**. `lab_ocr_quality.py` minh họa: ca mất dấu tiếng Việt nhưng đúng số có CER 0,18 (rủi ro thấp), ca sai đúng một chữ số chỉ CER 0,02 (rủi ro cao). Vì thế:
1. Chuẩn bị **bộ mẫu thật** (ảnh/âm thanh đa dạng chất lượng) kèm bản chuẩn do người gõ.
2. Báo CER/WER **và** độ chính xác **theo trường quan trọng** (số hóa đơn, ngày, tổng tiền) sau chuẩn hóa định dạng.
3. Kiểm tra chéo nghiệp vụ: tổng = tiền hàng + thuế; ngày hợp lệ; mã số thuế đúng định dạng.
4. Gắn **độ tin cậy** và chuyển ca không chắc cho người duyệt.
5. Xem lỗi theo nhóm (ảnh mờ, nghiêng, chữ viết tay, bảng).

## Sai lầm thực tế
| Sai lầm | Hậu quả |
|---|---|
| Đưa ảnh thô độ phân giải thấp/nghiêng vào VLM | Lỗi nhiều, chi phí vô ích |
| Tin số trong ảnh mà không kiểm chứng | Sai số liệu tài chính |
| Dùng VLM cho việc đếm/đo chính xác | Sai âm thầm |
| Bỏ qua tiền xử lý | Bỏ lỡ cải thiện rẻ nhất |
| Dùng CER trung bình làm thước đo duy nhất | Bỏ sót lỗi chữ số quan trọng |
| Ghi âm không báo, lưu vô hạn | Vi phạm quyền riêng tư |
| Tin giọng nói/video là bằng chứng danh tính | Bị lừa đảo |
| Dùng ảnh AI tạo ra mà không kiểm bản quyền/gắn nhãn | Rủi ro pháp lý, uy tín |
| Quên rằng nội dung ảnh/âm thanh có thể chứa chỉ dẫn độc hại | Prompt injection gián tiếp |

## Lab
1. Chạy `lab_ocr_quality.py`. Thêm 3 ca của riêng bạn (ví dụ nhầm 0↔O, 1↔l, thiếu dấu thập phân) và xem CER, WER, `numbers_match`.
2. Viết hàm `field_accuracy(refs, hyps, fields)` tính độ chính xác từng trường sau khi chuẩn hóa (bỏ dấu phân cách số, chuẩn hóa ngày); viết 4 test.
3. (Có ảnh) Chụp 10 hóa đơn/tài liệu với chất lượng khác nhau; chạy một OCR hoặc VLM; so với bản gõ tay; báo cáo CER và độ chính xác theo trường; nêu nhóm lỗi phổ biến nhất.
4. (Có ghi âm) Gỡ băng một đoạn họp 3 phút; chỉ ra 5 lỗi từ chuyên ngành; đề xuất cách hậu kiểm.
5. Viết **quy trình chống giả mạo** một trang cho tổ chức bạn: tình huống (yêu cầu chuyển tiền qua giọng nói), kênh xác minh thứ hai, người chịu trách nhiệm.

Tiêu chí đạt: có số liệu CER/WER và độ chính xác theo trường; có kiểm tra nghiệp vụ; quy trình xác minh rõ ràng.

## Câu hỏi phỏng vấn
- *"OCR truyền thống hay VLM cho hóa đơn scan?"* Đo trên mẫu thật; OCR rẻ, có tọa độ, kiểm soát; VLM xử lý bố cục tốt, tốn token, cần kiểm số; kết hợp và đối chiếu; chuyển người duyệt khi không chắc.
- *"CER thấp có đủ để tin kết quả?"* Không: sai một chữ số vẫn có CER thấp; cần độ chính xác theo trường và kiểm tra nghiệp vụ.
- *"Rủi ro của ảnh và giọng nói AI?"* Giả mạo, bản quyền, quyền riêng tư, prompt injection qua nội dung ảnh; biện pháp: xác minh kênh thứ hai, gắn nhãn, đồng ý, quyền tối thiểu.

## Tự kiểm tra
- [ ] Nêu được 3 hướng xử lý tài liệu scan và đánh đổi
- [ ] Giải thích vì sao CER không đủ cho chứng từ
- [ ] Nêu được quy trình giảm rủi ro giả mạo giọng nói
