# Hello Vector · 从零实现向量数据库

[第一课 · 从一杯果茶开始](lessons/stage01_foundations/lesson01_vectors/lesson.md) · [完整大纲与知识图谱](syllabus.md) · [实验报告](results.md) · [本地模型实验](models.md)

当你问“主库宕机后怎么恢复服务”，为什么搜索可能先返回“恢复误删的表”？从找出两点间的距离开始，逐步做出能检索手册、提供原文出处、在证据不足时拒答的教学原型。

**第一版共 40 课。** 每课可以单独运行。先猜结果，再看代码和实测记录。文中的数字引用跳到本课末尾，源码链接指向固定提交。第三、四阶段的系统实验是独立原型，具体范围见实验报告。

## 复现实验

在项目根目录执行。第 1 课只需 Python。全套默认实验使用 Python 3.13，以下命令适用于 macOS 和 Linux。依赖版本见 [requirements.txt](requirements.txt)。

```sh
python3 lessons/stage01_foundations/lesson01_vectors/drinks.py
python3.13 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -m unittest discover -v
```

运行 `python3 verify.py` 可依次检查 40 个入口、引用编号、文件链接和可复现输出。计时随环境变化。默认不下载模型、不启动数据库服务。第 39 课可选用本地模型。

## 一 · 用坐标表示信息，找出最近的文档

| 课 | 从问题开始 | 动手验证 |
|---|---|---|
| 01 | [计算机如何描述一个事物？](lessons/stage01_foundations/lesson01_vectors/lesson.md) | [代码](lessons/stage01_foundations/lesson01_vectors/drinks.py) · [记录](lessons/stage01_foundations/lesson01_vectors/output.txt) |
| 02 | [计算机如何理解一段文字？](lessons/stage01_foundations/lesson02_embedding/lesson.md) | [代码](lessons/stage01_foundations/lesson02_embedding/demo.py) · [记录](lessons/stage01_foundations/lesson02_embedding/output.txt) |
| 03 | [如何判断两个向量是否相似？](lessons/stage01_foundations/lesson03_distance/lesson.md) | [代码](lessons/stage01_foundations/lesson03_distance/demo.py) · [记录](lessons/stage01_foundations/lesson03_distance/output.txt) |
| 04 | [如何找到最相似的十篇文章？](lessons/stage01_foundations/lesson04_topk/lesson.md) | [代码](lessons/stage01_foundations/lesson04_topk/demo.py) · [记录](lessons/stage01_foundations/lesson04_topk/output.txt) |
| 05 | [为什么传统数据库索引难以解决向量检索问题？](lessons/stage01_foundations/lesson05_trees/lesson.md) | [代码](lessons/stage01_foundations/lesson05_trees/demo.py) · [记录](lessons/stage01_foundations/lesson05_trees/output.txt) |
| 06 | [当数据增长到千万级，如何加速检索？](lessons/stage01_foundations/lesson06_recall/lesson.md) | [代码](lessons/stage01_foundations/lesson06_recall/demo.py) · [记录](lessons/stage01_foundations/lesson06_recall/output.txt) |
| 07 | [从零实现一个向量检索引擎](lessons/stage01_foundations/lesson07_flat/lesson.md) | [代码](lessons/stage01_foundations/lesson07_flat/flat.py) · [记录](lessons/stage01_foundations/lesson07_flat/output.txt) |

## 二 · 比较分桶、图导航与压缩

| 课 | 从问题开始 | 动手验证 |
|---|---|---|
| 08 | [能不能先把相似的向量放在一起？](lessons/stage02_indexes/lesson08_kmeans/lesson.md) | [代码](lessons/stage02_indexes/lesson08_kmeans/demo.py) · [记录](lessons/stage02_indexes/lesson08_kmeans/output.txt) |
| 09 | [如何通过聚类加速向量检索？](lessons/stage02_indexes/lesson09_ivf/lesson.md) | [代码](lessons/stage02_indexes/lesson09_ivf/search.py) · [记录](lessons/stage02_indexes/lesson09_ivf/output.txt) |
| 10 | [能不能顺着相似关系找到目标？](lessons/stage02_indexes/lesson10_graph/lesson.md) | [代码](lessons/stage02_indexes/lesson10_graph/demo.py) · [记录](lessons/stage02_indexes/lesson10_graph/output.txt) |
| 11 | [如何构建一个高效的多层导航图？](lessons/stage02_indexes/lesson11_hnsw/lesson.md) | [代码](lessons/stage02_indexes/lesson11_hnsw/hnsw.py) · [记录](lessons/stage02_indexes/lesson11_hnsw/output.txt) |
| 12 | [向量太占内存，能不能压缩？](lessons/stage02_indexes/lesson12_quantization/lesson.md) | [代码](lessons/stage02_indexes/lesson12_quantization/demo.py) · [记录](lessons/stage02_indexes/lesson12_quantization/output.txt) |
| 13 | [向量压缩后如何计算距离？](lessons/stage02_indexes/lesson13_pq/lesson.md) | [代码](lessons/stage02_indexes/lesson13_pq/demo.py) · [记录](lessons/stage02_indexes/lesson13_pq/output.txt) |
| 14 | [如何同时减少计算量和内存占用？](lessons/stage02_indexes/lesson14_ivfpq/lesson.md) | [代码](lessons/stage02_indexes/lesson14_ivfpq/demo.py) · [记录](lessons/stage02_indexes/lesson14_ivfpq/output.txt) |
| 15 | [生产环境应该选择哪种索引？](lessons/stage02_indexes/lesson15_benchmark/lesson.md) | [代码](lessons/stage02_indexes/lesson15_benchmark/benchmark.py) · [记录](lessons/stage02_indexes/lesson15_benchmark/output.txt) |

## 三 · 写入、更新与崩溃恢复

| 课 | 从问题开始 | 动手验证 |
|---|---|---|
| 16 | [Faiss 距离一个真正的数据库还差什么？](lessons/stage03_storage/lesson16_schema/lesson.md) | [代码](lessons/stage03_storage/lesson16_schema/demo.py) · [记录](lessons/stage03_storage/lesson16_schema/output.txt) |
| 17 | [向量和元数据如何存储在磁盘上？](lessons/stage03_storage/lesson17_segment/lesson.md) | [代码](lessons/stage03_storage/lesson17_segment/demo.py) · [记录](lessons/stage03_storage/lesson17_segment/output.txt) |
| 18 | [新写入的数据如何立即被搜索到？](lessons/stage03_storage/lesson18_flush/lesson.md) | [代码](lessons/stage03_storage/lesson18_flush/demo.py) · [记录](lessons/stage03_storage/lesson18_flush/output.txt) |
| 19 | [写入成功后数据库突然宕机怎么办？](lessons/stage03_storage/lesson19_wal/lesson.md) | [代码](lessons/stage03_storage/lesson19_wal/demo.py) · [记录](lessons/stage03_storage/lesson19_wal/output.txt) |
| 20 | [数据库重启后如何恢复数据？](lessons/stage03_storage/lesson20_replay/lesson.md) | [代码](lessons/stage03_storage/lesson20_replay/demo.py) · [记录](lessons/stage03_storage/lesson20_replay/output.txt) |
| 21 | [如何更新和删除已经建立索引的向量？](lessons/stage03_storage/lesson21_compaction/lesson.md) | [代码](lessons/stage03_storage/lesson21_compaction/demo.py) · [记录](lessons/stage03_storage/lesson21_compaction/output.txt) |
| 22 | [多个请求同时读写如何保证正确性？](lessons/stage03_storage/lesson22_snapshot/lesson.md) | [代码](lessons/stage03_storage/lesson22_snapshot/demo.py) · [记录](lessons/stage03_storage/lesson22_snapshot/output.txt) |
| 23 | [如何同时支持向量搜索和条件过滤？](lessons/stage03_storage/lesson23_filter/lesson.md) | [代码](lessons/stage03_storage/lesson23_filter/demo.py) · [记录](lessons/stage03_storage/lesson23_filter/output.txt) |
| 24 | [如何实现一个可靠的单机向量数据库？](lessons/stage03_storage/lesson24_service/lesson.md) | [代码](lessons/stage03_storage/lesson24_service/service.py) · [记录](lessons/stage03_storage/lesson24_service/output.txt) |

## 四 · 从磁盘访问到分布式架构

| 课 | 从问题开始 | 动手验证 |
|---|---|---|
| 25 | [一亿、十亿条向量需要多少资源？](lessons/stage04_scale/lesson25_capacity/lesson.md) | [代码](lessons/stage04_scale/lesson25_capacity/demo.py) · [记录](lessons/stage04_scale/lesson25_capacity/output.txt) |
| 26 | [为什么把 HNSW 直接放到磁盘上可能很慢？](lessons/stage04_scale/lesson26_io/lesson.md) | [代码](lessons/stage04_scale/lesson26_io/demo.py) · [记录](lessons/stage04_scale/lesson26_io/output.txt) |
| 27 | [如何构建适合磁盘访问的图索引？](lessons/stage04_scale/lesson27_vamana/lesson.md) | [代码](lessons/stage04_scale/lesson27_vamana/demo.py) · [记录](lessons/stage04_scale/lesson27_vamana/output.txt) |
| 28 | [DiskANN 如何利用有限内存搜索海量向量？](lessons/stage04_scale/lesson28_diskann/lesson.md) | [代码](lessons/stage04_scale/lesson28_diskann/demo.py) · [记录](lessons/stage04_scale/lesson28_diskann/output.txt) |
| 29 | [海量向量如何分配到多台机器？](lessons/stage04_scale/lesson29_shard/lesson.md) | [代码](lessons/stage04_scale/lesson29_shard/demo.py) · [记录](lessons/stage04_scale/lesson29_shard/output.txt) |
| 30 | [分布式环境下如何找到全局 Top-K？](lessons/stage04_scale/lesson30_merge/lesson.md) | [代码](lessons/stage04_scale/lesson30_merge/demo.py) · [记录](lessons/stage04_scale/lesson30_merge/output.txt) |
| 31 | [某台机器宕机后如何继续提供服务？](lessons/stage04_scale/lesson31_replica/lesson.md) | [代码](lessons/stage04_scale/lesson31_replica/demo.py) · [记录](lessons/stage04_scale/lesson31_replica/output.txt) |
| 32 | [如何实现存储与计算独立扩缩容？](lessons/stage04_scale/lesson32_disaggregation/lesson.md) | [代码](lessons/stage04_scale/lesson32_disaggregation/demo.py) · [记录](lessons/stage04_scale/lesson32_disaggregation/output.txt) |
| 33 | [主流向量数据库是如何实现这些机制的？](lessons/stage04_scale/lesson33_products/lesson.md) | [代码](lessons/stage04_scale/lesson33_products/demo.py) · [记录](lessons/stage04_scale/lesson33_products/output.txt) |

## 五 · 让答案能追溯到证据

| 课 | 从问题开始 | 动手验证 |
|---|---|---|
| 34 | [如何把一篇长文档存入向量数据库？](lessons/stage05_applications/lesson34_chunk/lesson.md) | [代码](lessons/stage05_applications/lesson34_chunk/demo.py) · [记录](lessons/stage05_applications/lesson34_chunk/output.txt) |
| 35 | [如何选择适合业务的 Embedding 模型？](lessons/stage05_applications/lesson35_model/lesson.md) | [代码](lessons/stage05_applications/lesson35_model/demo.py) · [记录](lessons/stage05_applications/lesson35_model/output.txt) |
| 36 | [为什么搜错误码时，向量检索可能不如关键词检索？](lessons/stage05_applications/lesson36_bm25/lesson.md) | [代码](lessons/stage05_applications/lesson36_bm25/bm25.py) · [记录](lessons/stage05_applications/lesson36_bm25/output.txt) |
| 37 | [如何结合关键词检索和语义检索？](lessons/stage05_applications/lesson37_hybrid/lesson.md) | [代码](lessons/stage05_applications/lesson37_hybrid/fusion.py) · [记录](lessons/stage05_applications/lesson37_hybrid/output.txt) |
| 38 | [如何把最有价值的文档排在前面？](lessons/stage05_applications/lesson38_rerank/lesson.md) | [代码](lessons/stage05_applications/lesson38_rerank/demo.py) · [记录](lessons/stage05_applications/lesson38_rerank/output.txt) |
| 39 | [如何让大模型根据知识库回答问题？](lessons/stage05_applications/lesson39_rag/lesson.md) | [代码](lessons/stage05_applications/lesson39_rag/rag.py) · [记录](lessons/stage05_applications/lesson39_rag/output.txt) |
| 40 | [如何判断整个系统做得好不好？](lessons/stage05_applications/lesson40_evaluation/lesson.md) | [代码](lessons/stage05_applications/lesson40_evaluation/evaluate.py) · [记录](lessons/stage05_applications/lesson40_evaluation/output.txt) |
