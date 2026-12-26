# 第 20 课 · 数据库重启后如何恢复数据？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson19_wal/lesson.md) · [下一课](../lesson21_compaction/lesson.md)

## 恢复时从哪条日志开始？

一份完整快照已经包含前 20 次操作。重启时先恢复快照，只需重做第 21 次之后的变更。检查点记录恢复起点。这里假定快照是同一时刻的完整副本，实际数据库的检查点不一定复制整个数据库。[1](#r1)[2](#r2)

### 读一次真实代码

Qdrant 的 load_from_wal 调用 read_all，再按操作编号交给 CollectionUpdater。Segment 的 upsert_point 进入版本处理逻辑。版本可以帮助判断重复操作，但具体重放条件应以对应实现为准。[3](#r3)[4](#r4)

### 半条记录怎么办？

本例约定换行才表示一条记录结束，完整记录依次编号。遇到末尾残片停下，遇到中间缺号则报错。再次重放时跳过已包含的编号，结果不变叫幂等。这个简化格式没有处理内容损坏，不能把所有解析失败都当成安全的尾部。[3](#r3)[5](#r5)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [6](#r6)。

```sh
python3 lessons/stage03_storage/lesson20_replay/demo.py
```

```text
({'A': 'new', 'B': 'ok'}, 22)
```

把 21 改为 23，观察为什么不能偷偷跳过。下一课让同一个 ID 先更新再删除。

## 参考文献

<a id="r1"></a>[1] [PostgreSQL 17，§28.5 WAL Configuration，checkpoints](https://www.postgresql.org/docs/17/wal-configuration.html)（查阅于 2026-12-26）

<a id="r2"></a>[2] [PostgreSQL 17，§28.3 Write-Ahead Logging](https://www.postgresql.org/docs/17/wal-intro.html)（查阅于 2026-12-26）

<a id="r3"></a>[3] [qdrant · mod.rs · load_from_wal · L572–638](https://github.com/qdrant/qdrant/blob/7abc684361fb81d8b62cf1554d8bf4fb65a706d7/lib/collection/src/shards/local_shard/mod.rs#L572-L638)，提交 `7abc684361fb81d8b62cf1554d8bf4fb65a706d7`

<a id="r4"></a>[4] [qdrant · entry.rs · search_batch / upsert_point · L54–119](https://github.com/qdrant/qdrant/blob/7abc684361fb81d8b62cf1554d8bf4fb65a706d7/lib/segment/src/segment/entry.rs#L54-L119)，提交 `7abc684361fb81d8b62cf1554d8bf4fb65a706d7`

<a id="r5"></a>[5] [Google LevelDB，Table Format，BlockHandle 与 Footer](https://raw.githubusercontent.com/google/leveldb/29465588d3dfdc80fba5e198037582b8fdb5dd60/doc/table_format.md)（查阅于 2026-12-26）

<a id="r6"></a>[6] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
