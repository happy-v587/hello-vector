# 第 17 课 · 向量和元数据如何存储在磁盘上？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson16_schema/lesson.md) · [下一课](../lesson18_flush/lesson.md)

## 怎样直接读到第 205 号手册？

想象把所有记录首尾相接。若不知道上一条有多长，只能从头读。文件开头先写格式标志 V1，每条记录前面写长度和校验值，再记下主键对应的起始字节位置（Offset）。按位置跳转后，先读头，再按长度取正文。LevelDB 的 BlockHandle 也使用位置和大小来找块，本例自定义的是逐行格式。[1](#r1)

### 按行还是按列？

整篇手册的标题、版本、向量放在一起是行式布局。若把所有版本连续放、向量另放，就能只取需要的列。Arrow 的列式布局给出了连续缓冲区如何组织的例子。把一批记录封成独立文件，可以作为后续段（Segment）的最小单位。[2](#r2)[3](#r3)

下面用内存字节流模拟文件，JSON 负责序列化，CRC 用来发现意外损坏。索引表尚未写回磁盘，重开需扫描重建。[1](#r1)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [4](#r4)。

```sh
python3 lessons/stage03_storage/lesson17_segment/demo.py
```

```text
{101: 2, 205: 39} {'id': 205, 'vector': [1, 0]}
修改后校验通过 False
```

把正文末尾任意一个字节改掉，检查校验结果。下一课处理文件封好以后又来的新记录。

## 参考文献

<a id="r1"></a>[1] [Google LevelDB，Table Format，BlockHandle 与 Footer](https://raw.githubusercontent.com/google/leveldb/29465588d3dfdc80fba5e198037582b8fdb5dd60/doc/table_format.md)（查阅于 2026-12-26）

<a id="r2"></a>[2] [Apache Arrow，Columnar Format，Physical Memory Layout](https://arrow.apache.org/docs/format/Columnar.html)（查阅于 2026-12-26）

<a id="r3"></a>[3] [Qdrant，Storage，Segments 与 Versioning](https://qdrant.tech/documentation/manage-data/storage/)（查阅于 2026-12-26）

<a id="r4"></a>[4] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
