# 第 11 课 · 如何构建一个高效的多层导航图？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson10_graph/lesson.md) · [下一课](../lesson12_quantization/lesson.md)

## 新手册插在哪一层？

把底层想成全部手册的目录。每来一篇，先抽一个最高层，进入从底层到该层的所有目录。Faiss 的 random_level 从概率表采样。少数高层节点让搜索先在稀疏的图上移动。[1](#r1)[2](#r2)

### 跟着新节点走一遍

假设入口在第 3 层，新点最高在第 1 层。第 3、2 层只寻找更好的起点。第 1、0 层扩大候选池，挑选邻居，先写新点到旧点的边，再尝试补反向边。旧点邻居满了还要裁剪，所以不能假定每条边永久对称。[2](#r2)[3](#r3)

### 三个旋钮分别控制什么？

M 影响图的连接预算，各层上限可以不同。efConstruction 控制建图搜索候选宽度，efSearch 控制查询候选宽度。提高后者可以尝试更多路径，但无法补回所有缺失的边。先固定图再改查询宽度，才便于解释结果。[2](#r2)[4](#r4)

以下教学实现用几何抽层、最近 M 个邻居和有界候选池展示完整流程。省略论文的多样性启发式与并发锁，不能拿来预测 Faiss 性能。[2](#r2)[3](#r3)

### 查询也要从顶层出发吗？

用一个更小的教学图走一遍。目标是 8.6。顶层从 0 移到 8，距离从 8.6 降到 0.6。下降的意思是找到同一节点在下一层的位置。在底层比较 7、8、9，距离分别是 1.6、0.6、0.4，选 9。[2](#r2)[6](#r6)

```mermaid
flowchart LR
 subgraph L1[上层]
 A((0)) --- B((8))
 end
 subgraph L0[底层]
 C((0)) --- D((4)) --- E((7)) --- F((8)) --- G((9))
 end
 B -. 同一个节点 .-> F
```

对照 Faiss 的 HNSW::search，在高层找 greedy_update_nearest，接着看底层候选容量怎样取 efSearch 和 k 的较大值。再回到教学代码 Graph.search，注意本例只返回一名。图中的数是特意安排的坐标，实际脚本会随机分层。[5](#r5)[6](#r6)

## 动手验证

在项目根目录运行[本课代码](hnsw.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [5](#r5)。

```sh
python3 lessons/stage02_indexes/lesson11_hnsw/hnsw.py
```

```text
每层节点数 [50, 26, 9, 4, 1]
ef 1 找到 31
ef 8 找到 31
```

把 ef 从 1 提到 8，检查结果是否改善。小样本两次相同也可能是图已足够。下一课把注意力转向每个节点里最占空间的向量。

## 参考文献

<a id="r1"></a>[1] [faiss · HNSW.cpp · HNSW::random_level · L58–75](https://github.com/facebookresearch/faiss/blob/189a9d4461233de798c2eb17fb6d354ceda542e6/faiss/impl/HNSW.cpp#L58-L75)，提交 `189a9d4461233de798c2eb17fb6d354ceda542e6`

<a id="r2"></a>[2] [Malkov 与 Yashunin，HNSW，§4、算法 1–5](https://arxiv.org/pdf/1603.09320)（查阅于 2026-12-26）

<a id="r3"></a>[3] [faiss · HNSW.cpp · HNSW::add_links_starting_from · L482–520](https://github.com/facebookresearch/faiss/blob/189a9d4461233de798c2eb17fb6d354ceda542e6/faiss/impl/HNSW.cpp#L482-L520)，提交 `189a9d4461233de798c2eb17fb6d354ceda542e6`

<a id="r4"></a>[4] [pgvector 0.8.0，Indexing、Filtering、Iterative Index Scans、WAL](https://raw.githubusercontent.com/pgvector/pgvector/2627c5ff775ae6d7aef0c430121ccf857842d2f2/README.md)（查阅于 2026-12-26）

<a id="r5"></a>[5] 本课实验 · [hnsw.py](hnsw.py) · [运行记录](output.txt) · 复现命令见上文。

<a id="r6"></a>[6] [Faiss · HNSW.cpp · HNSW::search · L919–955](https://github.com/facebookresearch/faiss/blob/189a9d4461233de798c2eb17fb6d354ceda542e6/faiss/impl/HNSW.cpp#L919-L955)，提交 `189a9d4461233de798c2eb17fb6d354ceda542e6`。
