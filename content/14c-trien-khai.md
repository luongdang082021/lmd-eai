---
title: Đưa AI vào vận hành - đóng gói Docker, cấu hình, phục vụ model, CI/CD và MLOps cho LLM
week: 5
session: Mở rộng - tự biên soạn
official: no
---
## Mục tiêu học tập
- Đóng gói một ứng dụng LLM thành **container** an toàn, tái lập và cấu hình bằng biến môi trường.
- Thiết kế **API dịch vụ** cho ứng dụng LLM: kiểm tra đầu vào, stream, timeout, health check, giới hạn.
- Hiểu các lựa chọn **phục vụ model** (API bên ngoài, tự phục vụ GPU, cục bộ) và khi nào dùng.
- Quản lý **cấu hình, bí mật, phiên bản prompt/model/chỉ mục** và **CI/CD kèm đánh giá**.
- Lập kế hoạch **triển khai dần, giám sát, quay lại** (rollback).

Bài này đặc biệt hữu ích cho người làm DevOps/nền tảng: nó nối kỹ năng hạ tầng quen thuộc với các đặc thù của LLM.

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **Docker / container**: Đóng gói chương trình cùng mọi thứ nó cần để chạy giống nhau ở mọi máy.
- **Health / readiness probe**: Hai địa chỉ để hệ thống hỏi: 'bạn còn sống không' và 'bạn sẵn sàng nhận việc chưa'.
- **Kubernetes**: Hệ thống quản lý nhiều container, tự khởi động lại, tăng giảm số bản chạy.
- **CI/CD**: Quy trình tự động kiểm tra và triển khai mỗi khi code thay đổi.
- **Canary**: Cho một phần nhỏ người dùng dùng bản mới trước.
- **Rollback**: Quay lại bản cũ khi bản mới có lỗi.
- **SLO**: Mục tiêu chất lượng dịch vụ, ví dụ 99% yêu cầu trả lời dưới 3 giây.

## Bối cảnh thực tế
Chạy được trên máy bạn không phải là xong. Ứng dụng LLM có những đặc thù vận hành mà dịch vụ web thông thường ít gặp: **độ trễ dài và biến thiên** (vài giây đến hàng chục giây), **chi phí theo token**, **phụ thuộc dịch vụ ngoài có giới hạn tốc độ**, **đầu ra không xác định**, **bí mật nhạy cảm** (khóa API), và **"cấu hình" bao gồm cả prompt, model, chỉ mục**. Một pipeline triển khai trưởng thành xử lý được các điều đó.

## Mô hình tư duy: ba thứ phải được phiên bản hóa cùng nhau
Một hành vi của hệ thống = **mã + prompt + model + dữ liệu/chỉ mục + cấu hình**. Nếu chỉ phiên bản hóa mã, bạn không thể giải thích vì sao hôm nay trả lời khác hôm qua. Mỗi lần phát hành ghi lại: phiên bản mã, phiên bản prompt, tên/phiên bản model, phiên bản chỉ mục và embedding, tham số (temperature, max_tokens). Trace production (bài Đánh giá) phải mang các nhãn này.

## Đóng gói bằng Docker
Một Dockerfile tốt cho dịch vụ Python LLM:
```dockerfile
FROM python:3.12-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app

# Cài phụ thuộc trước để tận dụng cache lớp
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY app/ ./app/
# Chạy bằng người dùng không phải root
RUN useradd --create-home appuser
USER appuser

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/healthz')" || exit 1
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```
Nguyên tắc:
- **Cố định phiên bản (pin)** phụ thuộc (`requirements.txt` có phiên bản; lý tưởng có file khóa/băm) và ảnh cơ sở (tag cụ thể, hoặc digest).
- **Không đưa bí mật vào ảnh** (không `COPY .env`, không `ENV OPENAI_API_KEY=...` trong Dockerfile). Truyền lúc chạy qua biến môi trường hoặc trình quản lý bí mật.
- `.dockerignore` loại `.env`, `.git`, dữ liệu, `__pycache__`.
- **Người dùng không phải root**, hệ thống tệp chỉ đọc nếu có thể, bỏ các quyền không cần.
- **Ảnh nhỏ** (slim, đa tầng) giảm bề mặt tấn công và thời gian kéo; quét lỗ hổng ảnh trong CI.
- Với model nặng, **không nhét trọng số vào ảnh** nếu thay đổi thường xuyên; dùng volume hoặc kho model, và cố định (pin) `revision`.
`docker compose` cho phát triển cục bộ: dịch vụ ứng dụng + CSDL vector + Redis cache, với biến môi trường từ tệp **không commit**.

## Thiết kế dịch vụ API
Một dịch vụ LLM tối thiểu nên có:
```python
import os
import time

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()
MAX_QUESTION_CHARS = 2000


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=MAX_QUESTION_CHARS)


@app.get("/healthz")
def healthz():
    return {"status": "ok"}                      # sống: không gọi model ở đây


@app.get("/readyz")
def readyz():
    if not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(status_code=503, detail="thiếu cấu hình")
    return {"status": "ready"}                   # sẵn sàng: kiểm tra phụ thuộc cần thiết


@app.post("/ask")
def ask(req: AskRequest):
    started = time.perf_counter()
    answer = "..."                               # gọi gateway: cache, retry, giới hạn, fallback
    return {"answer": answer, "latency_ms": round((time.perf_counter() - started) * 1000)}
```
Điểm cần có:
- **Kiểm tra đầu vào** (độ dài, định dạng) trước khi tốn tiền gọi model.
- **Xác thực và giới hạn theo người dùng** (rate limit, hạn ngạch token/ngày) để một người không đốt hết ngân sách.
- **Timeout ở mọi tầng** (client → dịch vụ → nhà cung cấp) và hủy khi client ngắt kết nối.
- **Stream** (Server-Sent Events/WebSocket) cho phản hồi dài để cải thiện cảm nhận độ trễ.
- **Bất đồng bộ** và giới hạn đồng thời: lời gọi LLM chậm chiếm kết nối; dùng hàng đợi cho việc nặng/không cần phản hồi ngay.
- **Idempotency** cho thao tác có tác dụng phụ (nhiều lần gửi cùng yêu cầu không làm hai lần).
- **Health/readiness** riêng; `healthz` không gọi model (tránh tốn tiền và bị nghẽn).
- **Xử lý lỗi nhà cung cấp** (retry, breaker, fallback) trong một lớp cổng (bài Production, `lab_llm_gateway.py`).
- **Đừng trả stack trace hay nội dung prompt** ra cho người dùng.

## Phục vụ model: các lựa chọn
| Lựa chọn | Khi dùng | Vận hành |
|---|---|---|
| **API nhà cung cấp** | Hầu hết trường hợp ban đầu | Nhẹ; quản lý khóa, giới hạn, chi phí, dự phòng nhà cung cấp |
| **Dịch vụ model trên nền tảng đám mây của bạn** (đám mây công cộng) | Cần dữ liệu ở vùng/mạng riêng, hợp đồng doanh nghiệp | Quản lý quyền, mạng riêng, hạn ngạch |
| **Tự phục vụ trên GPU** (vLLM, TGI, các máy chủ chạy model (inference server) khác) | Dữ liệu không được rời, khối lượng rất lớn ổn định, tùy biến | Nặng: GPU, cập nhật, mở rộng, giám sát |
| **Cục bộ/biên** (llama.cpp, Ollama) | Ngoại tuyến, thiết bị cá nhân, thử nghiệm | Chất lượng/hiệu năng hạn chế |
Với tự phục vụ GPU, các khái niệm cần nắm: **continuous batching** (gộp nhiều yêu cầu linh hoạt để tăng thông lượng), **KV cache** và quản lý bộ nhớ (PagedAttention), **lượng tử hóa**, **tensor parallel** (chia model qua nhiều GPU), thời gian nạp model khi khởi động (ảnh hưởng autoscaling), **thông lượng vs độ trễ** (đánh đổi), và chi phí GPU nhàn rỗi. Autoscaling theo CPU không phù hợp; theo hàng đợi/độ dài yêu cầu/mức dùng GPU phù hợp hơn. Nhiều máy chủ chạy model (inference server) cung cấp điểm cuối **tương thích kiểu OpenAI**: ứng dụng chỉ đổi `base_url`.

## Kubernetes cho ứng dụng LLM (điểm khác biệt)
- **Bí mật**: Secret/External Secrets, quyền tối thiểu cho service account; xoay khóa định kỳ.
- **Tài nguyên**: yêu cầu/giới hạn CPU/bộ nhớ; với GPU dùng node pool riêng, taint/toleration, lịch theo `nvidia.com/gpu`.
- **Probe**: liveness (sống) khác readiness (sẵn sàng); với model nặng cần `startupProbe` đủ dài.
- **Autoscaling**: HPA theo chỉ số tùy chỉnh (độ dài hàng đợi, RPS) thay vì chỉ CPU; chú ý thời gian khởi động.
- **Mạng**: giới hạn đường ra (egress) chỉ tới các điểm cuối được phép (chặn rò rỉ dữ liệu, giảm rủi ro prompt injection).
- **Chi phí**: gắn nhãn theo đội/tính năng, giới hạn hạn ngạch, cảnh báo ngân sách.
- **Ổn định**: PodDisruptionBudget, rollout từng bước, `terminationGracePeriod` đủ dài để hoàn tất yêu cầu đang chạy.

## Cấu hình và bí mật
| Loại | Nơi lưu | Ghi chú |
|---|---|---|
| Khóa API, mật khẩu | Trình quản lý bí mật, biến môi trường lúc chạy | **Không** vào mã, ảnh, log, repo |
| Tên model, tham số | Cấu hình có phiên bản | Đổi qua triển khai có kiểm soát |
| Prompt | Kho mã/kho prompt có phiên bản | Có review, có đánh giá trước khi đổi |
| Danh sách cho phép, chính sách công cụ | Mã/cấu hình có review | Thay đổi nhạy cảm cần phê duyệt |
Rà soát bí mật tự động trong CI (quét repo), xoay khóa khi nghi lộ, mỗi môi trường một khóa, đặt **hạn mức chi tiêu** ở nhà cung cấp.

## CI/CD cho ứng dụng LLM
Pipeline đề xuất (nối với CI hiện có của repo này):
1. **Kiểm tra tĩnh**: lint, kiểu, quét bí mật, quét phụ thuộc.
2. **Test đơn vị** với mô hình giả (nhanh, miễn phí, xác định): prompt, parser, nối chain, chính sách công cụ.
3. **Đánh giá nhỏ** (golden set cốt lõi, kiểm tra xác định) trên mỗi PR; **đánh giá lớn** (có model thật, LLM-giám-khảo) theo lịch hoặc khi đổi prompt/model/chỉ mục. Chặn merge khi regression ở ca then chốt.
4. **Build ảnh**, quét lỗ hổng, ký ảnh, đẩy kho.
5. **Triển khai môi trường staging**, chạy smoke test (câu hỏi mẫu, kiểm tra trích dẫn, từ chối).
6. **Triển khai dần** (canary/blue-green) với **theo dõi tự động**: lỗi, độ trễ p95, chi phí, chỉ số chất lượng (tỷ lệ từ chối, kiểm tra thất bại, phản hồi người dùng).
7. **Rollback** nhanh bằng cách trả về phiên bản mã **và** prompt/model/chỉ mục trước đó.
Thay đổi prompt phải đi qua cùng quy trình review và đánh giá như thay đổi mã.

## Quan sát và vận hành
Dùng lại bộ chỉ số bài Đánh giá (lỗi, độ trễ p50/p95/p99, chi phí, chất lượng, an toàn, drift), thêm chỉ số hạ tầng: tỷ lệ lỗi 429/5xx từ nhà cung cấp, kích thước hàng đợi, sử dụng GPU và bộ nhớ, tỷ lệ cache hit. Cảnh báo theo **SLO** (ví dụ 99% yêu cầu dưới X giây, tỷ lệ lỗi dưới Y%, chi phí ngày dưới Z). Có **runbook**: nhà cung cấp sập (bật fallback), chi phí vọt (giới hạn tạm thời), chất lượng suy giảm (rollback prompt/model), nghi rò rỉ bí mật (xoay khóa).
Quản lý **sự cố** theo quy trình: phát hiện → giảm thiểu → điều tra nguyên nhân gốc → thêm ca vào golden set → sửa → báo cáo hậu kiểm không đổ lỗi.

## MLOps cho trường hợp có huấn luyện/tinh chỉnh
Nếu bạn tinh chỉnh hoặc huấn luyện model riêng, thêm: **phiên bản dữ liệu** và dòng gốc (data lineage), theo dõi thí nghiệm (tham số, chỉ số), **đăng ký model** (model registry) với giai đoạn (staging/production), tái lập huấn luyện, đánh giá trước khi đẩy, và **giám sát trôi dạt** để biết khi nào huấn luyện lại. Với LLM qua API, "huấn luyện lại" thường thay bằng **cập nhật prompt/RAG/đánh giá**.

## Sai lầm thực tế
| Sai lầm | Hậu quả |
|---|---|
| Bí mật trong ảnh/repo/log | Rò rỉ khóa, chi phí gian lận |
| Chỉ phiên bản hóa mã | Không giải thích được thay đổi hành vi |
| `healthz` gọi model | Tốn tiền, nghẽn, báo lỗi giả |
| Không timeout/giới hạn theo người dùng | Một người làm sập hoặc đốt ngân sách |
| Autoscale theo CPU cho dịch vụ chờ I/O/GPU | Mở rộng sai |
| Đổi prompt trực tiếp trên production | Regression không ai biết |
| Không có rollback cho prompt/model | Sự cố kéo dài |
| Mở egress rộng | Đường rò rỉ dữ liệu |
| Không đặt hạn mức chi tiêu | Hóa đơn bất ngờ |

## Lab
1. Viết Dockerfile cho dịch vụ nhỏ (có `/healthz`, `/ask` gọi hàm giả). Build và chạy; xác nhận ảnh không chứa bí mật (`docker history`, `docker run ... env`), chạy bằng người dùng không phải root.
2. Viết `docker-compose.yml` với dịch vụ ứng dụng và Redis; truyền khóa qua biến môi trường từ tệp `.env` không commit; thêm `.dockerignore`.
3. Thêm vào CI của repo một bước **quét bí mật** (ví dụ chạy `git grep` mẫu như repo đang làm, hoặc công cụ chuyên dụng) và một bước chạy đánh giá nhỏ bằng mô hình giả.
4. Viết **runbook** một trang cho ba sự cố: nhà cung cấp trả 5xx liên tục, hóa đơn tăng gấp 3 trong ngày, tỷ lệ từ chối đột ngột tăng gấp đôi.
5. Thiết kế kế hoạch **canary** 3 giai đoạn (5% → 25% → 100%): chỉ số theo dõi, ngưỡng dừng, cách quay lại.

Tiêu chí đạt: ảnh chạy non-root và không chứa bí mật; có health/readiness; runbook rõ; kế hoạch canary có ngưỡng số cụ thể.

## Câu hỏi phỏng vấn
- *"Bạn triển khai một ứng dụng LLM thế nào cho an toàn?"* Container không root, bí mật qua trình quản lý, timeout/giới hạn, gateway có retry/breaker/fallback, đánh giá trong CI, canary, giám sát, rollback cả prompt/model.
- *"Khác biệt khi autoscale dịch vụ LLM?"* Độ trễ dài, chi phí theo token, giới hạn nhà cung cấp; scale theo hàng đợi/đồng thời, không chỉ CPU; với GPU còn thời gian nạp model.
- *"Làm sao rollback khi chất lượng giảm?"* Mọi thành phần có phiên bản (mã, prompt, model, chỉ mục); trace gắn nhãn; quay lại cấu hình trước, rồi điều tra.

## Tự kiểm tra
- [ ] Nêu 5 nguyên tắc Dockerfile an toàn cho dịch vụ LLM
- [ ] Giải thích vì sao phải phiên bản hóa prompt, model, chỉ mục cùng mã
- [ ] Mô tả pipeline CI/CD có bước đánh giá và canary
