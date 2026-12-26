# 第 31 课 · 某台机器宕机后如何继续提供服务？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson30_merge/lesson.md) · [下一课](../lesson32_disaggregation/lesson.md)

## 三份手册，为什么还能读到旧版本？

A、B、C 三个副本初始都在版本 7。主节点 A 写入 8，B 已复制，C 还在 7。若收到两份确认就回复成功，随后只读 C 仍能看到旧值。可用副本数和读到哪个版本是两个问题。[1](#r1)

### 多数派能保证什么？

三份中任取两份，两个这样的集合至少重合一个成员，因为 2+2>3。这是法定人数 Quorum 的集合直觉。只有交集还不够，需要版本判定、提交规则和故障处理，不能凭一次多数应答就推导出线性一致性。[2](#r2)

Raft 通过任期、选主、日志复制和提交规则管理复制状态机。Qdrant 部署文档明确说明用 Raft 维护集群拓扑和集合结构。不能由此推断每条向量变更都走同一条共识日志。[2](#r2)[1](#r1)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [3](#r3)。

```sh
python3 lessons/stage04_scale/lesson31_replica/demo.py
```

```text
最小交集 1
读 C 7 A 下线后剩余 {'B': 8, 'C': 7}
```

假设 A 下线，B 和 C 中谁更新？本例只展示版本差异，没有运行选主协议。下一课考虑把数据放在共享存储后，查询节点如何恢复。

## 参考文献

<a id="r1"></a>[1] [Qdrant，Distributed Deployment，Sharding、Replication 与 Consistency](https://qdrant.tech/documentation/distributed_deployment/)（查阅于 2026-12-26）

<a id="r2"></a>[2] [Ongaro 与 Ousterhout，In Search of an Understandable Consensus Algorithm，§5.2–5.4](https://raft.github.io/raft.pdf)（查阅于 2026-12-26）

<a id="r3"></a>[3] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
