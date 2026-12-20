---
title: RAG nâng cao - hybrid, rerank, viết lại truy vấn, Graph RAG
week: 5
session: Tự đề xuất
official: no
---
## Mục tiêu học tập
- Chẩn đoán **loại lỗi truy xuất** và chọn kỹ thuật đúng, thay vì thêm mọi thứ.
- Cài và giải thích **hybrid search** (BM25 + vector) với **RRF**.
- Dùng xếp hạng lại (rerank), viết lại truy vấn, HyDE, đa truy vấn, MMR, cha-con đúng chỗ.
- Biết khi nào cần **Graph RAG** và rủi ro bảo mật của Cypher do LLM sinh.

Mã: [lab_bm25.py](examples/lab_bm25.py), [lab_hybrid_rrf.py](examples/lab_hybrid_rrf.py), [lab_retrieval_metrics.py](examples/lab_retrieval_metrics.py).

## Từ khó trong bài (đọc trước cho đỡ vướng)
Thuật ngữ giữ nguyên tiếng Anh vì bạn sẽ gặp chúng ở mọi tài liệu. Phần giải thích ngắn dưới đây giúp bạn khỏi phải tra.
- **Hybrid search**: Kết hợp tìm theo từ khóa (BM25) và tìm theo ý nghĩa (vector).
- **BM25**: Công thức chấm điểm tìm kiếm theo từ khóa.
- **RRF**: Cách gộp nhiều bảng xếp hạng thành một.
- **Rerank**: Bước chấm lại thứ tự các kết quả tìm được cho chính xác hơn.
- **HyDE**: Cho model viết một câu trả lời giả định rồi dùng nó để tìm kiếm.
- **Graph RAG**: RAG dùng đồ thị quan hệ giữa các thực thể (người, công ty, sản phẩm).
- **MMR**: Chọn kết quả vừa liên quan vừa khác nhau, tránh trùng lặp.

## Bối cảnh thực tế
RAG cơ bản (chia đoạn → vector → top-k) đủ cho nhiều bài toán, rồi gặp trần: không tìm ra mã lỗi, câu hỏi tổng hợp nhiều tài liệu, truy vấn mơ hồ, kết quả trùng lặp. Mỗi kỹ thuật nâng cao **chữa một loại bệnh cụ thể** và có chi phí (độ trễ, tiền, độ phức tạp). Nguyên tắc: **chẩn đoán bằng số liệu, thêm một kỹ thuật, đo lại, giữ nếu có lợi**.

## Chẩn đoán trước khi điều trị
| Triệu chứng (xem đoạn được lấy) | Nguyên nhân thường gặp | Kỹ thuật |
|---|---|---|
| Truy vấn có mã/tên riêng ("ERR-4021") không ra | Embedding yếu với token hiếm | **Hybrid (BM25 + vector)** |
| Đoạn đúng nằm trong top-20 nhưng không trong top-4 | Xếp hạng thô | **Rerank** bằng cross-encoder/LLM |
| Câu hỏi ngắn/mơ hồ, tài liệu dài | Lệch dạng giữa truy vấn và tài liệu | **Viết lại truy vấn / HyDE / đa truy vấn** |
| Top-k toàn đoạn gần như trùng | Dư thừa | **MMR** (đa dạng hóa) |
| Tìm đúng ý nhưng thiếu ngữ cảnh quanh đó | Đoạn quá nhỏ | **Cha-con**, mở rộng cửa sổ lân cận |
| Câu hỏi về quan hệ nhiều bước ("ai báo cáo cho người quản lý của X?") | Thông tin rải nhiều đoạn | **Graph RAG** hoặc truy vấn có cấu trúc |
| Câu hỏi tổng hợp toàn kho ("các chủ đề chính?") | Top-k không đủ | Tóm tắt phân cấp, map-reduce |

## Hybrid search: BM25 + vector + RRF
**BM25** xếp hạng theo trùng từ khóa có trọng số (từ hiếm quan trọng hơn, đoạn dài bị chuẩn hóa). Mạnh ở mã/tên/số, yếu ở diễn đạt khác nhau. **Vector** mạnh ngược lại. Kết hợp lấy điểm mạnh của cả hai.
Hai điểm số có thang khác nhau nên không cộng trực tiếp; dùng **Reciprocal Rank Fusion**: điểm của một tài liệu là tổng `1/(k + hạng)` trên các danh sách (thường `k = 60`). Chỉ dùng **hạng**, nên không cần chuẩn hóa điểm.
```python
def rrf(rankings: list[list[str]], k: int = 60) -> list[str]:
    score: dict[str, float] = {}
    for ranking in rankings:
        for rank, doc_id in enumerate(ranking, start=1):
            score[doc_id] = score.get(doc_id, 0.0) + 1.0 / (k + rank)
    return sorted(score, key=score.get, reverse=True)
```
`lab_hybrid_rrf.py` dùng "dense" đồ chơi (từ điển khái niệm) để minh họa: trên bộ truy vấn mẫu BM25 đạt MRR 0,92, dense 0,67, hybrid 1,0. **Đây là minh họa cơ chế, không phải bằng chứng cho dữ liệu của bạn**: hãy đo trên kho của bạn. Với tiếng Việt, BM25 cần tiền xử lý (chuẩn hóa dấu, tách từ; `lab_bm25.py` có `fold_accents`).
Dùng trong LangChain: `EnsembleRetriever` (BM25Retriever + retriever vector) hoặc tự ghép như trên. Nhiều CSDL tìm kiếm có hybrid sẵn.

## Rerank (xếp hạng lại hai giai đoạn)
Giai đoạn 1: lấy rộng (k=30-50) bằng hybrid, rẻ. Giai đoạn 2: **cross-encoder** (hoặc LLM) chấm từng cặp (câu hỏi, đoạn) chính xác hơn, chọn 3-5 đoạn tốt nhất. Cross-encoder đọc cả hai cùng lúc nên hiểu phủ định/số tốt hơn embedding, nhưng **chậm hơn** (tính theo từng cặp), nên chỉ dùng trên tập nhỏ. Đo: so MRR/nDCG trước-sau và cộng độ trễ thêm. Nếu rerank không cải thiện hit@k trong top lấy rộng (đoạn đúng không có trong 50), vấn đề nằm ở giai đoạn 1.

## Viết lại truy vấn
- **Độc lập hóa** trong hội thoại: "Còn người nghỉ ốm thì sao?" → "Chính sách nghỉ ốm của nhân viên chính thức là gì?".
- **Đa truy vấn**: sinh 3 cách diễn đạt, truy xuất từng cách, gộp bằng RRF: tăng recall, tăng chi phí.
- **HyDE**: nhờ model viết **câu trả lời giả định**, nhúng nó thay vì câu hỏi (vì câu trả lời giống tài liệu hơn câu hỏi). Có thể giúp với câu hỏi ngắn, nhưng nếu câu trả lời giả định sai thì kéo truy vấn đi lạc; đo trước khi dùng.
- **Phân rã** câu hỏi phức tạp thành câu con, truy xuất riêng rồi tổng hợp (gần với agent).
Mọi bước viết lại là một lời gọi LLM: thêm độ trễ/chi phí và là chỗ có thể **làm hỏng ý** (kiểm tra bằng bộ đánh giá).

## MMR và cha-con
- **MMR** (Maximal Marginal Relevance): chọn lần lượt đoạn vừa liên quan vừa **khác** các đoạn đã chọn; `search_type="mmr"` trong LangChain. Hữu ích khi kho có nhiều bản gần trùng.
- **Cha-con**: lập chỉ mục đoạn nhỏ (chính xác) nhưng trả cho model đoạn lớn chứa nó (đủ ngữ cảnh) (`ParentDocumentRetriever` hoặc tự lưu `parent_id`). Nhớ **loại trùng** khi nhiều đoạn con cùng một cha.

## Đánh giá truy xuất (nhắc lại, vì mọi thứ ở trên cần nó)
Bộ truy vấn có đáp án (id đoạn đúng) và các số `hit@k`, `recall@k`, `precision@k`, `MRR`, `nDCG@k` (`lab_retrieval_metrics.py`). Báo cáo **trước/sau** từng kỹ thuật, kèm độ trễ và chi phí, và cả danh sách truy vấn **bị hỏng đi** (regression) chứ không chỉ trung bình. Nếu bộ có ít hơn khoảng 50 truy vấn, đừng tin chênh lệch nhỏ (xem khoảng tin cậy ở bài Đánh giá).

## Graph RAG
Khi dữ liệu là **thực thể và quan hệ** (người, tổ chức, sự kiện) và câu hỏi cần đi nhiều bước, đồ thị tri thức có thể trả lời tốt hơn tìm đoạn văn.
Luồng: văn bản → LLM trích **thực thể/quan hệ** → ghi vào Neo4j. Truy vấn: câu hỏi → LLM sinh **Cypher** → chạy → LLM diễn đạt.
```python
from langchain_experimental.graph_transformers import LLMGraphTransformer
from langchain_neo4j import GraphCypherQAChain, Neo4jGraph

graph = Neo4jGraph(url=os.environ["NEO4J_URI"], username=os.environ["NEO4J_USER"],
                   password=os.environ["NEO4J_PASSWORD"])        # tài khoản CHỈ ĐỌC cho phần truy vấn
transformer = LLMGraphTransformer(llm=llm, allowed_nodes=["Person", "Org", "Discovery"])
graph.add_graph_documents(transformer.convert_to_graph_documents(docs),
                          include_source=True, baseEntityLabel=True)

qa = GraphCypherQAChain.from_llm(
    llm=llm, graph=graph, validate_cypher=True, verbose=True,
    allow_dangerous_requests=True,          # buộc phải xác nhận: bạn hiểu rủi ro
    exclude_types=["Document"],             # ẩn loại node khỏi schema đưa cho model
    cypher_prompt=CYPHER_PROMPT_WITH_FEWSHOT,
)
print(qa.invoke({"query": "Ai phát hiện ra Radium?"})["result"])
```
**Rủi ro bảo mật (nghiêm trọng).** Model sinh Cypher và hệ thống **chạy thẳng** lên CSDL. Một câu hỏi độc hại hoặc model sinh sai có thể đọc dữ liệu ngoài ý muốn hoặc, nếu có quyền ghi, **sửa/xóa** dữ liệu. Cờ `allow_dangerous_requests=True` có mặt để bạn thừa nhận điều đó, không phải để bật cho yên. Biện pháp:
1. **Tài khoản chỉ đọc** cho truy vấn (đây là lớp đáng tin nhất).
2. Giới hạn schema hiển thị (`exclude_types`, `include_types`) và dữ liệu nhạy cảm không đưa vào đồ thị.
3. `validate_cypher=True` để sửa hướng quan hệ; **không** phải biện pháp an ninh.
4. Giới hạn thời gian truy vấn, số hàng trả về; ghi nhật ký mọi truy vấn.
5. Kiểm thử bằng truy vấn đối kháng ("xóa toàn bộ node").
**Chất lượng:** đồ thị do LLM trích xuất thường có thực thể trùng ("M. Curie", "Marie Curie") và quan hệ sai; cần chuẩn hóa/hợp nhất thực thể và kiểm tra mẫu. Few-shot trong `cypher_prompt` (câu hỏi → Cypher đúng) cải thiện rõ độ chính xác. **Chi phí:** trích xuất đồ thị tốn nhiều lời gọi LLM trên mỗi đoạn.
**Khi nào KHÔNG dùng:** câu hỏi chủ yếu là tra cứu đoạn văn; dữ liệu ít quan hệ; đội chưa có năng lực vận hành đồ thị. Thử hybrid + rerank trước.

## Sai lầm thực tế
| Sai lầm | Hậu quả |
|---|---|
| Thêm mọi kỹ thuật cùng lúc | Chậm, đắt, không biết cái nào có ích |
| Rerank mà bỏ qua việc đoạn đúng không nằm trong tập lấy rộng | Không cải thiện |
| Cộng điểm BM25 và cosine trực tiếp | Một nguồn lấn át |
| HyDE/viết lại làm lệch ý | Độ chính xác giảm, không để ý |
| Graph RAG với tài khoản có quyền ghi | Rủi ro mất/sửa dữ liệu |
| Không chuẩn hóa thực thể | Đồ thị phân mảnh, trả lời thiếu |
| Chỉ báo trung bình | Không thấy truy vấn bị hỏng |

## Lab
1. Chạy `lab_hybrid_rrf.py`; đổi `k` của RRF (10, 60, 200) và xem thứ hạng thay đổi; giải thích.
2. Trên kho `lab_chunking.py`, thêm cách hybrid và tính hit@1, MRR; liệt kê truy vấn tốt lên và xấu đi so với chỉ vector.
3. Viết test: truy vấn chứa mã "ERR-4021" phải đưa đoạn chứa mã lên top-3 ở hybrid.
4. Viết `mmr(candidates, query_vec, lambda_)` và kiểm tra loại bỏ đoạn gần trùng.
5. (Tùy chọn) Dựng Graph RAG nhỏ trên 5 đoạn tiểu sử; tạo tài khoản đọc-chỉ cho truy vấn; thử câu hỏi đối kháng và ghi lại kết quả.

Tiêu chí đạt: có bảng trước/sau kèm độ trễ; có danh sách regression; biết nêu biện pháp bảo mật cho Graph RAG.

## Câu hỏi phỏng vấn
- *"Vì sao hybrid thường tốt hơn chỉ vector?"* Vector mạnh về ý, BM25 mạnh về token hiếm; kết hợp bằng RRF dùng hạng nên không cần chuẩn hóa điểm; đo trên dữ liệu thật.
- *"Rerank khác retrieve thế nào?"* Truy xuất thô rẻ trên toàn kho; rerank chính xác trên tập nhỏ; cải thiện thứ tự, không cứu được đoạn không có trong tập.
- *"Rủi ro của Graph RAG?"* Cypher do LLM sinh chạy thẳng; tài khoản chỉ đọc, giới hạn schema, thời gian, kiểm thử đối kháng; chất lượng trích xuất thực thể.
- *"Bạn cải thiện RAG theo thứ tự nào?"* Dữ liệu và chia đoạn → bộ đánh giá → hybrid → rerank → viết lại truy vấn → kỹ thuật chuyên biệt; mỗi bước đo.

## Tự kiểm tra
- [ ] Giải thích RRF và vì sao dùng hạng
- [ ] Ghép triệu chứng với kỹ thuật (bảng chẩn đoán)
- [ ] Nêu 3 biện pháp bảo mật cho Cypher do LLM sinh
