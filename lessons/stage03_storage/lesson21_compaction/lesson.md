# 第 21 课 · 如何更新和删除已经建立索引的向量？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson20_replay/lesson.md) · [下一课](../lesson22_snapshot/lesson.md)

## 删掉新版本，旧版本为什么复活了？

旧段里 A 距查询 1 格，新段里 A 已更新到 9 格。若先按距离排序去重，就会留下过时的 1。正确的第一步是按 ID 找可见的最新版本，再算排名。Upsert 表示有则更新、无则插入。[1](#r1)[2](#r2)

### 删除也要留下一条记录

只删新段里的 A，旧段的 A 还在。写入一个更高版本的删除标记（Tombstone），才能让查询知道此前版本全部失效。LevelDB 的有序表保留删除标记正是为了遮住旧值。[3](#r3)

### 空间什么时候还回来？

合并段叫 Compaction。完整覆盖旧版本、确认没有旧读者需要后，才可以丢弃被覆盖记录和相应标记。向量段压实还可能需要重建索引。只合并一部分时，必须考虑未参与合并的旧段。[3](#r3)[4](#r4)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [5](#r5)。

```sh
python3 lessons/stage03_storage/lesson21_compaction/demo.py
```

```text
2 {'A': 1, 'B': 3}
3 {'A': 9, 'B': 3}
4 {'B': 3}
```

把最后一条删除记录拿掉，A 应是距离 9。再只删除新段中 A 的记录，观察旧值复现。下一课给仍在读取旧版本的人保留视图。

## 参考文献

<a id="r1"></a>[1] [qdrant · entry.rs · search_batch / upsert_point · L54–119](https://github.com/qdrant/qdrant/blob/7abc684361fb81d8b62cf1554d8bf4fb65a706d7/lib/segment/src/segment/entry.rs#L54-L119)，提交 `7abc684361fb81d8b62cf1554d8bf4fb65a706d7`

<a id="r2"></a>[2] [Qdrant，Storage，Segments 与 Versioning](https://qdrant.tech/documentation/manage-data/storage/)（查阅于 2026-12-26）

<a id="r3"></a>[3] [Google LevelDB，Implementation，Log files、Sorted tables 与 Compactions](https://raw.githubusercontent.com/google/leveldb/29465588d3dfdc80fba5e198037582b8fdb5dd60/doc/impl.md)（查阅于 2026-12-26）

<a id="r4"></a>[4] [Qdrant，Optimizer，Vacuum 与 Merge Optimizer](https://qdrant.tech/documentation/operations/optimizer/)（查阅于 2026-12-26）

<a id="r5"></a>[5] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
