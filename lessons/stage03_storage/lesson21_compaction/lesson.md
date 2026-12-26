# 第 21 课 · 如何更新和删除已经建立索引的向量？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson20_replay/lesson.md) · [下一课](../lesson22_snapshot/lesson.md)

## 1. 删掉新版本，旧版本为什么复活了？

旧段里 A 距查询 1 格，新段里 A 已更新到 9 格。若先按距离排序去重，就会留下过时的 1。正确的第一步是按 ID 找可见的最新版本，再算排名。**Upsert** 表示有则更新、无则插入。可见版本选择只改变“读者看到谁”，不碰任何文件。[1](#r1)[2](#r2)

运行记录前三行就是可见版本选择：三条记录时 A 的最新版本是 9；加上删除标记后 A 从可见集合消失。

## 2. 删除也要留下一条记录

只删新段里的 A，旧段的 A 还在。写入一个更高版本的**删除标记（Tombstone）**，才能让查询知道此前版本全部失效。LevelDB 的有序表保留删除标记正是为了遮住旧值。[3](#r3)

## 3. 空间什么时候还回来？

合并段叫 **Compaction**。完整覆盖旧版本、确认没有旧读者需要后，才可以丢弃被覆盖记录和相应标记。向量段压实还可能需要重建索引。[3](#r3)[4](#r4)

这一课的演示把“可见版本选择”和“实际压实”分成两步做，并数清记录条数：

| 操作 | 结果 |
|---|---|
| 全量压实前 | 3 个段、4 条记录 |
| 全量压实后 | 1 个段、1 条记录（A 的删除标记已覆盖全部旧版本，丢弃） |
| 只合并 seg1+seg2 | A 的新旧版本都在，seg3 的删除标记不能动 |

**只合并一部分时，必须考虑未参与合并的旧段**：seg3 里的删除标记还要遮住 seg1/seg2 里的旧 A，把它丢掉旧值就复活。第 24 课服务的 `compact()` 是全量合并，所以可以安全丢弃最新版本为删除标记的键；教学演示保留部分合并的对照，就是为了让人看到这个差别。[3](#r3)[5](#r5)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [5](#r5)。

```sh
python3 lessons/stage03_storage/lesson21_compaction/demo.py
```

```text
三条记录时可见 {'A': 9, 'B': 3}
加上删除标记后可见 {'B': 3}
全量压实前 ['seg1', 'seg2', 'seg3'] 4 条记录
全量压实后 [('B', 2, 3)] A 的删除标记已覆盖全部旧版本，可丢弃
只合并 seg1+seg2 [('A', 3, 9), ('B', 2, 3)]
部分合并不碰 seg3 的删除标记：它仍要遮住 seg1/seg2 里的旧 A，不能丢
```

把最后一条删除记录拿掉，A 应是距离 9。再只删除新段中 A 的记录，观察旧值复现。下一课给仍在读取旧版本的人保留视图。

## 参考文献

<a id="r1"></a>[1] [qdrant · entry.rs · search_batch / upsert_point · L54–119](https://github.com/qdrant/qdrant/blob/7abc684361fb81d8b62cf1554d8bf4fb65a706d7/lib/segment/src/segment/entry.rs#L54-L119)，提交 `7abc684361fb81d8b62cf1554d8bf4fb65a706d7`

<a id="r2"></a>[2] [Qdrant，Storage，Segments 与 Versioning](https://qdrant.tech/documentation/manage-data/storage/)（查阅于 2026-12-26）

<a id="r3"></a>[3] [Google LevelDB，Implementation，Log files、Sorted tables 与 Compactions](https://raw.githubusercontent.com/google/leveldb/29465588d3dfdc80fba5e198037582b8fdb5dd60/doc/impl.md)（查阅于 2026-12-26）

<a id="r4"></a>[4] [Qdrant，Optimizer，Vacuum 与 Merge Optimizer](https://qdrant.tech/documentation/operations/optimizer/)（查阅于 2026-12-26）

<a id="r5"></a>[5] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
