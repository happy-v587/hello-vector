# 第 33 课 · 主流向量数据库是如何实现这些机制的？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson32_disaggregation/lesson.md) · [下一课](../../stage05_applications/lesson34_chunk/lesson.md)

## 把同一篇手册写进去，再问它在哪里

先在每个项目里找“接收写入”和“执行检索”的位置。以下是固定提交上的局部调用链。不要因为看到一个入口，就假定已经验证网络、事务或恢复路径。[1](#r1)[2](#r2)[3](#r3)[4](#r4)[5](#r5)

### 本课主线：Faiss 一条链走到底

函数导航表是索引，不是架构推导。本课主线只选 **Faiss** 走完整链：`add_with_ids` 添加向量并记录 ID → `IndexFlat::search` 按度量选计算函数 → 本课脚本实际运行删除与查询，对照返回的外部 ID。调用方如何持久化不是 Faiss 的职责，它把这段空白留给了数据库层——这正是第 16 课的问题。[1](#r1)[6](#r6)[7](#r7)

### 其余四产品的专题条目

Qdrant、Milvus、pgvector、LanceDB 只作对应机制的专题索引，各自列写入/查询入口和“接下来应核对什么”，不宣称在本课完成了同深度的推导。

| 项目 | 写入一路 | 查询一路 | 接下来应核对什么 |
|---|---|---|---|
| Faiss | add_with_ids 添加向量并记录 ID [1](#r1) | IndexFlat::search 按度量选计算函数 [6](#r6) | 批量、CPU/GPU 支持与调用方的持久化职责 [7](#r7) |
| Qdrant | upsert_point 检查向量和版本，再替换或新增 [2](#r2) | search_batch 调用 vector_index.search 并处理 payload [2](#r2) | 结合 load_from_wal 追重放，再查分片副本 [8](#r8)[9](#r9) |
| Milvus | insertTask.Execute 分配段、重打包、Produce [3](#r3) | searchTask.Execute 分派，reduceResults 合并 [10](#r10) | 核对段加载、索引构建和对象存储边界 [11](#r11) |
| pgvector | hnswinsert 跳过空值并调用 HnswInsertTuple [4](#r4) | hnswgettuple 检查排序和 MVCC 快照，再取扫描值 [12](#r12) | 查看执行计划、过滤时机与 PostgreSQL WAL [13](#r13) |
| LanceDB | add 选择写模式，执行数据流并更新 latest [5](#r5) | vector_search 返回 query().nearest_to 构建器，尚未消费结果 [14](#r14) | 再追执行、列式数据和表版本管理 [15](#r15)[16](#r16) |

### 怎样用这些证据选型？

如果已有 PostgreSQL 的版本过滤和事务是硬要求，先验证 pgvector 的实际执行计划。若瓶颈是索引构建和查询资源互相挤占，就验证分离部署后冷加载代价。它们是下一轮实验假设，不能靠调用链得出产品性能排名。[13](#r13)[17](#r17)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [18](#r18)。

```sh
python3 lessons/stage04_scale/lesson33_products/demo.py
```

```text
查询 [[205]]
删除后 [[101]]
```

脚本只做本地 Faiss CPU 写入和查询。把 205 删除后，检查返回的外部 ID。其余四个产品只读源码，未部署或压测；它们的深读路径分别由第 16、18、22、24 课的引用承接。下一阶段把手册变成有出处的答复。

## 参考文献

<a id="r1"></a>[1] [faiss · IndexIDMap.cpp · IndexIDMapTemplate::add_with_ids · L70–84](https://github.com/facebookresearch/faiss/blob/189a9d4461233de798c2eb17fb6d354ceda542e6/faiss/IndexIDMap.cpp#L70-L84)，提交 `189a9d4461233de798c2eb17fb6d354ceda542e6`

<a id="r2"></a>[2] [qdrant · entry.rs · search_batch / upsert_point · L54–119](https://github.com/qdrant/qdrant/blob/7abc684361fb81d8b62cf1554d8bf4fb65a706d7/lib/segment/src/segment/entry.rs#L54-L119)，提交 `7abc684361fb81d8b62cf1554d8bf4fb65a706d7`

<a id="r3"></a>[3] [milvus · task_insert.go · insertTask.Execute · L265–334](https://github.com/milvus-io/milvus/blob/6cdabd9002fe64941140110c26f6487246a485cb/internal/proxy/task_insert.go#L265-L334)，提交 `6cdabd9002fe64941140110c26f6487246a485cb`

<a id="r4"></a>[4] [pgvector · hnswinsert.c · hnswinsert · L762–789](https://github.com/pgvector/pgvector/blob/2627c5ff775ae6d7aef0c430121ccf857842d2f2/src/hnswinsert.c#L762-L789)，提交 `2627c5ff775ae6d7aef0c430121ccf857842d2f2`

<a id="r5"></a>[5] [lancedb · table.rs · add · L1899–1968](https://github.com/lancedb/lancedb/blob/22bd8329f3e3591f08afb45f09e23f2e998e8271/rust/lancedb/src/table.rs#L1899-L1968)，提交 `22bd8329f3e3591f08afb45f09e23f2e998e8271`

<a id="r6"></a>[6] [faiss · IndexFlat.cpp · IndexFlat::search · L23–46](https://github.com/facebookresearch/faiss/blob/189a9d4461233de798c2eb17fb6d354ceda542e6/faiss/IndexFlat.cpp#L23-L46)，提交 `189a9d4461233de798c2eb17fb6d354ceda542e6`

<a id="r7"></a>[7] [Faiss Wiki，Faiss indexes，Summary of methods 与 Cell-probe methods](https://github.com/facebookresearch/faiss/wiki/Faiss-indexes)（查阅于 2026-12-26）

<a id="r8"></a>[8] [qdrant · mod.rs · load_from_wal · L572–638](https://github.com/qdrant/qdrant/blob/7abc684361fb81d8b62cf1554d8bf4fb65a706d7/lib/collection/src/shards/local_shard/mod.rs#L572-L638)，提交 `7abc684361fb81d8b62cf1554d8bf4fb65a706d7`

<a id="r9"></a>[9] [Qdrant，Distributed Deployment，Sharding、Replication 与 Consistency](https://qdrant.tech/documentation/distributed_deployment/)（查阅于 2026-12-26）

<a id="r10"></a>[10] [milvus · task_search.go · searchTask.Execute / reduceResults · L575–640](https://github.com/milvus-io/milvus/blob/6cdabd9002fe64941140110c26f6487246a485cb/internal/proxy/task_search.go#L575-L640)，提交 `6cdabd9002fe64941140110c26f6487246a485cb`

<a id="r11"></a>[11] [Milvus 2.5，Main Components，Third-party dependencies](https://milvus.io/docs/v2.5.x/main_components.md)（查阅于 2026-12-26）

<a id="r12"></a>[12] [pgvector · hnswscan.c · hnswgettuple · L179–226](https://github.com/pgvector/pgvector/blob/2627c5ff775ae6d7aef0c430121ccf857842d2f2/src/hnswscan.c#L179-L226)，提交 `2627c5ff775ae6d7aef0c430121ccf857842d2f2`

<a id="r13"></a>[13] [pgvector 0.8.0，Indexing、Filtering、Iterative Index Scans、WAL](https://raw.githubusercontent.com/pgvector/pgvector/2627c5ff775ae6d7aef0c430121ccf857842d2f2/README.md)（查阅于 2026-12-26）

<a id="r14"></a>[14] [lancedb · table.rs · vector_search · L905–921](https://github.com/lancedb/lancedb/blob/22bd8329f3e3591f08afb45f09e23f2e998e8271/rust/lancedb/src/table.rs#L905-L921)，提交 `22bd8329f3e3591f08afb45f09e23f2e998e8271`

<a id="r15"></a>[15] [LanceDB，Tables，Versioning](https://docs.lancedb.com/tables/versioning)（查阅于 2026-12-26）

<a id="r16"></a>[16] [Apache Arrow，Columnar Format，Physical Memory Layout](https://arrow.apache.org/docs/format/Columnar.html)（查阅于 2026-12-26）

<a id="r17"></a>[17] [Milvus 2.5，Architecture Overview，四层架构](https://milvus.io/docs/v2.5.x/architecture_overview.md)（查阅于 2026-12-26）

<a id="r18"></a>[18] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
