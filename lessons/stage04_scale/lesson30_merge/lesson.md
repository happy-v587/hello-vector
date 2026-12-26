# 第 30 课 · 分布式环境下如何找到全局 Top-K？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson29_shard/lesson.md) · [下一课](../lesson31_replica/lesson.md)

## 为什么每片只交两名就够了？

A 片距离为 1、4、8，B 片为 2、3、9。要全局前二，A 的第三名 8 已被同片两名超过，所以没必要上传。把各片前二合并，再取一次前二，得到 1、2。这个推导要求分片不重复、同一可比较分数和一致的排序规则，局部近似结果不会自动变精确。[1](#r1)

### 谁等最后一片？

协调端向多个分片分发请求，再聚合回答，这叫 Scatter-Gather。Milvus 代理的 Execute 传入 searchShard，reduceResults 解码后调用 reduceSearchResult。若必须等齐，最慢一片会影响整次响应。[1](#r1)

下例显式提供模拟完成时间。B 在截止后才到，A 返回 1、4，数量仍为二，却漏了 2。应用需要区分完整、部分和失败，Elastic 的 allow_partial_search_results 就提供了相应选择——本课的返回契约是 `(结果, 未返回分片列表)`，调用方必须拿到“缺了谁”，而不是把部分结果当完整结果。[2](#r2)

### 分数方向必须先统一

A 片给距离（越小越好），B 片给相似度（越大越好），直接排序会混入两种方向。运行记录最后一行先把相似度取负变成距离，再合并。方向、量纲和同分规则不统一，合并就是碰运气。[1](#r1)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [3](#r3)。

```sh
python3 lessons/stage04_scale/lesson30_merge/demo.py
```

```text
预算 ms 40 结果和未返回分片 ([1, 2], [])
完整 结果需要告诉调用方：缺了 []
预算 ms 10 结果和未返回分片 ([1, 4], ['B'])
部分 结果需要告诉调用方：缺了 ['B']
方向统一后合并 [(-0.9, 'z'), (1, 'x')]
```

把慢片改成持有最近一条的 A，比较部分结果。若任务要求严格完整，可以失败重试或访问另一个副本。下一课讨论副本为何可能给出旧值。

## 参考文献

<a id="r1"></a>[1] [milvus · task_search.go · searchTask.Execute / reduceResults · L575–640](https://github.com/milvus-io/milvus/blob/6cdabd9002fe64941140110c26f6487246a485cb/internal/proxy/task_search.go#L575-L640)，提交 `6cdabd9002fe64941140110c26f6487246a485cb`

<a id="r2"></a>[2] [Elastic 8.17，Search API，allow_partial_search_results 和 timeout](https://www.elastic.co/guide/en/elasticsearch/reference/8.17/search-search.html)（查阅于 2026-12-26）

<a id="r3"></a>[3] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
