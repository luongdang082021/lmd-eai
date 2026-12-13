---
title: Hugging Face cơ bản
week: 2
session: Ôn tập bổ sung
official: no
---
```bash
pip install transformers torch
```
```python
from transformers import pipeline

clf = pipeline("text-classification")
print(clf("The deployment went smoothly."))

gen = pipeline("text-generation", model="distilgpt2")
print(gen("DevOps is", max_new_tokens=20)[0]["generated_text"])
```
## Lưu model đã fine-tune
```python
model.save_pretrained("mydir")
tokenizer.save_pretrained("mydir")
# nạp lại bằng from_pretrained("mydir")
```
## Dùng trong LangChain
```python
from langchain_huggingface import HuggingFacePipeline
llm = HuggingFacePipeline.from_model_id(model_id="distilgpt2",
        task="text-generation", pipeline_kwargs={"max_new_tokens": 20})
print(llm.invoke("Hugging Face is"))
```
