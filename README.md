<p align="center">
  <img src="docs/images/hello-vector.svg" width="100%" alt="Hello Vector · 从零实现向量数据库">
</p>

<p align="center">
  <strong>5 个阶段 · 40 节中文教程 · Python 实验 · 开源项目源码导读</strong>
</p>

<p align="center">
  <a href="lessons/stage01_foundations/lesson01_vectors/lesson.md">开始第一课</a> ·
  <a href="#课程目录">课程目录</a> ·
  <a href="syllabus.md">完整大纲</a> ·
  <a href="results.md">实验报告</a> ·
  <a href="models.md">本地模型实战</a>
</p>

## Hello Vector 是什么？

> 你问“主库宕机后怎么恢复服务？”，搜索却把“如何恢复误删的表”排在第一位。问题出在理解错了“恢复”，还是检索时漏掉了正确的文档？

**Hello Vector 是一套从零实现向量数据库的中文教程。** 我们从一杯果茶开始，用甜度和酸度画出一张坐标图。等你能用尺子找出最相似的饮料，就把菜单换成技术手册，亲手写出第一个检索器。

接下来，每一步都要做取舍。少查几个分组，会漏掉哪些文档？把向量压缩到原来的几十分之一，还能找对吗？服务刚刚确认写入就崩溃，重启后数据还在吗？你可以先猜，再用代码验证。最后回到开头的问题，逐项检查[候选排名、证据和回答](lessons/stage05_applications/lesson39_rag/model-output.txt)。

## 从哪里开始？

读第一课只需要会加减法。动手部分适合掌握 Python 基础的读者，无需提前学过机器学习。

**从零学习路线（连续区间，每课只依赖前文）**：第 1–7 课打基础 → 第 8–15 课学索引 → 第 16–24 课学内核 → 第 25–33 课学架构 → 第 34–40 课做应用。第一阶段入口见下方目录。

下面是**重点导航**，不是从零路径：每一行都列出它需要的前置知识，缺了先回补再点进去。

| 我想…… | 重点章节 | 需要先掌握 |
|---|---|---|
| 搞懂索引为什么快 | [第 8–15 课](lessons/stage02_indexes/lesson08_kmeans/lesson.md) | 第 3 课距离、第 4 课 Top-K、第 7 课契约 |
| 研究数据库内核 | [第 16–24 课](lessons/stage03_storage/lesson16_schema/lesson.md) | 第 7 课契约、第 15 课索引选型 |
| 理解大规模架构 | [第 25–33 课](lessons/stage04_scale/lesson25_capacity/lesson.md) | 第 11 课 HNSW、第 15 课资源测量、第 24 课服务 |
| 改进知识库问答 | [第 34–40 课](lessons/stage05_applications/lesson34_chunk/lesson.md) | 第 24 课服务、第 36/37/38 课检索与重排 |

> **完成状态与“能运行”是两件事。** 每课正文、实验、引用核验与前置依赖的分项状态见[逐课完成状态账本](docs/status.md)；引用支持范围的核验见[参考文献账本](docs/references.md)。

## 快速开始

**直接阅读** · 打开[第一课](lessons/stage01_foundations/lesson01_vectors/lesson.md)，在图上找出离你最近的一杯茶。每课都附带运行记录和参考文献，可以先读完再装环境。

**本地运行** · 第一课只使用 Python 标准库。

```sh
git clone https://github.com/happy-v587/hello-vector.git
cd hello-vector
python3 lessons/stage01_foundations/lesson01_vectors/drinks.py
```

第一次运行会推荐**茉莉茶**。把 [drinks.py](lessons/stage01_foundations/lesson01_vectors/drinks.py) 中的 `preference` 从 `[2, 1]` 改成 `[2, 4]`，再运行一次。甜度没有变，为什么推荐变成了柠檬茶？

## 课程目录

按顺序学习时，点题目看正文，点「代码」看实现，点「记录」核对输出。课文顶部可以切换相邻章节。

### 一 · 用坐标表示信息，找出最近的文档

**阶段产出**：[内存版 Flat 检索引擎](lessons/stage01_foundations/lesson07_flat/flat.py)与[共享数据与精确答案](lessons/stage02_indexes/dataset.py)（第 7 课）。

从手工特征到文本向量，先建立一套能给后续算法判分的精确答案。

| 课 | 从问题开始 | 动手验证 |
|---|---|---|
| 01 | [计算机如何描述一个事物？](lessons/stage01_foundations/lesson01_vectors/lesson.md) | [代码](lessons/stage01_foundations/lesson01_vectors/drinks.py) · [记录](lessons/stage01_foundations/lesson01_vectors/output.txt) |
| 02 | [计算机如何理解一段文字？](lessons/stage01_foundations/lesson02_embedding/lesson.md) | [代码](lessons/stage01_foundations/lesson02_embedding/demo.py) · [记录](lessons/stage01_foundations/lesson02_embedding/output.txt) |
| 03 | [如何判断两个向量是否相似？](lessons/stage01_foundations/lesson03_distance/lesson.md) | [代码](lessons/stage01_foundations/lesson03_distance/demo.py) · [记录](lessons/stage01_foundations/lesson03_distance/output.txt) |
| 04 | [如何找到最相似的十篇文章？](lessons/stage01_foundations/lesson04_topk/lesson.md) | [代码](lessons/stage01_foundations/lesson04_topk/demo.py) · [记录](lessons/stage01_foundations/lesson04_topk/output.txt) |
| 05 | [为什么传统数据库索引难以解决向量检索问题？](lessons/stage01_foundations/lesson05_trees/lesson.md) | [代码](lessons/stage01_foundations/lesson05_trees/demo.py) · [记录](lessons/stage01_foundations/lesson05_trees/output.txt) |
| 06 | [当数据增长到千万级，如何加速检索？](lessons/stage01_foundations/lesson06_recall/lesson.md) | [代码](lessons/stage01_foundations/lesson06_recall/demo.py) · [记录](lessons/stage01_foundations/lesson06_recall/output.txt) |
| 07 | [从零实现一个向量检索引擎](lessons/stage01_foundations/lesson07_flat/lesson.md) | [代码](lessons/stage01_foundations/lesson07_flat/flat.py) · [记录](lessons/stage01_foundations/lesson07_flat/output.txt) |

### 二 · 比较分桶、图导航与压缩

**阶段产出**：[统一引擎](lessons/stage02_indexes/engine.py)在 Flat/IVF/HNSW/IVF-PQ 间切换同一数据（第 15 课），对照 Faiss 基准。

同一批查询，分别改变搜索范围、图的连接方式和编码精度。重点看漏掉了谁，以及为什么。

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

### 三 · 写入、更新与崩溃恢复

**阶段产出**：[单机持久化服务](lessons/stage03_storage/lesson24_service/service.py)：WAL + 落盘段 + 快照 + 压实（第 24 课）。

沿一次写入追踪日志、内存和文件，再用进程中断验证恢复结果。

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

### 四 · 从磁盘访问到分布式架构

**阶段产出**：容量预算、Vamana/Beam 原型、分片/副本/发布时序（第 25–32 课），未部署真实集群。

先算十亿条向量的资源预算，再模拟分片超时和副本延迟。这里用小实验研究大规模架构，未部署十亿级集群。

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

### 五 · 让答案能追溯到证据

**阶段产出**：[知识库问答原型](lessons/stage05_applications/lesson39_rag/rag.py)接入第 24 课服务，与[分层评测](lessons/stage05_applications/lesson40_evaluation/evaluate.py)（第 39、40 课）。

把手册拆成可引用的段落，组合检索、重排、生成与拒答，最后分开评估检索和回答质量。

| 课 | 从问题开始 | 动手验证 |
|---|---|---|
| 34 | [如何把一篇长文档存入向量数据库？](lessons/stage05_applications/lesson34_chunk/lesson.md) | [代码](lessons/stage05_applications/lesson34_chunk/demo.py) · [记录](lessons/stage05_applications/lesson34_chunk/output.txt) |
| 35 | [如何选择适合业务的 Embedding 模型？](lessons/stage05_applications/lesson35_model/lesson.md) | [代码](lessons/stage05_applications/lesson35_model/demo.py) · [记录](lessons/stage05_applications/lesson35_model/output.txt) |
| 36 | [为什么搜错误码时，向量检索可能不如关键词检索？](lessons/stage05_applications/lesson36_bm25/lesson.md) | [代码](lessons/stage05_applications/lesson36_bm25/bm25.py) · [记录](lessons/stage05_applications/lesson36_bm25/output.txt) |
| 37 | [如何结合关键词检索和语义检索？](lessons/stage05_applications/lesson37_hybrid/lesson.md) | [代码](lessons/stage05_applications/lesson37_hybrid/fusion.py) · [记录](lessons/stage05_applications/lesson37_hybrid/output.txt) |
| 38 | [如何把最有价值的文档排在前面？](lessons/stage05_applications/lesson38_rerank/lesson.md) | [代码](lessons/stage05_applications/lesson38_rerank/demo.py) · [记录](lessons/stage05_applications/lesson38_rerank/output.txt) |
| 39 | [如何让大模型根据知识库回答问题？](lessons/stage05_applications/lesson39_rag/lesson.md) | [代码](lessons/stage05_applications/lesson39_rag/rag.py) · [记录](lessons/stage05_applications/lesson39_rag/output.txt) |
| 40 | [如何判断整个系统做得好不好？](lessons/stage05_applications/lesson40_evaluation/lesson.md) | [代码](lessons/stage05_applications/lesson40_evaluation/evaluate.py) · [记录](lessons/stage05_applications/lesson40_evaluation/output.txt) |

> **读实验报告时，先看比较条件。** 在[第 15 课的随机数据实验](results.md)中，查完全部 32 个桶，IVF-Flat 的 Recall@10 为 100%，IVF-PQ 为 28.3%。为什么查遍所有桶仍会漏掉近邻？[第 14 课](lessons/stage02_indexes/lesson14_ivfpq/lesson.md)用四组对照拆开了分桶和量化的影响。

## 复现实验

全套默认实验使用 Python 3.13。以下命令适用于 macOS 和 Linux，在仓库根目录执行。

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -m unittest discover -v
python3 verify.py
```

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -m unittest discover -v
python3 verify.py
```

[验证脚本](verify.py)分四层报告：脚本运行、结构检查（标题、链接、引用编号）、数值验证（确定性输出与第 15 课基准的召回/全探查不变量）、文献核验（见 [docs/references.md](docs/references.md)，逐句验收另行进行）。错误输出（缺行、乱序、错误召回）会被负面测试拦下。仓库自带 [CI](.github/workflows/ci.yml)，在 Python 3.13 上执行测试与验证。计时和内存占用因环境而异。默认流程无需启动数据库或下载模型。

想观察真实模型怎样回答，可以单独运行[第 39 课的 BGE 与 Qwen 实验](models.md)（含安装、失败诊断与重排模型通道）。课程使用教学语料，单机服务与分布式实验是独立原型，适用范围见[实验报告](results.md)。每课的正文、实验、引用核验与前置依赖状态见[完成状态账本](docs/status.md)。

## 参与贡献

欢迎通过 [Issues](https://github.com/happy-v587/hello-vector/issues) 提交勘误、复现结果或改进建议。如果某一段读起来太跳跃，请附上课号、原句，以及从哪一步开始跟不上。如果实验结果不同，请附运行命令、环境和实际输出。

补充课程内容时，请按[课程大纲第七节](syllabus.md)标明依据，并同步[完成状态账本](docs/status.md)与[参考文献账本](docs/references.md)。讲解源码时给出固定提交与关键函数，分享实验时区分实测、模拟和估算。

## 致谢

感谢 [Datawhale 的 Hello-Agents](https://github.com/datawhalechina/hello-agents/blob/main/README.md) 为本教程的学习导航提供参考。课程中读到的论文、官方文档与开源实现，均在对应章节末尾列出。
