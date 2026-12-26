# 第 9 课 · 如何通过聚类加速向量检索？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson08_kmeans/lesson.md) · [下一课](../lesson10_graph/lesson.md)

## 为什么最近的组里没有最近的点？

两个中心在 2 和 8，中点是 5。查询 4.9 更靠左，但距离它仅 0.2 的文档 5.1 被分到了右边。若只打开左边的列表，候选集合已经漏掉正确答案。[1](#r1)

### 建库时做一次，查询时做很多次

建库先训练中心，再把每行关联到最近中心。列表数叫 nlist。IVF-Flat 在列表中保留未量化向量，算候选距离时仍用原值。查询时选择要打开的列表数 nprobe。Faiss 的 IndexIVF::search 先调 quantizer->search 找列表，再把列表编号交给 search_preassigned。[1](#r1)[2](#r2)

### 把成本算到每一个候选

本例手工指定中心，隔离分桶误差。查一桶时，2 次中心比较加 3 次向量比较，精确前两名只命中一个。查两桶要比较 8 次，多于直接扫描 6 次。若组大小悬殊，nprobe 相同也可能带来不同延迟。[2](#r2)

### 追踪一次返回值

```mermaid
flowchart TD
 Q["q = 4.9"] --> L["到中心 2 的距离 2.9"]
 Q --> R["到中心 8 的距离 3.1"]
 L --> A["左桶 ID 0、1、2"]
 R -. 增加探查数才访问 .-> B["右桶 ID 3、4、5"]
 A --> C["第一名 ID 2，位置 4，距离 0.9"]
 B --> D["第一名 ID 3，位置 5.1，距离 0.2"]
```

只要把图右半边盖住，就能理解为什么左桶里无论怎样精排都找不到 ID 3。代码打印的是平方距离，图中的 0.2 对应输出里的 0.04。[2](#r2)[3](#r3)

### 输入契约不因分桶而放松

第 7 课的契约在这里延续：矩阵必须是二维、中心与查询的维度要一致、数值必须有限、K 必须是正整数。`IVF.query` 收到一维查询 `[0]` 时直接报错，而不是把它广播成二维再返回结果；NaN 查询同样拒绝。统一的返回协议是 `(距离, ID)` 列表，与[阶段二引擎](../engine.py)的 Flat/IVF/HNSW/IVF-PQ 切换保持一致。缺少校验时，坏输入会被距离函数和切片“偶然接住”，换一个实现就变成静默错误。[3](#r3)

## 动手验证

在项目根目录运行[本课代码](search.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [3](#r3)。

```sh
python3 lessons/stage02_indexes/lesson09_ivf/search.py
```

```text
Flat [(3, 0.04), (2, 0.81)]
nprobe=1  IDs=[2, 1]  距离计算=2+3  Recall@2=50%
nprobe=2  IDs=[3, 2]  距离计算=2+6  Recall@2=100%
```

打开[分桶练习](lab.md)，把查询改为 8.5 再跑。全探查恢复精确结果的前提是没有其他扫描上限、使用同一距离和同分规则；阶段二引擎在 `nprobe` 超过中心数时只探查存在的中心，并把这一行为写进测试。下一课改走一条不依赖固定桶边界的路。

## 参考文献

<a id="r1"></a>[1] [Faiss Wiki，Faiss indexes，Summary of methods 与 Cell-probe methods](https://github.com/facebookresearch/faiss/wiki/Faiss-indexes)（查阅于 2026-12-26）

<a id="r2"></a>[2] [faiss · IndexIVF.cpp · IndexIVF::search · L305–344](https://github.com/facebookresearch/faiss/blob/189a9d4461233de798c2eb17fb6d354ceda542e6/faiss/IndexIVF.cpp#L305-L344)，提交 `189a9d4461233de798c2eb17fb6d354ceda542e6`

<a id="r3"></a>[3] 本课实验 · [search.py](search.py) · [运行记录](output.txt) · 复现命令见上文。
