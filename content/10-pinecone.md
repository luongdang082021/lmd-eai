---
title: Pinecone trong thực tế
week: 3
session: Tự đề xuất
official: no
---
```python
import os, itertools
from pinecone import Pinecone, ServerlessSpec

pc = Pinecone(api_key=os.environ["PINECONE_API_KEY"])
if "demo" not in pc.list_indexes().names():
    pc.create_index(name="demo", dimension=1536, metric="cosine",
                    spec=ServerlessSpec(cloud="aws", region="us-east-1"))
index = pc.Index("demo")

def chunks(items, size=100):
    it = iter(items)
    while batch := tuple(itertools.islice(it, size)):
        yield batch

for batch in chunks(vectors):
    index.upsert(vectors=list(batch), namespace="ns1")

index.query(vector=q, top_k=3, namespace="ns1", include_metadata=True,
            filter={"genre": {"$eq": "thriller"}, "year": {"$lt": 2018}})
index.update(id="7", set_metadata={"year": 2024}, namespace="ns1")
index.delete(ids=["3", "4"], namespace="ns1")
print(index.describe_index_stats())
```
- `dimension` phải khớp model embedding; `metric` không đổi được sau khi tạo.
- Theo dõi: độ trễ, tốc độ request, kích thước index, recall/precision (tự đánh giá).
