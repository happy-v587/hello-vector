# 第 29 课 · 海量向量如何分配到多台机器？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson28_diskann/lesson.md) · [下一课](../lesson30_merge/lesson.md)

## 先确定一条记录归谁

把 12 篇手册分到三个分片。按 ID 取模，编号 7 去 1 号片，点查容易定位。按连续范围切，0–3 在第一片，连续版本的批量读取可能更集中。分片键决定路由，路由决定哪些机器必须参与一次查询。[1](#r1)[2](#r2)

### 数量平均，负载就平均吗？

若最热门的租户占九成请求，按租户路由虽然减少跨片访问，却可能把负载集中到一台机器。还要分别统计每片数据量、请求量和尾延迟。无路由条件的全局相似查询不能仅靠主键推测最近向量在哪。[2](#r2)[1](#r1)

### 扩容会搬走多少记录？

下面比较简单取模从三片变四片时归属的变化。真实再均衡还要考虑搬迁期间的新写入和路由切换。这里是取模示例，不能把迁移比例套在任一产品上。[1](#r1)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [3](#r3)。

```sh
python3 lessons/stage04_scale/lesson29_shard/demo.py
```

```text
取模 Counter({0: 4, 1: 4, 2: 4})
范围 Counter({0: 4, 1: 4, 2: 4})
三片变四片，迁移 ID [3, 4, 5, 6, 7, 8, 9, 10, 11]
同一租户 Counter({1: 12})
```

把路由键换成所有文档相同的租户号。下一课假设三片都需要参与，看看结果怎么收回来。

## 参考文献

<a id="r1"></a>[1] [Qdrant，Distributed Deployment，Sharding、Replication 与 Consistency](https://qdrant.tech/documentation/distributed_deployment/)（查阅于 2026-12-26）

<a id="r2"></a>[2] [Elastic 8.17，Search shard routing，Routing](https://www.elastic.co/guide/en/elasticsearch/reference/8.17/search-shard-routing.html)（查阅于 2026-12-26）

<a id="r3"></a>[3] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
