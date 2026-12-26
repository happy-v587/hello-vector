# 第 5 课 · 为什么传统数据库索引难以解决向量检索问题？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson04_topk/lesson.md) · [下一课](../lesson06_recall/lesson.md)

## 为什么不能先按第一个坐标排序？

订单号在 100 到 120 之间时，有序索引能定位一段连续范围。把向量也按第一列排好，查询 (0,0) 时，(0,100) 在第一列完全相同，却比 (1,0) 远得多。普通 B+ 树的单键范围顺序没有直接给出二维距离顺序。[1](#r1)[2](#r2)

### 什么时候可以放心跳过一半？

在纸上画竖线 x=5，所有右边的点都满足 x≥5。查询点在 x=1，离右半边至少 4 格。若左边已经找到距离 2 的点，右边不可能赢。跳过这个区域叫剪枝。KD 树反复沿坐标轴分割空间，查询时用区域的距离下界做这件事。[3](#r3)

若查询点移到 x=4.9，下界只剩 0.1。即使右边最后没有更好的点，也必须检查。维度增加时，这样的排除条件可能越来越难满足，树的访问成本可能逼近全扫。常说的维度灾难在这里体现为剪枝失效，实际还取决于数据分布。[3](#r3)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [4](#r4)。

```sh
python3 lessons/stage01_foundations/lesson05_trees/demo.py
```

```text
查询 1 下界 4 可剪枝 True
查询 4.9 下界 0.1 可剪枝 False
```

把已有最好距离改成 4。下界恰好为 4 时，若同分还要比较 ID，就不能轻易跳过。下一课问一个不同的问题：能否接受偶尔判断错？

## 参考文献

<a id="r1"></a>[1] [PostgreSQL 17，§11.2.1 B-Tree](https://www.postgresql.org/docs/17/indexes-types.html)（查阅于 2026-12-26）

<a id="r2"></a>[2] [Boyd 与 Vandenberghe，Introduction to Applied Linear Algebra，§1.1、1.4、3.1–3.2、3.4、4.2](https://web.stanford.edu/~boyd/vmls/vmls.pdf)（查阅于 2026-12-26）

<a id="r3"></a>[3] [scikit-learn，Nearest Neighbors，Nearest Neighbor Algorithms / KD Tree](https://scikit-learn.org/stable/modules/neighbors.html)（查阅于 2026-12-26）

<a id="r4"></a>[4] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
