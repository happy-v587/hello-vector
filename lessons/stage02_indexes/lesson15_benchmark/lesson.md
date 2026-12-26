# 第 15 课 · 生产环境应该选择哪种索引？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson14_ivfpq/lesson.md) · [下一课](../../stage03_storage/lesson16_schema/lesson.md)

## 先定及格线，再排速度

某方案每次只返回一个 ID，当然可能快。为避免把少干活误认为改进，统一查询、返回数、距离定义和并发。先用第 7 课的方式全扫，保存每个问题的前十名。随后只比较达到相同召回门槛的配置。[1](#r1)[2](#r2)

### 读懂每一列

把单次耗时从小到大排列，第 50、95、99 百分位分别记作 P50、P95、P99。这里采用 NumPy 默认插值。QPS 取串行完成查询总数除以墙钟秒数。建库时间包含训练和添加。序列化字节数反映索引文件大小，和进程常驻内存 RSS 是两项不同的测量。[1](#r1)[3](#r3)

### 两次对照

实验在独立进程中用固定种子生成 4096 条 32 维教学向量和 200 个查询，先验证五种索引，再改变 IVF 的 nprobe。每个进程单线程、预热后计时。RSS 包含解释器、训练数据和精确参照，峰值取进程生命周期的历史最高值。短实验的 P99 只供读表练习。[1](#r1)[4](#r4)

## 动手验证

在项目根目录运行[本课代码](benchmark.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [5](#r5)。

```sh
python3 lessons/stage02_indexes/lesson15_benchmark/benchmark.py
```

```text
Faiss 1.16.1 NumPy 2.4.2
index probe recall P50/P95/P99(ms) QPS build(ms) bytes RSS/peak(MiB)
Flat 0 1.000 0.011 0.014 0.016 84019 2 524333 62.6 62.6
IVF32,Flat 1 0.207 0.003 0.004 0.005 299719 4 561547 64.6 64.6
IVF32,Flat 8 0.690 0.007 0.007 0.009 149333 4 561547 65.9 65.9
IVF32,Flat 32 1.000 0.014 0.014 0.015 71034 4 561547 65.9 65.9
HNSW16 0 0.784 0.008 0.010 0.012 119904 62 1113786 65.2 65.2
PQ4x6 0 0.252 0.020 0.022 0.030 48199 1817 20566 62.4 62.4
IVF32,PQ4x6 1 0.156 0.004 0.006 0.008 221484 1822 57780 63.2 63.2
IVF32,PQ4x6 8 0.261 0.009 0.011 0.012 105215 1822 57780 64.6 64.6
IVF32,PQ4x6 32 0.283 0.023 0.026 0.028 42130 1822 57780 64.6 64.6
```

查满 32 个桶，IVF-Flat 的召回率为 1.000，IVF-PQ 仍只有 0.283。把桶都找齐了，量化误差仍然存在。结合[实验报告](../../../results.md)看两种索引的文件大小。

给自己定一个平均召回 0.90 的目标。划掉未达标行，再比 P95 和空间。随机数据不能替代业务样本。源码阅读固定在 Faiss 1.10.0，实测版本由脚本输出，两者分开记录。下一课把索引放进一个要对写入负责的系统。

## 参考文献

<a id="r1"></a>[1] [ANN-Benchmarks，Results 与 Reproducing](https://github.com/erikbern/ann-benchmarks)（查阅于 2026-12-26）

<a id="r2"></a>[2] [The Faiss Library，arXiv 2401.08281v4，Recall、Scalar quantizers、Product quantization 与 ADC](https://arxiv.org/pdf/2401.08281)（查阅于 2026-12-26）

<a id="r3"></a>[3] [Faiss Wiki，Faiss indexes，Summary of methods 与 Cell-probe methods](https://github.com/facebookresearch/faiss/wiki/Faiss-indexes)（查阅于 2026-12-26）

<a id="r4"></a>[4] [faiss · IndexIVF.cpp · IndexIVF::search · L305–344](https://github.com/facebookresearch/faiss/blob/189a9d4461233de798c2eb17fb6d354ceda542e6/faiss/IndexIVF.cpp#L305-L344)，提交 `189a9d4461233de798c2eb17fb6d354ceda542e6`

<a id="r5"></a>[5] 本课实验 · [benchmark.py](benchmark.py) · [运行记录](output.txt) · 复现命令见上文。
