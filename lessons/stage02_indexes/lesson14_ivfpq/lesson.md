# 第 14 课 · 如何同时减少计算量和内存占用？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson13_pq/lesson.md) · [下一课](../lesson15_benchmark/lesson.md)

## 1. 已经知道是哪一组，还要存绝对位置吗？

把二维中心放在 (100, 0) 和 (100, 50)。文档 d1=(101.4, 48) 和 d2=(101.1, 48) 都落在第二个中心附近，相对中心只偏了 (1.4, −2) 和 (1.1, −2)。这个差叫**残差**。残差的数值范围比原坐标小得多，用同样多的码本项可以表达得更细。Faiss 的 IndexIVFPQ::encode 在 by_residual 开启时先算残差，再交给 PQ 编码；用平方距离查第 j 组时，查询也要减去对应中心，两张“坐标”才在同一张纸上。[1](#r1)[2](#r2)

## 2. 用一行走完：选桶 → 残差 → 编码 → ADC

查询 q=(101.1, 48)，先算到两个中心的距离：到 (100,50) 近，选定第二组。q 的残差是 (1.1, −2)。残差码本只有两项 (1.0,−2) 和 (1.2,−2)：

| 文档 | 残差 | 编码 | ADC | 原向量距离 |
|---|---:|---:|---:|---:|
| d1 | (1.4, −2) | 1 | 0.01 | 0.3 |
| d2 | (1.1, −2) | 0 | 0.01 | 0.0 |

d1 的残差 1.4 离码本项 1.2 更近，编成 1；d2 的 1.1 与 1.0、1.2 同距，按码本顺序编成 0。查询残差 (1.1,−2) 到两项码本的距离平方都是 0.01——**量化把 0.3 的差距压成了平局**，按 ID 同分规则 d1 排在前面。这是错误排名，但错误有明确来源：码本只有两项，第二维 −2 又没有任何区分能力。[1](#r1)[2](#r2)[3](#r3)

## 3. 两种错误要分开修

平局之后，多取一个候选再用原向量重排：d1 原距离 0.3，d2 是 0.0，d2 被提回来。运行记录里“候选 1”精排第一仍是 d1，“候选 2”才是 d2——**扩大候选是精排的前提**。

若正确文档所在的组根本没被访问，任何桶内重排都无效。分桶误差和量化误差是两个旋钮：前者由第 9 课的 nprobe 控制，后者由码本项数和精排预算控制。[3](#r3)[4](#r4)

以下用两维残差隔离重排效果。第 15 课再运行真正的多子空间 IVF-PQ。保留原向量能精排，也要计入内存或额外读取成本。[5](#r5)

## 4. 把三个零件装在一起

[完整教学实现](ivfpq.py)用 512 行 16 维数据训练 8 个桶。先把残差切成四块，每块学 16 个中心。查询先选桶，再按第 13 课的办法建距离表。为方便断点观察，每个子编号实际占一个字节。它的输入校验延续第 7 课契约：维度不符、探查数和候选数非法都直接拒绝。[1](#r1)[2](#r2)[6](#r6)

```sh
python3 lessons/stage02_indexes/lesson14_ivfpq/ivfpq.py
```

20 次查询，每次找 5 个答案。只查一桶并精排 5 个，找回 34 个。改成全桶找到 42 个。全桶下精排 40 个找到 93 个。最后把 512 个全交给原向量排序，找回全部 100 个。这四步分别隔离分桶、短名单和精排的影响。[6](#r6)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [7](#r7)。

```sh
python3 lessons/stage02_indexes/lesson14_ivfpq/demo.py
```

```text
查询 (101.1, 48) 最近中心 (100, 50) 残差 (1.1, -2)
残差码本 [(1.0, -2), (1.2, -2)]
d1 残差 (1.4, -2) 编码 1 ADC 0.01 原距离 0.3
d2 残差 (1.1, -2) 编码 0 ADC 0.01 原距离 0.0
ADC 同分按 ID： ['d1', 'd2'] （d1 在前，量化把两者压成平局）
候选 ['d1'] 精排第一 d1
候选 ['d1', 'd2'] 精排第一 d2
```

把码本项数改成 4（多两个位置），看平局是否消失。若扩大候选仍没用，先去看正确 ID 是否进入过扫描列表。

## 参考文献

<a id="r1"></a>[1] [faiss · IndexIVFPQ.cpp · IndexIVFPQ::encode · L85–104](https://github.com/facebookresearch/faiss/blob/189a9d4461233de798c2eb17fb6d354ceda542e6/faiss/IndexIVFPQ.cpp#L85-L104)，提交 `189a9d4461233de798c2eb17fb6d354ceda542e6`

<a id="r2"></a>[2] [faiss · IndexIVFPQ.cpp · QueryTables · L629–645](https://github.com/facebookresearch/faiss/blob/189a9d4461233de798c2eb17fb6d354ceda542e6/faiss/IndexIVFPQ.cpp#L629-L645)，提交 `189a9d4461233de798c2eb17fb6d354ceda542e6`

<a id="r3"></a>[3] [faiss · IndexIVF.cpp · IndexIVF::search · L305–344](https://github.com/facebookresearch/faiss/blob/189a9d4461233de798c2eb17fb6d354ceda542e6/faiss/IndexIVF.cpp#L305-L344)，提交 `189a9d4461233de798c2eb17fb6d354ceda542e6`

<a id="r4"></a>[4] [The Faiss Library，arXiv 2401.08281v4，Recall、Scalar quantizers、Product quantization 与 ADC](https://arxiv.org/pdf/2401.08281)（查阅于 2026-12-26）

<a id="r5"></a>[5] [Faiss Wiki，Faiss indexes，Summary of methods 与 Cell-probe methods](https://github.com/facebookresearch/faiss/wiki/Faiss-indexes)（查阅于 2026-12-26）

<a id="r6"></a>[6] [IVF-PQ 训练与查询](ivfpq.py) · [四组对照记录](pq-output.txt)。

<a id="r7"></a>[7] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
