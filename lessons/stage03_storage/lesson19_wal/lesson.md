# 第 19 课 · 写入成功后数据库突然宕机怎么办？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson18_flush/lesson.md) · [下一课](../lesson20_replay/lesson.md)

## 用户看见“保存成功”后的下一毫秒

如果唯一一份新向量还在内存，进程退出就失去了恢复依据。预写日志 WAL 让描述变更的记录先于相应数据页持久化。同步提交可以等日志落稳再确认，不必等整个索引重建。[1](#r1)

### 一条记录怎样过关？

在这个练习里给变更排号 1、2，模拟日志位置 LSN 的先后关系。实际 PostgreSQL 的 LSN 是日志流位置。先追加两条，再 flush 语言缓冲，调用 fsync 等待系统同步，成功后一起确认。这就是分组提交节省同步次数的思路。[1](#r1)[2](#r2)[3](#r3)

文件内容同步和新建文件的目录项持久化是两个问题。Linux 的 fsync 手册单独提醒了目录同步。下面只验证调用顺序，无法模拟硬件掉电或证明磁盘一定兑现持久性。[3](#r3)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [4](#r4)。

```sh
python3 lessons/stage03_storage/lesson19_wal/demo.py
```

```text
追加 1
追加 2
同步完成，确认 1 和 2
```

把确认语句挪到同步前，在纸上标出哪段时间可能出现“已确认却丢失”。下一课从一段只有半行的日志恢复。

## 参考文献

<a id="r1"></a>[1] [PostgreSQL 17，§28.3 Write-Ahead Logging](https://www.postgresql.org/docs/17/wal-intro.html)（查阅于 2026-12-26）

<a id="r2"></a>[2] [PostgreSQL 17，§28.5 WAL Configuration，checkpoints](https://www.postgresql.org/docs/17/wal-configuration.html)（查阅于 2026-12-26）

<a id="r3"></a>[3] [Linux man-pages，fsync(2)，DESCRIPTION](https://man7.org/linux/man-pages/man2/fsync.2.html)（查阅于 2026-12-26）

<a id="r4"></a>[4] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
