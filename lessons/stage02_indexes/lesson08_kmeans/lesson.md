# 第 8 课 · 能不能先把相似的向量放在一起？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../../stage01_foundations/lesson07_flat/lesson.md) · [下一课](../lesson09_ivf/lesson.md)

## 让两位组长代表六篇文档

先把向量简化到一条数轴。六个点在 0、1、2、8、9、10。若组长先站在 0 和 8，每个点走向更近的一位，左组三点的平均位置是 1，右组是 9。让组长搬到这两个位置，再分一次，成员不变。[1](#r1)

### 为什么取平均？

只看左组。中心放在 0，平方误差和为 0+1+4=5。放在 1，变成 1+0+1=2。把每个数减去平均值，偏差之和为零。由此展开平方可得，中心偏离平均值 t 时，总误差多出“组内人数 × t²”。[1](#r1)

K-means 交替执行最近中心分配和更新平均值。初始中心影响最后分组，稳定不代表全局最优。看 Faiss 的训练循环，先用索引分配样本，再调用 compute_centroids。示例遇空组保留旧中心，并限制迭代次数。[2](#r2)[1](#r1)

### 分组后存什么？

把“文档 → 组号”反过来保存成“组号 → 文档 ID 列表”，查询先选组再取成员。这就是倒排文件索引 IVF 的入口。[3](#r3)

### 两轮之间，究竟什么变了？

| 步骤 | 左组 | 右组 |
|---|---|---|
| 给定两个初始位置 | 0 | 8 |
| 比较每个点到两个位置的距离 | 0、1、2 | 8、9、10 |
| 用平均值更新位置 | (0+1+2)/3=1 | (8+9+10)/3=9 |
| 重新分配，记录原始行号 | 0、1、2 | 3、4、5 |

前两行是数轴位置，最后一行是 ID。后面查到右组时，要回原始数组取第 3、4、5 行。若误把坐标 8、9、10 当成行号，六行的数组根本没有这些位置。[1](#r1)[4](#r4)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [4](#r4)。

```sh
python3 lessons/stage02_indexes/lesson08_kmeans/demo.py
```

```text
中心 [0, 8] 成员 ID [[0, 1, 2], [3, 4, 5]]
中心 [1.0, 9.0] 成员 ID [[0, 1, 2], [3, 4, 5]]
```

把初始中心改为 0 和 1，看第一轮与最终组别有什么不同。下一课把查询点放到两组交界处。

## 参考文献

<a id="r1"></a>[1] [Boyd 与 Vandenberghe，Introduction to Applied Linear Algebra，§1.1、1.4、3.1–3.2、3.4、4.2](https://web.stanford.edu/~boyd/vmls/vmls.pdf)（查阅于 2026-12-26）

<a id="r2"></a>[2] [faiss · Clustering.cpp · Clustering::train_encoded · L455–519](https://github.com/facebookresearch/faiss/blob/189a9d4461233de798c2eb17fb6d354ceda542e6/faiss/Clustering.cpp#L455-L519)，提交 `189a9d4461233de798c2eb17fb6d354ceda542e6`

<a id="r3"></a>[3] [Faiss Wiki，Faiss indexes，Summary of methods 与 Cell-probe methods](https://github.com/facebookresearch/faiss/wiki/Faiss-indexes)（查阅于 2026-12-26）

<a id="r4"></a>[4] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
