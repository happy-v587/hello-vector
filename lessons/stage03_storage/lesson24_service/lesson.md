# 第 24 课 · 如何实现一个可靠的单机向量数据库？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson23_filter/lesson.md) · [下一课](../../stage04_scale/lesson25_capacity/lesson.md)

## 1. 把第 16–23 课的机制接进一个服务

前几课的机制在这一课全部落地：第 16 课的契约（校验）、第 17 课的文件格式（段）、第 18 课的发布（flush）、第 19 课的 WAL、第 20 课的重放、第 21 课的压实、第 22 课的快照读、第 23 课的版本过滤。数据流见下图：

```mermaid
flowchart LR
 P[校验] --> W[追加 WAL] --> S[fsync 同步] --> V[更新增量表] --> A[返回序号]
 C[快照与落盘段] --> L[重放 WAL] --> R[恢复查询]
 V --> F[flush 写段] --> T[截断 WAL]
 F --> K[compact 压实]
```

沿一条记录 A 的完整生命周期看“内存/WAL/快照/段/可见版本”五处状态：[1](#r1)[2](#r2)[3](#r3)

| 步骤 | 内存增量表 | WAL | 快照序号 | 段文件 | 可见版本 |
|---|---|---|---|---|---|
| 1 写入 A=(1,0) | A=(1,0) | `[1,A,(1,0)]` | 无 | 无 | A=(1,0) |
| 2 更新 A=(2,0) | A=(2,0) | `…[2,A,(2,0)]` | 无 | 无 | A=(2,0) |
| 3 插入 B、删除 B | B 的删除标记 | `…[3..4]` | 无 | 无 | 只剩 A |
| 4 异常退出后重开 | 空（从 WAL 重建） | 原样 | 无 | 无 | A=(2,0)，序号 4 |
| 5 checkpoint | 空 | 截断 | 4 | `000002-000004.seg` | A=(2,0) |
| 6 再写 10 行后 flush | 空 | 截断 | 4 | 两个段 | 11 行 |

**快照不再复制全库**：它只记录“段已覆盖到哪个序号”，数据本体在段文件里。重启恢复 = 读快照序号 → 重放段 → 重放 WAL，不是重新全扫字典。[4](#r4)[5](#r5)

## 2. 修复：两个 Service 对象不能再各写各的

审查中发现的原缺陷：同一进程开两个 Service 对象，各自有自己的锁和序号，日志里出现两条序号 1；恢复时第二条被当作“已处理”静默跳过——**一个确认过的写入凭空消失**。修复分两层：

1. **目录级排他所有权**：打开服务时对目录加排他文件锁，第二个 writer 直接拒绝打开（运行记录第二行）；显式 `close()` 释放。这保证“单写进程”承诺在进程内也成立。
2. **区分两类重复序号**：快照/段已经覆盖的旧日志（检查点后旧日志再次出现）幂等跳过；日志内部同序号不同内容的记录，报错而不是静默跳过。

回归测试覆盖：同进程双对象、关闭后重开、重复旧日志、冲突重复日志、检查点后新写入，以及压实的 tombstone 语义。[6](#r6)

## 3. 修复：查询先校验，再读视图

原实现里 `k=-1` 返回除最后一条外的结果，`k=0` 返回空，`q=[nan,0]` 返回 NaN 距离，空库时坏输入完全不被检查。现在 `search` 在读取任何视图之前统一校验：维度、有限数值、正整数 K、过滤参数。合法的大 K 返回所有可见结果。错误输入在数据为空时同样被拒绝——校验属于接口，不属于数据路径。[6](#r6)

## 4. 出错时看什么？

日志序号用来定位已重放到哪里，查询次数和返回数量帮助区分“没有请求”和“有请求但结果为空”。实验不在已有数据库上操作，临时目录只为这次故障测试存在。**未验证范围照实写**：多写进程被目录锁拒绝（未实现多写）、掉电与介质损坏无法在本机模拟，目录同步只验证了调用顺序。[7](#r7)[1](#r1)

### 在哪个位置中断？

若同步已完成、响应尚未到达，客户端看到超时，恢复后记录却可能已经存在。因此“没有收到成功”不能直接解释成“写入失败”。本例重复覆盖同一 ID 可得到相同内容，但仍会增加日志序号。[8](#r8)

## 动手验证

在项目根目录运行[本课代码](service.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [8](#r8)。

```sh
python3 lessons/stage03_storage/lesson24_service/service.py
```

```text
异常退出后恢复 4 [(2.0, 'A')]
目录已被另一个服务打开
查询次数 12 重启序号 14 可见行 11
压实前段数 2 ['000002-000004.seg', '000005-000014.seg']
压实后段数 1 ['000014-compact.seg']
再开服务一致 14 11
```

检查 service.py 的 checkpoint：先替换完整快照，再截断旧日志。交换顺序会留下什么风险窗口？下一阶段把单机容量拆成可估算的项目。

## 参考文献

<a id="r1"></a>[1] [PostgreSQL 17，§28.3 Write-Ahead Logging](https://www.postgresql.org/docs/17/wal-intro.html)（查阅于 2026-12-26）

<a id="r2"></a>[2] [PostgreSQL 17，§13.1 Introduction to MVCC](https://www.postgresql.org/docs/17/mvcc-intro.html)（查阅于 2026-12-26）

<a id="r3"></a>[3] [pgvector 0.8.0，Indexing、Filtering、Iterative Index Scans、WAL](https://raw.githubusercontent.com/pgvector/pgvector/2627c5ff775ae6d7aef0c430121ccf857842d2f2/README.md)（查阅于 2026-12-26）

<a id="r4"></a>[4] [qdrant · mod.rs · load_from_wal · L572–638](https://github.com/qdrant/qdrant/blob/7abc684361fb81d8b62cf1554d8bf4fb65a706d7/lib/collection/src/shards/local_shard/mod.rs#L572-L638)，提交 `7abc684361fb81d8b62cf1554d8bf4fb65a706d7`

<a id="r5"></a>[5] [PostgreSQL 17，§28.5 WAL Configuration，checkpoints](https://www.postgresql.org/docs/17/wal-configuration.html)（查阅于 2026-12-26）

<a id="r6"></a>[6] [本课边界测试](test_service.py) · 双 writer 与查询校验回归。

<a id="r7"></a>[7] [Linux man-pages，fsync(2)，DESCRIPTION](https://man7.org/linux/man-pages/man2/fsync.2.html)（查阅于 2026-12-26）

<a id="r8"></a>[8] 本课实验 · [service.py](service.py) · [运行记录](output.txt) · 复现命令见上文。
