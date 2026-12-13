---
title: Llama 3 - chạy model tại máy
week: 2
session: Session 2
official: yes
---
Model **open-weight**: tự host, giữ dữ liệu nội bộ, fine-tune được, không khóa vào một nhà cung cấp.

## Cài đặt
```bash
pip install llama-cpp-python     # cần file model định dạng GGUF
export LLAMA_MODEL_PATH=/path/to/llama-3-8b-instruct.Q4_K_M.gguf
```

## Gọi model
```python
import os
from llama_cpp import Llama
llm = Llama(model_path=os.environ["LLAMA_MODEL_PATH"], n_ctx=4096, verbose=False)

out = llm("Q: Kubernetes là gì?\nA:", max_tokens=128, stop=["Q:"])
print(out["choices"][0]["text"])

chat = llm.create_chat_completion(messages=[
    {"role": "system", "content": "Trả lời ngắn gọn."},
    {"role": "user", "content": "Pod là gì?"}], temperature=0)
print(chat["choices"][0]["message"]["content"])
```
Gặp `KeyError`: in cả response ra, vì completion dùng `text` còn chat dùng `message.content`.

## Tinh chỉnh đầu ra
| Tham số | Tác dụng |
|---|---|
| `temperature` | độ ngẫu nhiên |
| `top_p`, `top_k` | thu hẹp tập token được chọn |
| `max_tokens` | độ dài tối đa |
| `stop` | chuỗi dừng |

## Hội thoại có ngữ cảnh
Giữ list `messages`, thêm cả câu trả lời của assistant sau mỗi lượt, cắt bớt khi gần đầy `n_ctx`.

## Sinh dữ liệu có cấu trúc
```python
r = llm.create_chat_completion(messages=messages,
        response_format={"type": "json_object"}, temperature=0)
```
Luôn `json.loads` và validate; yêu cầu model kiểm tra lại (refine) nếu sai.

**Bài tập:** Assignment 05 (tạo CV) và 06 (phân loại nguyên nhân trễ).
