# 第 23 课 · 如何同时支持向量搜索和条件过滤？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson22_snapshot/lesson.md) · [下一课](../lesson24_service/lesson.md)

## 明明有两篇 8.0 手册，怎么只返回一篇？

按距离排列的版本依次是 5.7、8.0、5.7、8.0。先取前二再过滤，只剩第二篇。若目标是“符合版本的前二”，第四篇也该返回。pgvector 0.8.0 文档指出近似索引扫描后的过滤可能返回不足，并提供可继续扫描的选项。[1](#r1)

### 先筛选还是先找近邻？

给每个版本建一组允许的行号，这就是一种元数据索引。四个开关按行排列，8.0 对应 0101，称为位图。先筛允许集合再全扫能得到本例精确答案。若先取候选再过滤，则需要扩大候选或继续扫描。[1](#r1)

选择性在这里指满足条件的比例。全表一半符合，不能保证最近两篇也恰好一半。过滤式近似搜索还要区分“允许经过的图节点”和“允许返回的记录”。本例只比较结果语义，不实现图遍历。[1](#r1)[2](#r2)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [3](#r3)。

```sh
python3 lessons/stage03_storage/lesson23_filter/demo.py
```

```text
位图 0101
先取再筛 [1]
先筛再取 [1, 3]
```

把符合条件的文档都移到末尾，再试固定扩大两倍。下一课把过滤、版本和日志放到同一个可调用接口中。

## 参考文献

<a id="r1"></a>[1] [pgvector 0.8.0，Indexing、Filtering、Iterative Index Scans、WAL](https://raw.githubusercontent.com/pgvector/pgvector/2627c5ff775ae6d7aef0c430121ccf857842d2f2/README.md)（查阅于 2026-12-26）

<a id="r2"></a>[2] [qdrant · entry.rs · search_batch / upsert_point · L54–119](https://github.com/qdrant/qdrant/blob/7abc684361fb81d8b62cf1554d8bf4fb65a706d7/lib/segment/src/segment/entry.rs#L54-L119)，提交 `7abc684361fb81d8b62cf1554d8bf4fb65a706d7`

<a id="r3"></a>[3] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
