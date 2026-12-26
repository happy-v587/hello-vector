import faiss
import numpy as np

idx = faiss.IndexIDMap(faiss.IndexFlatL2(2))
idx.add_with_ids(
    np.array([[1, 0], [0, 1]], dtype="float32"), np.array([101, 205], dtype="int64")
)
q = np.array([[0, 1]], dtype="float32")
print("查询", idx.search(q, 1)[1].tolist())
idx.remove_ids(np.array([205], dtype="int64"))
print("删除后", idx.search(q, 1)[1].tolist())
