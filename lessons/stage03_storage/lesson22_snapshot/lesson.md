# 第 22 课 · 多个请求同时读写如何保证正确性？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson21_compaction/lesson.md) · [下一课](../lesson23_filter/lesson.md)

## 一次查询能不能看到两个时刻？

读者先取 A，再取 B。中途写者把两篇的版本同时从 1 换成 2。读者若看到 A1 和 B2，就拼出了从未发布过的组合。PostgreSQL 的多版本并发控制 MVCC 让语句按快照判断哪些版本可见。[1](#r1)

### 锁要拿到什么时候？

一种方案是读写锁，读者在整个扫描期间阻止修改。另一种教学方案是写者复制一份只含不可变值的字典，在短锁内替换引用。读者也在同一把锁下取引用，此后继续使用自己的视图。这里用引用寿命保留旧字典，真实磁盘段还需要回收协议。[1](#r1)[2](#r2)

本例用两个事件控制先后顺序。读者拿到旧引用后才允许发布，发布完成后读者再读取。这样不用碰运气等线程交错。它只模拟快照可见性，没有事务冲突检测。[1](#r1)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [3](#r3)。

```sh
python3 lessons/stage03_storage/lesson22_snapshot/demo.py
```

```text
旧读者 {'A': 1, 'B': 1}
新读者 {'A': 2, 'B': 2}
```

试把重新赋值换成原地 update，旧读者还能看到两个 1 吗？下一课在同一快照内加入版本过滤。

## 参考文献

<a id="r1"></a>[1] [PostgreSQL 17，§13.1 Introduction to MVCC](https://www.postgresql.org/docs/17/mvcc-intro.html)（查阅于 2026-12-26）

<a id="r2"></a>[2] [pgvector · hnswscan.c · hnswgettuple · L179–226](https://github.com/pgvector/pgvector/blob/2627c5ff775ae6d7aef0c430121ccf857842d2f2/src/hnswscan.c#L179-L226)，提交 `2627c5ff775ae6d7aef0c430121ccf857842d2f2`

<a id="r3"></a>[3] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
