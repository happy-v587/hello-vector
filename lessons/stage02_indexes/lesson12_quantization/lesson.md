# 第 12 课 · 向量太占内存，能不能压缩？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson11_hnsw/lesson.md) · [下一课](../lesson13_pq/lesson.md)

## 把坐标换成色卡编号

只允许使用 0 和 1 两个刻度，0.9 会被写作 1，0.1 会被写作 0。这个近似过程叫量化。每个坐标独立处理是标量量化 SQ。不同输入可能落到同一刻度，解码时就分不开了。[1](#r1)

### 两个位置能不能共用一个编号？

四维向量 (0.1,0.2,8.9,9.1) 拆成两对。第一对在 [(0,0),(1,1)] 中选编号 0，第二对在 [(8,8),(9,9)] 中选编号 1。每个小字典叫码本。每组只存自己的编号，不同组的组合就能表示整行，这叫乘积量化 PQ。码本可以分别用第 8 课的聚类方法训练。[1](#r1)

### 算一行实际占多少

768 个 Float32 占 3072 字节。若分 96 组，每组 256 种选择需要 8 位，编码占 96 字节。压缩倍数 32 只针对向量主体，另计码本、ID、索引和可能保留的原向量。[2](#r2)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [3](#r3)。

```sh
python3 lessons/stage02_indexes/lesson12_quantization/demo.py
```

```text
编码 [0, 1] 解码 (0, 0, 9, 9) 误差 0.265
编码 [0, 1] 解码 (0, 0, 9, 9) 误差 0.469
```

把第一个分量改成 0.4，观察编码和重建误差是否同步变化。下一课只用编号来比较距离。

## 参考文献

<a id="r1"></a>[1] [The Faiss Library，arXiv 2401.08281v4，Recall、Scalar quantizers、Product quantization 与 ADC](https://arxiv.org/pdf/2401.08281)（查阅于 2026-12-26）

<a id="r2"></a>[2] [Faiss Wiki，Faiss indexes，Summary of methods 与 Cell-probe methods](https://github.com/facebookresearch/faiss/wiki/Faiss-indexes)（查阅于 2026-12-26）

<a id="r3"></a>[3] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
