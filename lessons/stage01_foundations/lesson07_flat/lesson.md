# 第 7 课 · 从零实现一个向量检索引擎

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson06_recall/lesson.md) · [下一课](../../stage02_indexes/lesson08_kmeans/lesson.md)

## 1. 删掉第一篇，第二篇的编号怎么办？

假设数组中第 0 行是手册 101，第 1 行是手册 205。删除前一行后，后一行可能搬到第 0 行。若把行号当作文档身份，旧链接就会指向别的内容。所以先定契约：**身份与存放位置分开**。Faiss 的 IDMap 在添加向量后把调用者传入的 ID 存入单独的映射，本课同样用字典把文档 ID 映射到坐标。[1](#r1)

这一课把前六课的零件按“身份 → 校验 → 插入 → 计算 → 选 K → 删除 → 批量”的顺序组装成第一个检索器。每一步先给代码，再给这一步之后的数据状态。

## 2. 身份：ID 与坐标分开存

```python
db = VectorDB(dimension=2)
db.insert(101, (0, 0))   # 手册 101 放在原点
db.insert(205, (2, 0))   # 手册 205 在右侧两格
```

| 步骤 | 字典内容 | 说明 |
|---|---|---|
| insert 101 | `{101: (0, 0)}` | ID 是键，坐标是值 |
| insert 205 | `{101: (0, 0), 205: (2, 0)}` | 行号变了 ID 也不变 |

## 3. 校验：坏输入要在入口拒绝

第 4 课用堆排序，第 3 课用距离函数——它们的报错时机和方式都不可控。本课在插入前统一校验：维度必须一致、数值必须有限；重复 ID 拒绝；删除不存在的 ID 返回 False 而不是报错。约定来自第 4 课的“同分按 ID 排序”：结果要可复现，输入先要合法。[2](#r2)[3](#r3)

```python
db.insert(102, (1, 2, 3))   # 三维向量 → ValueError，原有数据不变
db.insert(101, (5, 0))      # 重复 ID → KeyError
db.delete(999)              # → False
```

## 4. 计算与选 K：复用第 3、4 课的零件

查询时把每个坐标与查询点算欧氏距离，再用第 4 课的有界堆取前 K。距离与 ID 组成元组排序，同分按较小 ID 优先：

```python
db.search((1, 0))   # [(1.0, 101), (1.0, 205)]  中点，两篇同分，101 先
```

批量查询**重复调用同一个入口**，不另写一条路径——这样逐条手算验收过的 search 就是批量接口验收过的 search。这也是后面所有索引共用的输入契约：`search` 返回 (距离, ID) 列表，距离升序。

## 5. 删除：身份和坐标一起消失

```python
db.delete(101)          # → True
db.batch([(0, 0), (2, 0)])
# [[(2.0, 205)], [(0.0, 205)]]   两次查询都只能看见 205
```

## 6. 用一个会变化的基准验收

一万行两维数据、10 次查询，计时只说明这台机器这一次的表现。[4](#r4) 更重要的验收是“精确答案”：Flat 全扫是第 6 课 Recall 定义的判卷标准，第 8–15 课的每种近似索引都要和它对照。

为了把这份答案交给第二阶段复用，课程保存了一份固定数据与精确答案：[共享数据与答案](../../stage02_indexes/dataset.py)（4096×32、200 问、Top-10，种子固定）。第二阶段结束时的[统一引擎](../../stage02_indexes/engine.py)实现同样的 `insert/delete/search/batch` 契约，再加 `create_index` 在 Flat、IVF、HNSW、IVF-PQ 之间切换——切换的验收就是“同一批数据与查询，区别只来自算法与参数”。[5](#r5)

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

试着插入三维数据，确认异常后原有结果不变。再把 top_k 改成 0 和负数，确认都在入口拒绝。下一课将一万行分组，先问哪一组更值得查。

## 参考文献

<a id="r1"></a>[1] [faiss · IndexIDMap.cpp · IndexIDMapTemplate::add_with_ids · L70–84](https://github.com/facebookresearch/faiss/blob/189a9d4461233de798c2eb17fb6d354ceda542e6/faiss/IndexIDMap.cpp#L70-L84)，提交 `189a9d4461233de798c2eb17fb6d354ceda542e6`

<a id="r2"></a>[2] [faiss · IndexFlat.cpp · IndexFlat::search · L23–46](https://github.com/facebookresearch/faiss/blob/189a9d4461233de798c2eb17fb6d354ceda542e6/faiss/IndexFlat.cpp#L23-L46)，提交 `189a9d4461233de798c2eb17fb6d354ceda542e6`

<a id="r3"></a>[3] [Python，heapq，Basic Examples 与 nsmallest](https://docs.python.org/3/library/heapq.html)（查阅于 2026-12-26）

<a id="r4"></a>[4] [ANN-Benchmarks，Results 与 Reproducing](https://github.com/erikbern/ann-benchmarks)（查阅于 2026-12-26）

<a id="r5"></a>[5] 本课实验 · [flat.py](flat.py) · [运行记录](output.txt) · 共享数据 [dataset.py](../../stage02_indexes/dataset.py) · 统一引擎 [engine.py](../../stage02_indexes/engine.py) · 复现命令见上文。
