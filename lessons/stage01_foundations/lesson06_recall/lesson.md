# 第 6 课 · 当数据增长到千万级，如何加速检索？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson05_trees/lesson.md) · [下一课](../lesson07_flat/lesson.md)

## 1. 先算全扫要多久

设有一千万行，每行 768 个四字节数。只算原始数组就有 10⁷×768×4 = 30.72 GB。若单次全扫必须从内存读取一次且有效带宽假设为 60 GB/s，仅这部分理想时间就是 30.72/60 = 0.512 秒。**这是容量推算，不是实测延迟**：批量复用、缓存和真实带宽都会改变条件。它只说明一件事——全扫的耗时随数据量线性增长，十亿行时这个数字会大到不可接受。[1](#r1)

## 2. 允许漏掉谁？先给“漏”下定义

允许检索器跳过一些可能含有更好答案的区域，得到**近似最近邻搜索（ANN）**。判卷要有标准答案：用相同数据、距离和同分规则的 Flat 全扫结果作参照。

设精确前四名是 A、B、C、D，近似返回 A、C、E、F。交集只有两项。本课程的索引 Recall@4 定义为 2/4：**近似结果与精确前 K 的交集大小除以 K**。这个定义有两个前提：结果集合要去重，精确答案要按第 4 课的同分规则唯一确定——否则“漏掉谁”没有标准。文献中还存在只统计第一名是否命中（Recall@1）等其他口径，报告数字时要注明用的是哪一种。[2](#r2)

## 3. 预算估算与实际延迟分开

单次响应耗时是**延迟**，一段时间完成的查询数除以秒数是**吞吐量 QPS**。把一百个请求同时送出，完成一批的耗时除以一百不代表每位用户的等待时间——那是平均吞吐，不是单请求延迟。比较前先固定并发、查询集、内存限制和召回目标；先用第 1 节的算式做预算，再用真实环境测延迟，两者不能互相替代。[3](#r3)[2](#r2)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [4](#r4)。

```sh
python3 lessons/stage01_foundations/lesson06_recall/demo.py
```

```text
ACEF Recall@4 0.5
DCBA Recall@4 1.0
估算读取秒数 0.512
```

把近似列表换成 D、C、B、A：集合召回不变，第一名却不同——这说明 Recall@K 不看名次，名次质量由第 40 课的 MRR/NDCG 衡量。第 7 课先实现一个可用来判卷的精确检索器。

## 参考文献

<a id="r1"></a>[1] [Faiss Wiki，Faiss indexes，Summary of methods 与 Cell-probe methods](https://github.com/facebookresearch/faiss/wiki/Faiss-indexes)（查阅于 2026-12-26）

<a id="r2"></a>[2] [The Faiss Library，arXiv 2401.08281v4，Recall、Scalar quantizers、Product quantization 与 ADC](https://arxiv.org/pdf/2401.08281)（查阅于 2026-12-26）

<a id="r3"></a>[3] [ANN-Benchmarks，Results 与 Reproducing](https://github.com/erikbern/ann-benchmarks)（查阅于 2026-12-26）

<a id="r4"></a>[4] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
