# 第 33 课 · 主流向量数据库是如何实现这些机制的？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson32_disaggregation/lesson.md) · [下一课](../../stage05_applications/lesson34_chunk/lesson.md)

第 29 到第 32 课搭出了一套分布式检索的概念框架：按分片键路由记录，把分片结果收集起来合并成全局 Top-K，用副本和多数派应对机器故障，再把持久化文件放进共享存储、让计算节点按需装载。这些机制讲清的是“为什么需要这样分工”，但真实产品不会把机制名字直接写在接口上。一个写入请求从客户端发送出去，中间可能经过代理、协调器、段、日志和索引构建器；一次查询也可能先改写成批量请求，再由某个工作节点调用索引的 `search`。如果只看架构图上的方框，很容易知道系统有“分片”和“存算分离”，却不知道代码里哪一步真正接收写入、哪一步真正计算距离。

这一课把前面的机制对应回五个真实项目的入口：Faiss、Qdrant、Milvus、pgvector 和 LanceDB。方法不是给它们排性能名次，而是先固定源码提交，再在同一个项目里沿一条写入路径和一条查询路径向下读，记下哪个函数负责什么、下一步还要核对什么。读完后你应该能区分两类结论：源码可以直接展示的局部调用关系，以及必须通过部署、故障注入和基准测试才能回答的问题。

## 把同一篇手册写进去，再问它在哪里

设想我们手里有一篇数据库技术手册，把它编码成向量后写进向量库，再用另一段查询向量问“最相似的手册在哪里”。要回答这个问题，先在每个项目里找“接收写入”和“执行检索”的位置。以下是固定提交上的局部调用链；固定提交是为了让文件名、函数名和行号不会随主干更新漂移，换一个版本时必须重新核对。不要因为看到一个入口，就假定已经验证网络、事务或恢复路径：一个 `insert` 函数只能说明这一层如何接收数据，不能自动证明请求超时后会重试、重启后能恢复，或者事务隔离级别如何实现。[1](#r1)[2](#r2)[3](#r3)[4](#r4)[5](#r5)

函数导航表是索引，不是架构推导。它的作用是告诉你“如果要追问写入如何落盘，从哪一行开始读”，而不是把五个产品压成一张可以横向比较性能的榜单。不同项目的入口粒度并不相同：有的从段的入口函数开始，有的从代理任务开始，有的只是 PostgreSQL 访问方法内部的一个步骤。因此只能在同一个产品的列内理解调用关系，不能因为 Qdrant 的写入路径看起来短、Milvus 的路径看起来长，就推断谁更快或谁更可靠；那需要同一批数据、相同召回率和可控硬件下的实验。

每一条入口都要按同一套动作核对：打开固定提交的文件，找到表里给出的函数，看它先检查什么、再调用什么、最后返回给谁。然后把还没读到的部分列进“接下来应核对什么”。这样做的好处是结论可以复查：换了提交或行号变化，能重新定位；读到一半时也知道自己只掌握了局部入口，还没有证明整条链路。表里的源码引用只支持入口函数附近的代码，不支持把它外推成整个产品的架构保证。

### 本课主线：Faiss 一条链走到底

五个项目里，Faiss 最适合作为第一条完整主线，因为它是向量检索库而不是完整数据库，接口小，能在本机 CPU 上直接运行。本课只选 **Faiss** 走完整链：`add_with_ids` 添加向量并记录 ID → `IndexFlat::search` 按度量选计算函数 → 本课脚本实际运行删除与查询，对照返回的外部 ID。调用方如何持久化不是 Faiss 的职责，它把这段空白留给了数据库层——这正是第 16 课的问题。[1](#r1)[6](#r6)[7](#r7)

把脚本里的两条二维向量当作教学示例：编号 101 的向量是 `[1, 0]`，编号 205 的向量是 `[0, 1]`，查询向量是 `[0, 1]`。按 L2 距离计算，查询到 205 的平方距离是 `(0−0)² + (1−1)² = 0`，到 101 的平方距离是 `(0−1)² + (1−0)² = 2`，所以第一次查询最近的是 205，运行记录输出 `查询 [[205]]`。此时 205 和 101 都是以外部 ID 出现在结果里的，说明 `add_with_ids` 建立的 ID 映射让 `IndexFlat::search` 返回的是调用方传入的编号，而不只是内部行号。接着脚本调用 `remove_ids` 删除 205，再执行同一查询，最近的就只剩 101，输出 `删除后 [[101]]`。这段实际运行只覆盖写入、删除和检索；它没有展示索引如何写回磁盘，也没有展示并发读写或崩溃恢复，因为那些职责 Faiss 本身不承担，需要由数据库层实现并由后续实验单独验证。

### 其余四产品的专题条目

Qdrant、Milvus、pgvector、LanceDB 只作对应机制的专题索引，各自列写入/查询入口和“接下来应核对什么”，不宣称在本课完成了同深度的推导。读表时可以按“写入做了什么、查询做了什么、下一步追什么”三列来核对：写入列给出接收点，查询列给出检索点，最后一列提示还缺哪一段证据。这里的“下一步”不是随口猜测，而是每一项都对应本课程后面或前面某一课的深读路径；本课只把入口钉住，避免把入口函数误当成全部机制。

| 项目 | 写入一路 | 查询一路 | 接下来应核对什么 |
|---|---|---|---|
| Faiss | add_with_ids 添加向量并记录 ID [1](#r1) | IndexFlat::search 按度量选计算函数 [6](#r6) | 批量、CPU/GPU 支持与调用方的持久化职责 [7](#r7) |
| Qdrant | upsert_point 检查向量和版本，再替换或新增 [2](#r2) | search_batch 调用 vector_index.search 并处理 payload [2](#r2) | 结合 load_from_wal 追重放，再查分片副本 [8](#r8)[9](#r9) |
| Milvus | insertTask.Execute 分配段、重打包、Produce [3](#r3) | searchTask.Execute 分派，reduceResults 合并 [10](#r10) | 核对段加载、索引构建和对象存储边界 [11](#r11) |
| pgvector | hnswinsert 跳过空值并调用 HnswInsertTuple [4](#r4) | hnswgettuple 检查排序和 MVCC 快照，再取扫描值 [12](#r12) | 查看执行计划、过滤时机与 PostgreSQL WAL [13](#r13) |
| LanceDB | add 选择写模式，执行数据流并更新 latest [5](#r5) | vector_search 返回 query().nearest_to 构建器，尚未消费结果 [14](#r14) | 再追执行、列式数据和表版本管理 [15](#r15)[16](#r16) |

逐行看，Qdrant 的入口在段这一层：写入函数先检查向量和版本，再决定替换还是新增。查询函数调用向量索引并处理 payload，但段入口不包含 WAL 重放和分片副本的全貌。因此要回到 `load_from_wal` 以及分布式部署文档中核对恢复、分片与复制，对应第 22 课和第 31 课的问题。[2](#r2)[8](#r8)[9](#r9) Milvus 的入口在代理任务层：写入任务涉及分配段、重新打包和 Produce，查询任务把请求分派给分片，再用 `reduceResults` 合并。这正好接上第 30 课的分发聚合和第 32 课的段加载、索引构建与对象存储边界；但这些步骤如何衔接，仍得查 Milvus 的组件文档。[3](#r3)[10](#r10)[11](#r11)

pgvector 的入口在 PostgreSQL 的索引访问方法内部：HNSW 插入先跳过空值，再调用 `HnswInsertTuple`。扫描时它检查排序和 MVCC 快照，再取扫描值。这提醒我们，向量索引不是独立运行的数据库，查询结果还受 PostgreSQL 的执行计划、过滤时机和 WAL 约束，所以要把索引行为放回数据库事务与持久化体系中检查。[4](#r4)[12](#r12)[13](#r13) LanceDB 的入口在表对象上：`add` 选择写模式、执行数据流并更新 `latest` 版本。`vector_search` 返回的是 `query().nearest_to` 构建器，还没有真正消费结果；因此只看这个函数不能得出查询如何执行，需要继续追构建器执行、列式数据布局和表版本管理。[5](#r5)[14](#r14)[15](#r15)[16](#r16)

### 怎样用这些证据选型？

有了这些入口，选型时第一步不是问“哪个产品函数更少”，而是把业务硬要求写出来，再找对应的证据。如果已有 PostgreSQL 的版本过滤和事务是硬要求，先验证 pgvector 的实际执行计划：过滤条件是在扫描前缩小候选，还是在扫描后丢弃结果，会直接影响召回和延迟，不能只看它有一个 HNSW 扫描函数就下结论。[13](#r13) 如果瓶颈是索引构建和查询资源互相挤占，就验证分离部署后冷加载代价：第 32 课算过，多台冷节点同时从共享存储拉文件时，总传输时间受共享带宽限制，不能只看到“存算分离”就假设扩容立刻变快。[17](#r17) 这些都是下一轮实验假设，不能靠调用链得出产品性能排名；调用链回答“职责在哪里”，性能、稳定性和恢复能力要靠可复现实验、故障注入和等召回比较来回答。

把入口读清楚还有一个现实好处：向团队提问时能给出准确位置。与其笼统地说“我们怀疑向量检索慢”，不如指出怀疑的是 pgvector 的过滤发生在扫描之前还是之后，或者 Milvus 的查询是否把时间花在 `reduceResults` 的合并上——后者是否成立已经超出本课源码入口的证据范围，需要单独设计实验。选型的每一步都应该把“源码看到的机制”转成可以被实验推翻的假设，再用同一批数据、相同召回率和可控硬件去测试。

本课的证据也有清楚边界。Faiss 这一条线有本地 CPU 实际运行，能从输出核对写入、删除与查询返回的外部 ID；其余四个产品只读了固定提交上的源码入口，没有在本课完成部署或压力测试，也没有验证网络、事务和恢复路径。表中“接下来应核对什么”给出的就是尚未在本课证明的部分，不能把导航表当成完整架构推导，更不能据此承诺某个产品在特定负载下的表现。下一阶段把一篇长手册变成可以检索、可以引用出处的答复，首先会遇到另一个问题：一篇长文档应该怎样切分，才能让每条回答都找得到原文。

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [18](#r18)。

```sh
python3 lessons/stage04_scale/lesson33_products/demo.py
```

```text
查询 [[205]]
删除后 [[101]]
```

脚本只做本地 Faiss CPU 写入和查询。它写入向量 `[1, 0]`（ID 101）和 `[0, 1]`（ID 205），用 `[0, 1]` 查询时返回距离更近的 205；把 205 删除后再次查询，只剩 101，核对返回的外部 ID。其余四个产品只读源码，未部署或压测；它们的深读路径分别由第 16、18、22、24 课的引用承接。下一阶段把手册变成有出处的答复。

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
