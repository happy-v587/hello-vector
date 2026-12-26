# 第 13 课 · 向量压缩后如何计算距离？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson12_quantization/lesson.md) · [下一课](../lesson14_ivfpq/lesson.md)

## 1. 一万篇文章只用两本小字典

查询 (1,0,9,8) 仍保留原值。沿用上一课的码本。第一对子查询到 (0,0)、(1,1) 的平方距离分别为 1、1；第二对到 (8,8)、(9,9) 也都是 1。查表累加后四个编码都得 2。这个故意设计的平局提醒我们：**压缩会丢掉区分信息，ADC 得分可能分不出原本不同的向量。**

对照原向量距离——把编码解码回码本中心再算平方距离，四个也都是 2。两个数字一致不是巧合：因为平方距离能按不重叠的坐标组相加，**查表累加 = 先解码再算平方距离**，两者是同一件事的两种算法。但两者都可能不同于“对原始未量化向量”的距离。[1](#r1)[2](#r2)

## 2. 换一次查询，重做一次表

改成 (0,0,9,9)，两张表是 [0,2] 和 [2,0]。编码 [0,1] 得 0，编码 [1,1] 得 2。这一次能分开。查询变了，表要重做；查询没变时，表可以反复用。

底库被压缩、查询保留原值，叫**非对称距离计算 ADC**。Faiss 的 compute_distance_table 对每个子空间依次计算查询到各个中心的平方距离。每个子空间 b 位、m 个子空间，表有 m×2ᵇ 项，编码按位打包需要向上取整到字节。[3](#r3)[1](#r1)[4](#r4)

## 3. 用手指查一次表

第二次查询时，把编码的第一位当作第一行的列号，第二位当作第二行的列号。下面每个格子存的是平方距离。[3](#r3)[5](#r5)

| 子查询 | 查编号 0 | 查编号 1 |
|---|---:|---:|
| (0,0) | **0** | 2 |
| (9,9) | 2 | **0** |

对编码 [0,1]，读两格粗体数字，相加得 0。对 [1,0]，读另外两格，相加得 4。再查十万行，只要查询和码本没换，就能重复使用这张表。[3](#r3)[5](#r5)

## 4. 把成本算成账

运行记录把两类成本分开：**建表项数** = 每个码本每项算一次平方距离（本例 2×2=4）；**查表次数** = 每篇文档每组一次查表加一次加法（4 篇 × 2 组 = 8）。推广到十万篇、96 组：建表成本与文档数无关，查表成本随文档数线性增长。**增加码本大小改变每次查询的建表成本，增加文档数量增加查表次数**——这是两个可以分别做实验的旋钮。[3](#r3)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [5](#r5)。

```sh
python3 lessons/stage02_indexes/lesson13_pq/demo.py
```

```text
表 [[1, 1], [1, 1]]
doc0 (0, 1) ADC 2 原向量距离 2
doc1 (1, 1) ADC 2 原向量距离 2
doc2 (1, 0) ADC 2 原向量距离 2
doc3 (0, 0) ADC 2 原向量距离 2
建表项数 4 查表次数 8
表 [[0, 2], [2, 0]]
doc0 (0, 1) ADC 0 原向量距离 0
doc1 (1, 1) ADC 2 原向量距离 2
doc2 (1, 0) ADC 4 原向量距离 4
doc3 (0, 0) ADC 2 原向量距离 2
建表项数 4 查表次数 8
```

先增加码本大小，再增加文档数量：前者改变建表项数，后者改变查表次数，运行记录会分别变化。现在把这套计算放进 IVF 的桶内。

## 参考文献

<a id="r1"></a>[1] [The Faiss Library，arXiv 2401.08281v4，Recall、Scalar quantizers、Product quantization 与 ADC](https://arxiv.org/pdf/2401.08281)（查阅于 2026-12-26）

<a id="r2"></a>[2] [Boyd 与 Vandenberghe，Introduction to Applied Linear Algebra，§1.1、1.4、3.1–3.2、3.4、4.2](https://web.stanford.edu/~boyd/vmls/vmls.pdf)（查阅于 2026-12-26）

<a id="r3"></a>[3] [faiss · ProductQuantizer.cpp · ProductQuantizer::compute_distance_table · L429–446](https://github.com/facebookresearch/faiss/blob/189a9d4461233de798c2eb17fb6d354ceda542e6/faiss/impl/ProductQuantizer.cpp#L429-L446)，提交 `189a9d4461233de798c2eb17fb6d354ceda542e6`

<a id="r4"></a>[4] [Faiss Wiki，Faiss indexes，Summary of methods 与 Cell-probe methods](https://github.com/facebookresearch/faiss/wiki/Faiss-indexes)（查阅于 2026-12-26）

<a id="r5"></a>[5] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
