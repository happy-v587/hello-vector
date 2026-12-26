# 第 15 课 · 生产环境应该选择哪种索引？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson14_ivfpq/lesson.md) · [下一课](../../stage03_storage/lesson16_schema/lesson.md)

## 1. 先定及格线，再排速度

某方案每次只返回一个 ID，当然可能快。为避免把少干活误认为改进，统一查询、返回数、距离定义和并发。先用 Flat 全扫，把[共享数据集](../dataset.py)每个问题的前十名存成精确答案。随后只比较达到相同召回门槛的配置。[1](#r1)[2](#r2)

**参数没扫完就说某算法不达标，是选型里最常见的错误。** 上一轮实验只改了 IVF 的 nprobe，HNSW 用默认 efSearch=16，Recall@10=0.784，在 0.90 门槛下被划掉——这不说明 HNSW 不行，只说明没搜索它的参数空间。本轮在同一个图上扫 efSearch=16/32/64/128：0.784 / 0.912 / 0.981 / 0.998。[4](#r4)

## 2. 读懂每一列

把单次耗时从小到大排列，第 50、95、99 百分位分别记作 P50、P95、P99。这里采用 NumPy 默认插值，计时取三次重复的全体样本。QPS 取查询总数除以墙钟秒数。建库时间包含训练和添加。序列化字节数反映索引文件大小，和进程常驻内存 RSS 是两项不同的测量。表头记录了 Faiss/NumPy 版本、CPU 型号和重复次数，让结果可以对照环境复核。[1](#r1)[3](#r3)

## 3. 参数扫描与等召回比较

实验在独立进程中读入共享数据集（4096 条 32 维教学向量和 200 个查询），先验证五种索引，再扫描 nprobe、efSearch 和 PQ 精排预算。每个进程单线程、预热后计时。RSS 包含解释器、训练数据和精确参照，峰值取进程生命周期的历史最高值。短实验的 P99 只供读表练习。[1](#r1)[4](#r4)

```text
Faiss 1.16.1 NumPy 2.4.2 CPU Apple M4 repeats 3
index probe recall P50/P95/P99(ms) QPS build(ms) bytes RSS/peak(MiB)
Flat - 1.000 0.011 0.012 0.013 89314 2 524333 52.9 52.9
IVF32,Flat nprobe=1 0.207 0.003 0.003 0.005 328842 4 561547 55.2 55.2
IVF32,Flat nprobe=8 0.690 0.006 0.007 0.007 158690 4 561547 56.4 56.4
IVF32,Flat nprobe=32 1.000 0.014 0.016 0.017 69835 4 561547 56.4 56.4
HNSW16 efSearch=16 0.784 0.007 0.009 0.010 129169 62 1113786 55.8 55.8
HNSW16 efSearch=32 0.912 0.013 0.015 0.016 77416 62 1113786 57.1 57.1
HNSW16 efSearch=64 0.981 0.024 0.027 0.028 40955 62 1113786 57.1 57.1
HNSW16 efSearch=128 0.998 0.052 0.055 0.058 19108 62 1113786 57.1 57.1
PQ4x6 - 0.252 0.020 0.022 0.024 48681 1795 20566 52.9 52.9
IVF32,PQ4x6 nprobe=1 0.156 0.004 0.005 0.006 238576 1794 57780 53.6 53.6
IVF32,PQ4x6 nprobe=8 0.261 0.009 0.010 0.011 110621 1794 57780 54.9 54.9
IVF32,PQ4x6 nprobe=32 0.283 0.024 0.026 0.026 41952 1794 57780 54.9 54.9
IVF32,PQ4x6,RFlat nprobe=32,k_factor=20 0.897 0.047 0.050 0.052 21355 1794 582154 54.1 54.1
IVF32,PQ4x6,RFlat nprobe=32,k_factor=1000 1.000 0.507 0.534 0.540 1963 1794 582154 55.4 55.4
```

给自己定一个平均召回 0.90 的目标。达标配置有五组：Flat、IVF-Flat nprobe=32、HNSW efSearch≥32、IVF-PQ+RFlat k_factor=1000。HNSW efSearch=32 用 P95 0.015 ms 达标；IVF-PQ 要靠“PQ 粗排 + 原向量精排全部候选”才能达标，P95 0.534 ms 最慢，而且 RFlat 的序列化大小涨到 582154 字节——**精排预算买召回，也买内存和延迟**。查满 32 个桶，IVF-Flat 的召回率为 1.000，IVF-PQ 仍只有 0.283：桶都找齐了，量化误差仍然存在。[4](#r4)

随机数据不能替代业务样本。源码阅读固定在 Faiss 1.10.0，实测版本由脚本输出，两者分开记录。[4](#r4)[5](#r5)

## 4. 教学引擎的同一对照

课程自己的[阶段二引擎](../engine.py)在四种索引间切换同一批数据与查询，[引擎演示](../engine_demo.py)输出 Flat、IVF、HNSW、IVF-PQ 各自的 Recall@10 与平均耗时。它和本课 Faiss 基准的区别只在实现，验收方式相同：**Flat 满分，全探查 IVF 满分，其余索引的差距只能来自算法与参数。** verify.py 会解析本课输出，校验算法名、召回范围、单调性和“全探查必须满分”的不变量——错误的实验输出过不了自动检查。[6](#r6)

## 动手验证

在项目根目录运行[本课代码](benchmark.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [4](#r4)。

```sh
python3 lessons/stage02_indexes/lesson15_benchmark/benchmark.py
```

```text
Faiss 1.16.1 NumPy 2.4.2 CPU Apple M4 repeats 3
index probe recall P50/P95/P99(ms) QPS build(ms) bytes RSS/peak(MiB)
Flat - 1.000 0.011 0.012 0.013 89314 2 524333 52.9 52.9
IVF32,Flat nprobe=1 0.207 0.003 0.003 0.005 328842 4 561547 55.2 55.2
IVF32,Flat nprobe=8 0.690 0.006 0.007 0.007 158690 4 561547 56.4 56.4
IVF32,Flat nprobe=32 1.000 0.014 0.016 0.017 69835 4 561547 56.4 56.4
HNSW16 efSearch=16 0.784 0.007 0.009 0.010 129169 62 1113786 55.8 55.8
HNSW16 efSearch=32 0.912 0.013 0.015 0.016 77416 62 1113786 57.1 57.1
HNSW16 efSearch=64 0.981 0.024 0.027 0.028 40955 62 1113786 57.1 57.1
HNSW16 efSearch=128 0.998 0.052 0.055 0.058 19108 62 1113786 57.1 57.1
PQ4x6 - 0.252 0.020 0.022 0.024 48681 1795 20566 52.9 52.9
IVF32,PQ4x6 nprobe=1 0.156 0.004 0.005 0.006 238576 1794 57780 53.6 53.6
IVF32,PQ4x6 nprobe=8 0.261 0.009 0.010 0.011 110621 1794 57780 54.9 54.9
IVF32,PQ4x6 nprobe=32 0.283 0.024 0.026 0.026 41952 1794 57780 54.9 54.9
IVF32,PQ4x6,RFlat nprobe=32,k_factor=20 0.897 0.047 0.050 0.052 21355 1794 582154 54.1 54.1
IVF32,PQ4x6,RFlat nprobe=32,k_factor=1000 1.000 0.507 0.534 0.540 1963 1794 582154 55.4 55.4
```

计时、内存和 QPS 随机器变化；召回率与行序是确定行为，由 verify.py 校验。下一课把索引放进一个要对写入负责的系统。

## 参考文献

<a id="r1"></a>[1] [ANN-Benchmarks，Results 与 Reproducing](https://github.com/erikbern/ann-benchmarks)（查阅于 2026-12-26）

<a id="r2"></a>[2] [The Faiss Library，arXiv 2401.08281v4，Recall、Scalar quantizers、Product quantization 与 ADC](https://arxiv.org/pdf/2401.08281)（查阅于 2026-12-26）

<a id="r3"></a>[3] [Faiss Wiki，Faiss indexes，Summary of methods 与 Cell-probe methods](https://github.com/facebookresearch/faiss/wiki/Faiss-indexes)（查阅于 2026-12-26）

<a id="r4"></a>[4] 本课实验 · [benchmark.py](benchmark.py) · [运行记录](output.txt) · 复现命令见上文。

<a id="r5"></a>[5] [faiss · IndexIVF.cpp · IndexIVF::search · L305–344](https://github.com/facebookresearch/faiss/blob/189a9d4461233de798c2eb17fb6d354ceda542e6/faiss/IndexIVF.cpp#L305-L344)，提交 `189a9d4461233de798c2eb17fb6d354ceda542e6`

<a id="r6"></a>[6] [阶段二引擎](../engine.py) · [共享数据](../dataset.py) · [引擎演示](../engine_demo.py)。
