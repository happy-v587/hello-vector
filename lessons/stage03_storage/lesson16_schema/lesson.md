# 第 16 课 · Faiss 距离一个真正的数据库还差什么？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../../stage02_indexes/lesson15_benchmark/lesson.md) · [下一课](../lesson17_segment/lesson.md)

## 1. 找到了第 7 行，然后呢？

客服要的是 MySQL 8.0 的手册标题，索引给的是第 7 行和一个距离。第 7 行属于哪个租户？重启后还能用这个 ID 吗？Faiss 的 IDMap 能保存外部编号，但这段代码没有定义整个业务记录何时可见、怎样恢复。[1](#r1)

## 2. 先写一份数据契约

把相同用途的记录放在一个**集合（Collection）**。规定主键唯一、向量两维、版本字段为字符串，这组约束称为 **Schema**。Qdrant 集合配置向量大小和距离，具体字段约束由本例额外定义。[2](#r2)[3](#r3)

契约要**逐项落到校验与行为**，而不是停在口号。本课代码 `validate` 检查的是版本类型和向量维度，运行记录里 `通过 101` 和 `版本必须为字符串，向量必须为二维` 是它的两个分支；第 24 课的服务把同一契约扩展成“校验失败不改状态、查询前先校验再读视图”，测试逐项覆盖了负 K、零 K、非整数 K、错误维度、NaN/Inf。

## 3. 写入成功意味着什么？

试区分三个事件，它们需要分别给出承诺：

| 事件 | 本课所在阶段 | 谁负责承诺 |
|---|---|---|
| 服务接收请求 | 入库校验通过 | 接口层 |
| 查询能看到记录 | 内存视图更新 | 可见性（第 22 课） |
| 崩溃后能恢复记录 | 尚无 | 持久化（第 19、20 课） |

下面只做入库校验，第 19 课才加入持久化承诺。把 8.10 和 8.1 这类“数字看起来像版本”的值自动转成浮点数会丢掉尾零，所以版本保持字符串。[4](#r4)[5](#r5)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [6](#r6)。

```sh
python3 lessons/stage03_storage/lesson16_schema/demo.py
```

```text
通过 101
版本必须为字符串，向量必须为二维
```

把版本改成浮点数。为什么不自动转换？想想版本 8.10 和 8.1。下一课要让这些字段离开内存。

## 参考文献

<a id="r1"></a>[1] [faiss · IndexIDMap.cpp · IndexIDMapTemplate::add_with_ids · L70–84](https://github.com/facebookresearch/faiss/blob/189a9d4461233de798c2eb17fb6d354ceda542e6/faiss/IndexIDMap.cpp#L70-L84)，提交 `189a9d4461233de798c2eb17fb6d354ceda542e6`

<a id="r2"></a>[2] [Qdrant，Collections，Create a collection](https://qdrant.tech/documentation/concepts/collections/)（查阅于 2026-12-26）

<a id="r3"></a>[3] [qdrant · entry.rs · search_batch / upsert_point · L54–119](https://github.com/qdrant/qdrant/blob/7abc684361fb81d8b62cf1554d8bf4fb65a706d7/lib/segment/src/segment/entry.rs#L54-L119)，提交 `7abc684361fb81d8b62cf1554d8bf4fb65a706d7`

<a id="r4"></a>[4] [Qdrant，Storage，Segments 与 Versioning](https://qdrant.tech/documentation/manage-data/storage/)（查阅于 2026-12-26）

<a id="r5"></a>[5] [PostgreSQL 17，§28.3 Write-Ahead Logging](https://www.postgresql.org/docs/17/wal-intro.html)（查阅于 2026-12-26）

<a id="r6"></a>[6] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
