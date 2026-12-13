---
title: LangChain - model, prompt, chain
week: 4
session: Tự đề xuất
official: no
---
```python
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate, FewShotPromptTemplate
from langchain_core.output_parsers import StrOutputParser

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
prompt = ChatPromptTemplate.from_messages([
    ("system", "Bạn là chuyên gia địa lý."),
    ("human", "{country}"),
])
chain = prompt | llm | StrOutputParser()
print(chain.invoke({"country": "Japan"}))
```
## Chain tuần tự
```python
plan = PromptTemplate.from_template("Lập lộ trình học {activity}")
week = PromptTemplate.from_template("Rút gọn còn 1 tuần: {plan}")
seq = {"plan": plan | llm | StrOutputParser()} | week | llm | StrOutputParser()
```
## Few-shot
```python
few = FewShotPromptTemplate(
    examples=[{"q": "2+2", "a": "4"}],
    example_prompt=PromptTemplate.from_template("Q: {q}\nA: {a}"),
    suffix="Q: {input}\nA:", input_variables=["input"])
```
Tham số đúng là `input_variables` (không phải `input_vars`).
