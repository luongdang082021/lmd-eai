---
title: RAG từ đầu đến cuối
week: 4
session: Tự đề xuất
official: no
---
**Luồng:** load → split → embed & lưu → retrieve → đưa vào prompt → sinh câu trả lời.

## Loader
| Định dạng | Class (`langchain_community.document_loaders`) |
|---|---|
| PDF | `PyPDFLoader` |
| CSV | `CSVLoader` |
| HTML | `UnstructuredHTMLLoader` |
| Markdown | `UnstructuredMarkdownLoader` |
| Python | `PythonLoader` |

## Chia nhỏ
| Splitter | Đặc điểm |
|---|---|
| `CharacterTextSplitter` | một separator, chunk có thể vượt size |
| `RecursiveCharacterTextSplitter` | thử lần lượt nhiều separator |
| `.from_language(Language.PYTHON)` | theo cấu trúc code |
| `TokenTextSplitter` | đếm theo token |
| `SemanticChunker` | cắt khi nghĩa thay đổi |

## Chain
```python
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain_core.runnables import RunnablePassthrough
from langchain_text_splitters import RecursiveCharacterTextSplitter

docs = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=50).split_documents(data)
store = Chroma.from_documents(docs, embedding=OpenAIEmbeddings(model="text-embedding-3-small"))
retriever = store.as_retriever(search_kwargs={"k": 3})

prompt = ChatPromptTemplate.from_template(
    "Chỉ dùng ngữ cảnh sau, không chắc thì nói không biết.\n{context}\nCâu hỏi: {question}")
rag = ({"context": retriever, "question": RunnablePassthrough()}
       | prompt | llm | StrOutputParser())
```
Chunk quá nhỏ dễ làm mất thông tin. Bước sinh văn bản thường chiếm nhiều độ trễ nhất, nên stream kết quả.
