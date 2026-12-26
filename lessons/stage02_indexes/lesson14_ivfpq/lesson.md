# 第 14 课 · 如何同时减少计算量和内存占用？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson13_pq/lesson.md) · [下一课](../lesson15_benchmark/lesson.md)

## 已经知道是哪一组，还要存绝对位置吗？

把一维中心放在 100，文档 101.4 和 101.1 相对中心只偏了 1.4 和 1.1。这个差叫残差。Faiss 的 IndexIVFPQ::encode 在 by_residual 开启时先算残差，再交给 PQ 编码。用平方距离查第 j 组时，查询也要减去对应中心。[1](#r1)[2](#r2)

### 两种错误要分开修

查询 101.1。把残差都舍入为 1，两篇近似距离相同，按 ID 可能把 101.4 排在前面。多取一个候选再用原值算，能把 101.1 提回来。若正确文档所在的组根本没被访问，任何桶内重排都无效。[3](#r3)[4](#r4)

以下用一维舍入隔离重排效果。第 15 课再运行真正的多子空间 IVF-PQ。保留原向量能精排，也要计入内存或额外读取成本。[5](#r5)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [6](#r6)。

```sh
python3 lessons/stage02_indexes/lesson14_ivfpq/demo.py
```

```text
候选 [0] 精排第一 0
候选 [0, 1] 精排第一 1
```

把候选数设为 1，对比前两步的 ID。若扩大候选仍没用，先去看正确 ID 是否进入过扫描列表。

## 把三个零件装在一起

[完整教学实现](ivfpq.py)用 512 行 16 维数据训练 8 个桶。先把残差切成四块，每块学 16 个中心。查询先选桶，再按第 13 课的办法建距离表。为方便断点观察，每个子编号实际占一个字节。[1](#r1)[2](#r2)[7](#r7)

```sh
python3 lessons/stage02_indexes/lesson14_ivfpq/ivfpq.py
```

20 次查询，每次找 5 个答案。只查一桶并精排 5 个，找回 34 个。改成全桶找到 42 个。全桶下精排 40 个找到 93 个。最后把 512 个全交给原向量排序，找回全部 100 个。这四步分别隔离分桶、短名单和精排的影响。[7](#r7)

## 参考文献

<a id="r1"></a>[1] [faiss · IndexIVFPQ.cpp · IndexIVFPQ::encode · L85–104](https://github.com/facebookresearch/faiss/blob/189a9d4461233de798c2eb17fb6d354ceda542e6/faiss/IndexIVFPQ.cpp#L85-L104)，提交 `189a9d4461233de798c2eb17fb6d354ceda542e6`

<a id="r2"></a>[2] [faiss · IndexIVFPQ.cpp · QueryTables · L629–645](https://github.com/facebookresearch/faiss/blob/189a9d4461233de798c2eb17fb6d354ceda542e6/faiss/IndexIVFPQ.cpp#L629-L645)，提交 `189a9d4461233de798c2eb17fb6d354ceda542e6`

<a id="r3"></a>[3] [faiss · IndexIVF.cpp · IndexIVF::search · L305–344](https://github.com/facebookresearch/faiss/blob/189a9d4461233de798c2eb17fb6d354ceda542e6/faiss/IndexIVF.cpp#L305-L344)，提交 `189a9d4461233de798c2eb17fb6d354ceda542e6`

<a id="r4"></a>[4] [The Faiss Library，arXiv 2401.08281v4，Recall、Scalar quantizers、Product quantization 与 ADC](https://arxiv.org/pdf/2401.08281)（查阅于 2026-12-26）

<a id="r5"></a>[5] [Faiss Wiki，Faiss indexes，Summary of methods 与 Cell-probe methods](https://github.com/facebookresearch/faiss/wiki/Faiss-indexes)（查阅于 2026-12-26）

<a id="r6"></a>[6] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。

<a id="r7"></a>[7] [IVF-PQ 训练与查询](ivfpq.py) · [四组对照记录](pq-output.txt)。
