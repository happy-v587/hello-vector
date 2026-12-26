# 第 24 课 · 如何实现一个可靠的单机向量数据库？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson23_filter/lesson.md) · [下一课](../../stage04_scale/lesson25_capacity/lesson.md)

## 让服务在最不方便的时刻退出

把前几课的约定组合成一个单进程服务对象。写操作在锁内依次完成校验、日志追加、同步、发布快照。查询取一次快照，再按版本过滤并计算距离。只要同步失败就停止接收写入，重新打开服务检查日志。[1](#r1)[2](#r2)[3](#r3)

### 跟着手册 A 走一次

子进程先把 A 从 (1,0) 改到 (2,0)，再插入并删除 B。四次调用完成后直接退出，不运行正常关闭流程。父进程重新打开日志，应只找到 A，且距原点为 2。再做一次检查点，并发交替读写，最后重新打开验证序号。[4](#r4)[5](#r5)

### 出错时看什么？

日志序号用来定位已重放到哪里，查询次数和返回数量帮助区分“没有请求”和“有请求但结果为空”。实验不在已有数据库上操作，临时目录只为这次故障测试存在。单写进程、进程内接口和全量快照限制了规模，没验证多进程写、掉电或介质损坏。[6](#r6)[1](#r1)

### 在哪个位置中断？

```mermaid
flowchart LR
 P[校验] --> W[追加 WAL] --> S[同步完成] --> V[发布新视图] --> A[返回序号]
 C[打开快照] --> L[重放后续日志] --> R[恢复查询]
 W -. 完整记录 .-> L
```

这张图来自本课服务的读写顺序。若同步已完成、响应尚未到达，客户端看到超时，恢复后记录却可能已经存在。因此“没有收到成功”不能直接解释成“写入失败”。本例重复覆盖同一 ID 可得到相同内容，但仍会增加日志序号。[7](#r7)

[边界测试](test_service.py)还模拟三种情况：日志末尾只写了一半、检查点后的旧日志再次出现，以及第一条日志就缺号。前两种有明确恢复规则，第三种直接报错。[7](#r7)

## 动手验证

在项目根目录运行[本课代码](service.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [7](#r7)。

```sh
python3 lessons/stage03_storage/lesson24_service/service.py
```

```text
异常退出后恢复 4 [(2.0, 'A')]
查询次数 12 重启序号 14 可见行 11
```

检查 service.py 的 checkpoint：先替换完整快照，再截断旧日志。交换顺序会留下什么风险窗口？下一阶段把单机容量拆成可估算的项目。

## 参考文献

<a id="r1"></a>[1] [PostgreSQL 17，§28.3 Write-Ahead Logging](https://www.postgresql.org/docs/17/wal-intro.html)（查阅于 2026-12-26）

<a id="r2"></a>[2] [PostgreSQL 17，§13.1 Introduction to MVCC](https://www.postgresql.org/docs/17/mvcc-intro.html)（查阅于 2026-12-26）

<a id="r3"></a>[3] [pgvector 0.8.0，Indexing、Filtering、Iterative Index Scans、WAL](https://raw.githubusercontent.com/pgvector/pgvector/2627c5ff775ae6d7aef0c430121ccf857842d2f2/README.md)（查阅于 2026-12-26）

<a id="r4"></a>[4] [qdrant · mod.rs · load_from_wal · L572–638](https://github.com/qdrant/qdrant/blob/7abc684361fb81d8b62cf1554d8bf4fb65a706d7/lib/collection/src/shards/local_shard/mod.rs#L572-L638)，提交 `7abc684361fb81d8b62cf1554d8bf4fb65a706d7`

<a id="r5"></a>[5] [PostgreSQL 17，§28.5 WAL Configuration，checkpoints](https://www.postgresql.org/docs/17/wal-configuration.html)（查阅于 2026-12-26）

<a id="r6"></a>[6] [Linux man-pages，fsync(2)，DESCRIPTION](https://man7.org/linux/man-pages/man2/fsync.2.html)（查阅于 2026-12-26）

<a id="r7"></a>[7] 本课实验 · [service.py](service.py) · [运行记录](output.txt) · 复现命令见上文。
