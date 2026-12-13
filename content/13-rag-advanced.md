---
title: RAG nâng cao - BM25, đánh giá, Graph RAG
week: 5
session: Tự đề xuất
official: no
---
## BM25 (sparse retrieval)
Xếp hạng theo từ khóa trùng khớp.
```python
from langchain_community.retrievers import BM25Retriever   # pip install rank_bm25
r = BM25Retriever.from_documents(chunks, k=5)
```

## Đánh giá
| Metric | Câu hỏi |
|---|---|
| Context precision | tài liệu liên quan có được xếp trên không? |
| Faithfulness | câu trả lời có được ngữ cảnh chứng minh không? |
| So với đáp án mẫu | đúng hay sai theo chuyên gia? |

Thư viện: `ragas`, LangSmith. API của chúng đổi khá nhanh, hãy xem tài liệu theo phiên bản đang cài.

## Graph RAG
Câu hỏi → LLM sinh Cypher → truy vấn Neo4j → LLM diễn đạt lại.
```python
from langchain_neo4j import Neo4jGraph, GraphCypherQAChain
from langchain_experimental.graph_transformers import LLMGraphTransformer

graph = Neo4jGraph(url=URL, username=USER, password=PWD)
gdocs = LLMGraphTransformer(llm=llm).convert_to_graph_documents(docs)
graph.add_graph_documents(gdocs, include_source=True, baseEntityLabel=True)

qa = GraphCypherQAChain.from_llm(llm=llm, graph=graph, validate_cypher=True,
        verbose=True, allow_dangerous_requests=True)
print(qa.invoke({"query": "Who discovered Radium?"})["result"])
```
**Cảnh báo:** Cypher do LLM sinh chạy thẳng trên database, hãy dùng tài khoản chỉ đọc.
- `exclude_types`: ẩn loại node khỏi schema.
- `cypher_prompt`: đưa ví dụ few-shot để Cypher chính xác hơn.
