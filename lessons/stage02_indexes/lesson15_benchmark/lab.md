# 第 15 课实验 · 等召回选型

[原理与引用](lesson.md#参考文献) · [基准代码](benchmark.py) · [运行记录](output.txt) · [共享数据](../dataset.py)

## 预测与手算

先遮住 output.txt。给定召回门槛 0.90，预测哪些行达标，再数一数达标行中 P95 最小的配置。之后打开记录核对。

## 单变量修改

1. 把 `REPEATS` 从 3 改成 5，观察分位数是否稳定。
2. 把 HNSW 的 efSearch 列表改成 [16, 128]，确认 verify.py 会报告缺少配置行（这是故意的失败，看完恢复原值）。

## 反例与迁移

1. 在输出里把 Flat 的召回改成 0.999，运行 `python3 -m unittest -v test_verify`，确认负面测试失败。
2. 迁移：`benchmark.py` 读的是[共享数据](../dataset.py)；把数据换成你业务里的真实样本，同一套脚本就能回答“在你的数据上选哪个”——但要把“随机教学数据”的声明换成真实数据的来源与版本。

```sh
python3 lessons/stage02_indexes/dataset.py
python3 lessons/stage02_indexes/lesson15_benchmark/benchmark.py
python3 -m unittest -v test_verify
```
