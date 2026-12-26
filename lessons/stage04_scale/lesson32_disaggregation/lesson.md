# 第 32 课 · 如何实现存储与计算独立扩缩容？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson31_replica/lesson.md) · [下一课](../lesson33_products/lesson.md)

## 加一台查询机，它怎么知道去哪找数据？

若每份索引都只在建它的机器上，新机器需要先获得文件。存算分离的一种办法是把大文件放进共享对象存储，元数据记录哪些文件构成当前版本。计算节点按需装载。Milvus 2.5 架构文档把接入、协调、工作节点和存储分层，并列出对象存储与元数据存储。[1](#r1)[2](#r2)

### 一条可演练的发布流程

本课设计中，构建任务先写索引 v2，校验后再发布清单。新查询节点加载清单指向的文件并预热，准备就绪才加入路由。老读者继续使用 v1，直到引用释放。这个顺序是课程设计，不能当成特定产品逐行实现。[2](#r2)[3](#r3)

### 为什么扩容后还会慢？

假设单节点要拉取 8 GB，共享链路总带宽为 2 GB/s。若两个冷节点各自完整下载，仅传输就需至少 8 秒。扩容查询 CPU 不会自动提高共享带宽。[1](#r1)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [4](#r4)。

```sh
python3 lessons/stage04_scale/lesson32_disaggregation/demo.py
```

```text
旧读者 ['A'] 新读者 ['A', 'B']
1 冷节点，理想传输下限 4.0 秒
2 冷节点，理想传输下限 8.0 秒
4 冷节点，理想传输下限 16.0 秒
```

把副本数从 2 改为 4，估算同时冷启动的最低传输时间。下一课把这套职责分工带回真实代码。

## 参考文献

<a id="r1"></a>[1] [Milvus 2.5，Architecture Overview，四层架构](https://milvus.io/docs/v2.5.x/architecture_overview.md)（查阅于 2026-12-26）

<a id="r2"></a>[2] [Milvus 2.5，Main Components，Third-party dependencies](https://milvus.io/docs/v2.5.x/main_components.md)（查阅于 2026-12-26）

<a id="r3"></a>[3] [PostgreSQL 17，§13.1 Introduction to MVCC](https://www.postgresql.org/docs/17/mvcc-intro.html)（查阅于 2026-12-26）

<a id="r4"></a>[4] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
