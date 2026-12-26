# 第 18 课 · 新写入的数据如何立即被搜索到？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson17_segment/lesson.md) · [下一课](../lesson19_wal/lesson.md)

## 后台还在建索引，新文档在哪？

上午的段已经封存，下午插入了更近的手册 C。如果查询只访问上午的索引，就会漏掉 C。LevelDB 把近期写入同时保存在内存表中，读取也要查它。把这个想法移到向量场景，新数据先全扫，旧段可使用已完成的索引。[1](#r1)[2](#r2)

### 刷出期间最容易丢哪一段？

先把内存表冻结，让新写入进入另一张表。冻结表仍参与查询。后台把冻结内容写成段（Flush），构建索引，发布新段后才能撤下旧视图。这个设计保证在切换时至少还有一份可读入口。[1](#r1)[3](#r3)

每段取前 K，再合并。假设 ID 互不重复、距离和同分规则统一，段内第 K+1 名之前已有 K 个更好的结果，所以它不可能进入全局前 K。有更新时要先处理版本，第 21 课会给反例。[4](#r4)

### 发布瞬间如何交接？

| 查询时刻 | 已封存段 | 正在刷出的表 | 可写表 | 最近两篇 |
|---|---|---|---|---|
| 冻结前 | A、B | 空 | C | C、A |
| 后台构建中 | A、B | C | D | C、A |
| 发布后 | A、B 和 C | 空 | D | C、A |

试着只看第二行的首尾两份存储，结果会变成 A、D。这个反例说明为什么“把内存写入磁盘”还要规定谁接手查询。[5](#r5)

### 从状态表演示到真实发布

本课的冻结表演示只保证查询可见。第 24 课的服务把这个机制接进真实链路：`flush()` 把增量表写成不可变段文件（原子改名 + fsync 目录）再截断 WAL，段立即可被查询读到——本课的“发布”在那里成为可调用、可重启验证的组件。两处代码互补：这里看时间线，那里看文件。

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [5](#r5)。

```sh
python3 lessons/stage03_storage/lesson18_flush/demo.py
```

```text
冻结前 [(1, 'C'), (2, 'A')]
构建中 [(1, 'C'), (2, 'A')]
发布后 [(1, 'C'), (2, 'A')]
```

删去第二步的 frozen，观察 C 是在哪个时间点消失的。这个模拟只保证查询可见，下一课解决进程退出后内存丢失的问题。

## 参考文献

<a id="r1"></a>[1] [Google LevelDB，Implementation，Log files、Sorted tables 与 Compactions](https://raw.githubusercontent.com/google/leveldb/29465588d3dfdc80fba5e198037582b8fdb5dd60/doc/impl.md)（查阅于 2026-12-26）

<a id="r2"></a>[2] [Qdrant，Storage，Segments 与 Versioning](https://qdrant.tech/documentation/manage-data/storage/)（查阅于 2026-12-26）

<a id="r3"></a>[3] [Qdrant，Optimizer，Vacuum 与 Merge Optimizer](https://qdrant.tech/documentation/operations/optimizer/)（查阅于 2026-12-26）

<a id="r4"></a>[4] [milvus · task_search.go · searchTask.Execute / reduceResults · L575–640](https://github.com/milvus-io/milvus/blob/6cdabd9002fe64941140110c26f6487246a485cb/internal/proxy/task_search.go#L575-L640)，提交 `6cdabd9002fe64941140110c26f6487246a485cb`

<a id="r5"></a>[5] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
