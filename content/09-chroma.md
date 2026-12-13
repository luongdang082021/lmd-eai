---
title: Vector database với ChromaDB
week: 3
session: Tự đề xuất
official: no
---
```python
import os, chromadb
from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction

ef = OpenAIEmbeddingFunction(api_key=os.environ["OPENAI_API_KEY"],
                             model_name="text-embedding-3-small")
db = chromadb.PersistentClient(path="./chroma")
col = db.get_or_create_collection("docs", embedding_function=ef)

col.upsert(ids=["1"], documents=["Helm là trình quản lý gói cho Kubernetes"],
           metadatas=[{"year": 2024}])
print(col.query(query_texts=["cài app lên k8s"], n_results=1,
                where={"year": {"$gte": 2020}}))
col.delete(ids=["1"])
```
- `add` thêm mới, `upsert` thêm hoặc cập nhật.
- Lọc nhiều điều kiện: `{"$and": [{...}, {...}]}`.

## Chọn vector database
| Nhu cầu | Lựa chọn |
|---|---|
| Tùy biến, tiết kiệm, có đội vận hành | open source, tự quản |
| Không muốn vận hành | managed |
| Văn bản, ảnh, âm thanh | hỗ trợ multi-modal |
