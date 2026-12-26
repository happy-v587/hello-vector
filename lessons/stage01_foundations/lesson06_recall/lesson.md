# 第 6 课 · 当数据增长到千万级，如何加速检索？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson05_trees/lesson.md) · [下一课](../lesson07_flat/lesson.md)

## 搜得快，但漏掉了谁？

设有一千万行，每行 768 个四字节数。只算原始数组就有 30.72 GB。若单次全扫必须从内存读取一次且有效带宽假设为 60 GB/s，仅这部分理想时间就是 0.512 秒。这里是容量推算，批量复用和缓存会改变条件。[1](#r1)

### 先给近似结果准备答案

允许检索器跳过一些可能含有更好答案的区域，得到近似最近邻搜索（ANN）。用相同数据、距离和同分规则的 Flat 结果作参照。精确前四名是 A、B、C、D，近似返回 A、C、E、F。交集只有两项。本课程的索引 Recall@4 定义为 2/4，衡量找回多少精确近邻。文献中还存在只看第一名是否命中的口径。[2](#r2)

### 用同一组查询比较

单次响应耗时是延迟，一段时间完成的查询数除以秒数是吞吐量 QPS。把一百个请求同时送出，完成一批的耗时除以一百不能代表每位用户的等待时间。比较前先固定并发、查询集、内存限制和召回目标。[3](#r3)[2](#r2)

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

把近似列表换成 D、C、B、A。集合召回不变，第一名却不同。第 7 课先实现一个可用来判卷的精确检索器。

## 参考文献

<a id="r1"></a>[1] [Faiss Wiki，Faiss indexes，Summary of methods 与 Cell-probe methods](https://github.com/facebookresearch/faiss/wiki/Faiss-indexes)（查阅于 2026-12-26）

<a id="r2"></a>[2] [The Faiss Library，arXiv 2401.08281v4，Recall、Scalar quantizers、Product quantization 与 ADC](https://arxiv.org/pdf/2401.08281)（查阅于 2026-12-26）

<a id="r3"></a>[3] [ANN-Benchmarks，Results 与 Reproducing](https://github.com/erikbern/ann-benchmarks)（查阅于 2026-12-26）

<a id="r4"></a>[4] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
