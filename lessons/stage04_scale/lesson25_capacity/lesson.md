# 第 25 课 · 一亿、十亿条向量需要多少资源？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../../stage03_storage/lesson24_service/lesson.md) · [下一课](../lesson26_io/lesson.md)

## 先算一行，再乘十亿

把第 15 课的 bytes 和 RSS 分开看。设向量维度 768，每个坐标 4 字节。每行 3072 字节，乘一亿是 307.2 GB，乘十亿是 3.072 TB。这里全部使用十进制单位。[1](#r1)

### 一张能改假设的预算表

假设每点另分配 64 个四字节边槽和 24 字节元数据，合计增加 280 字节。如果另存 96 字节 PQ 码，主体压缩比为 32，但仍保留原向量做精排时两者要相加。[1](#r1)[2](#r2)

每项的来源与缺项分开列：

| 项目 | 来源 | 未计入的缺项 |
|---|---|---|
| 原始向量 3072 B/行 | 维度×4 字节 | 对齐填充 |
| 边槽 256 B/行 | 64×4 字节假设值 | 图的上层边、分配器开销 |
| 元数据 24 B/行 | 假设值 | 主键字符串、版本字段真实长度 |
| PQ 码 96 B/行 | 第 12 课：96 组×1 字节 | 码本本身（固定成本） |
| 缓存 10% | 假设比例 | 命中率随工作负载变化 |

把原向量与边放在磁盘，内存留压缩码和一成节点的完整缓存。算完单副本再乘副本数，重建期间还可能同时保留新旧索引。磁盘总量、平时常驻和建库峰值必须分别规划。[2](#r2)[3](#r3)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [4](#r4)。

```sh
python3 lessons/stage04_scale/lesson25_capacity/demo.py
```

```text
100000000 两副本磁盘 GB 670.4 内存 GB 86.24 额外重建一份磁盘 GB 335.2
1000000000 两副本磁盘 GB 6704.0 内存 GB 862.4 额外重建一份磁盘 GB 3352.0
```

将缓存比例从 10% 改为 1%，哪一项不变？结果是预算模型，不是推荐配置。下一课看省下的内存会换来多少访问。

## 参考文献

<a id="r1"></a>[1] [Faiss Wiki，Faiss indexes，Summary of methods 与 Cell-probe methods](https://github.com/facebookresearch/faiss/wiki/Faiss-indexes)（查阅于 2026-12-26）

<a id="r2"></a>[2] [Subramanya 等，DiskANN，NeurIPS 2019，§2–3、算法 1–3](https://papers.nips.cc/paper_files/paper/2019/file/09853c7fb1d3f8ee67a61b6bf4a7f8e6-Paper.pdf)（查阅于 2026-12-26）

<a id="r3"></a>[3] [Qdrant，Distributed Deployment，Sharding、Replication 与 Consistency](https://qdrant.tech/documentation/distributed_deployment/)（查阅于 2026-12-26）

<a id="r4"></a>[4] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
