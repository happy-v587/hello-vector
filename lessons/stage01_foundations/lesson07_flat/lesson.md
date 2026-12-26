# 第 7 课 · 从零实现一个向量检索引擎

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson06_recall/lesson.md) · [下一课](../../stage02_indexes/lesson08_kmeans/lesson.md)

## 删掉第一篇，第二篇的编号怎么办？

假设数组中第 0 行是手册 101，第 1 行是手册 205。删除前一行后，后一行可能搬到第 0 行。若把行号当作文档身份，旧链接就会指向别的内容。Faiss 的 IDMap 在添加向量后把调用者传入的 ID 存入单独的映射。[1](#r1)

### 先约定行为，再选容器

本课用字典把文档 ID 映射到不可变坐标。写入先验证维度和有限性，重复 ID 拒绝，删除不存在的项返回 False。查询逐行算距离，再按距离和 ID 取前 K。批量查询重复同一个入口，便于用手算逐条验收。这是教学接口设计。[2](#r2)[3](#r3)

### 用一个会变化的基准验收

把 101 放在原点，205 放在右侧两格。中点查询两篇同分，101 先返回。删除 101 后，两次查询都只能看见 205。另用一万行做计时，运行记录只说明这台机器这一次的表现。[1](#r1)[4](#r4)

## 动手验证

在项目根目录运行[本课代码](flat.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [5](#r5)。

```sh
python3 lessons/stage01_foundations/lesson07_flat/flat.py
```

```text
[(1.0, 101), (1.0, 205)]
[[(2.0, 205)], [(0.0, 205)]]
10001 行，10 次查询，共 7.77 ms
```

试着插入三维数据，确认异常后原有结果不变。下一课将这一万行分组，先问哪一组更值得查。

## 参考文献

<a id="r1"></a>[1] [faiss · IndexIDMap.cpp · IndexIDMapTemplate::add_with_ids · L70–84](https://github.com/facebookresearch/faiss/blob/189a9d4461233de798c2eb17fb6d354ceda542e6/faiss/IndexIDMap.cpp#L70-L84)，提交 `189a9d4461233de798c2eb17fb6d354ceda542e6`

<a id="r2"></a>[2] [faiss · IndexFlat.cpp · IndexFlat::search · L23–46](https://github.com/facebookresearch/faiss/blob/189a9d4461233de798c2eb17fb6d354ceda542e6/faiss/IndexFlat.cpp#L23-L46)，提交 `189a9d4461233de798c2eb17fb6d354ceda542e6`

<a id="r3"></a>[3] [Python，heapq，Basic Examples 与 nsmallest](https://docs.python.org/3/library/heapq.html)（查阅于 2026-12-26）

<a id="r4"></a>[4] [ANN-Benchmarks，Results 与 Reproducing](https://github.com/erikbern/ann-benchmarks)（查阅于 2026-12-26）

<a id="r5"></a>[5] 本课实验 · [flat.py](flat.py) · [运行记录](output.txt) · 复现命令见上文。
