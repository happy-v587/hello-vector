# 第 37 课 · 如何结合关键词检索和语义检索？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson36_bm25/lesson.md) · [下一课](../lesson38_rerank/lesson.md)

## 两位评委的分数能直接相加吗？

关键词检索第一名得 12 分，向量第一名余弦 0.91。直接加会把数值尺度当成了重要性。可以先统一分数方向、用验证集校准再加权，这里称为加权融合。也可以只比较名次。[1](#r1)[2](#r2)

### 让两份榜单各投一票

设关键词榜为 A、B，向量榜为 C、B。倒数排名融合 RRF 给每个出现的文档增加 1/(c+名次)，名次从 1 开始。取 c=60，A 和 C 各得 1/61，B 得 2/62。B 两次排第二，合并去重后成了第一。[1](#r1)

常数 c 越大，相邻名次的差距越小。缺席某路就没有那一路的贡献。先用稳定文档 ID 去重，若两个来源 ID 规则不同，会把同一段算成两篇。这是课程实现的约束。[1](#r1)

## 动手验证

在项目根目录运行[本课代码](fusion.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [3](#r3)。

```sh
python3 lessons/stage05_applications/lesson37_hybrid/fusion.py
```

```text
['B', 'A', 'C']
```

把 c 调为 1，观察三篇之间的分差。两路都没召回的材料不会被融合凭空补回。下一课只在候选集合内重新比较。

## 参考文献

<a id="r1"></a>[1] [Microsoft，Hybrid search scoring，How RRF ranking works](https://learn.microsoft.com/en-us/azure/search/hybrid-search-ranking)（查阅于 2026-12-26）

<a id="r2"></a>[2] [Boyd 与 Vandenberghe，Introduction to Applied Linear Algebra，§1.1、1.4、3.1–3.2、3.4、4.2](https://web.stanford.edu/~boyd/vmls/vmls.pdf)（查阅于 2026-12-26）

<a id="r3"></a>[3] 本课实验 · [fusion.py](fusion.py) · [运行记录](output.txt) · 复现命令见上文。
