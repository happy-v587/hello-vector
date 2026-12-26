# 第 4 课 · 如何找到最相似的十篇文章？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson03_distance/lesson.md) · [下一课](../lesson05_trees/lesson.md)

## 只有两把椅子的排行榜

先找两篇。四篇文章与问题的距离依次为 7、2、5、1。前两篇先坐下，5 比在座最远的 7 更近，换掉 7。最后 1 换掉 5。你始终只需要知道在座谁最远。[1](#r1)

### 看了多少篇，留下多少篇

找最近的 K 个点叫 K 近邻查询。把所有向量逐个打分是 Flat 精确扫描。Faiss 的 IndexFlat::search 在平方欧氏分支把查询、底库地址、维度和总行数传给 knn_L2sqr。省略平方根仍保持非负距离的顺序。[2](#r2)[3](#r3)[4](#r4)

若把所有元素放入堆再逐个弹出，可以做堆排序。这里只保留 K 个位置，用最大堆让当前最差者在顶端。Python 小根堆可用负距离实现相同效果。看完第 i 篇时，若它不优于堆顶，已经有 K 篇不比它差，因此可以丢弃它。[1](#r1)

下面用 (距离, ID) 定义同分顺序，负号需要同时作用在两个字段。结果与完整排序逐项比较。[1](#r1)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [5](#r5)。

```sh
python3 lessons/stage01_foundations/lesson04_topk/demo.py
```

```text
距离和 ID [(1, 3), (2, 1)]
距离和 ID [(2, 0), (2, 1)]
```

把 k 改成 10，只有四条时应返回全部。再加入同分记录，检查较小 ID 是否保留。少存了中间结果，但每条距离仍要计算。下一课试着跳过整片数据。

## 参考文献

<a id="r1"></a>[1] [Python，heapq，Basic Examples 与 nsmallest](https://docs.python.org/3/library/heapq.html)（查阅于 2026-12-26）

<a id="r2"></a>[2] [scikit-learn，Nearest Neighbors，Nearest Neighbor Algorithms / KD Tree](https://scikit-learn.org/stable/modules/neighbors.html)（查阅于 2026-12-26）

<a id="r3"></a>[3] [faiss · IndexFlat.cpp · IndexFlat::search · L23–46](https://github.com/facebookresearch/faiss/blob/189a9d4461233de798c2eb17fb6d354ceda542e6/faiss/IndexFlat.cpp#L23-L46)，提交 `189a9d4461233de798c2eb17fb6d354ceda542e6`

<a id="r4"></a>[4] [Boyd 与 Vandenberghe，Introduction to Applied Linear Algebra，§1.1、1.4、3.1–3.2、3.4、4.2](https://web.stanford.edu/~boyd/vmls/vmls.pdf)（查阅于 2026-12-26）

<a id="r5"></a>[5] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
