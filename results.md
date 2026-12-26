# 五个阶段的实验报告

[课程入口](README.md) · [大纲](syllabus.md)

2026-12-26 本地运行，macOS 26.5.2 arm64，Python 3.13.5、NumPy 2.4.2、Faiss CPU 1.16.1、psutil 7.2.2。以下均为教学样本。每课末尾附对应脚本、结果文件和引用。源码研读和本地安装版本分开记录。

## 一 · 先验证精确答案

[第 7 课](lessons/stage01_foundations/lesson07_flat/lesson.md)对同分记录按 ID 排序。删除 101 后查询只剩 205，批量查询与逐条计算采用相同入口。[运行记录](lessons/stage01_foundations/lesson07_flat/output.txt)

## 二 · 同样查遍所有桶，为什么一个满分、一个没满分？

[Faiss 基准原始数据](lessons/stage02_indexes/lesson15_benchmark/output.txt) · [自写 IVF-PQ 的独立对照](lessons/stage02_indexes/lesson14_ivfpq/pq-output.txt)

固定 4096 行、32 维、200 次查询和 K=10。以下横轴为每次查询平均耗时的近似值（1000/QPS，毫秒），纵轴为平均 Recall@10。点按 nprobe=1、8、32 连接，坐标为示意，精确值看表。

| nprobe | IVF-Flat 平均耗时 ms | Recall@10 | IVF-PQ 平均耗时 ms | Recall@10 |
|---|---:|---:|---:|---:|
| 1 | 0.0033 | 0.207 | 0.0045 | 0.156 |
| 8 | 0.0067 | 0.690 | 0.0095 | 0.261 |
| 32 | 0.0141 | 1.000 | 0.0237 | 0.283 |

```text
召回
1.0 │                     ●
    │                 ／
0.7 │          ●
    │        ／
0.4 │      ／
    │     ●  ○─────○────────────────────○
0.0 └────────────────────────────────────── ms
     0      .005    .010   .015   .020   .025
     ● IVF-Flat      ○ IVF-PQ
```

在本次结果里要求召回至少 0.90，达标的是 Flat 和全探查 IVF-Flat。两者 P95 都为 0.014 ms，序列化大小分别为 524333 和 561547 字节。PQ4x6 只需要 20566 字节，召回却只有 0.252。压缩收益与质量损失必须同时报告。未做生产规模、多次重复或置信区间分析。

## 三 · 进程恢复

[第 24 课记录](lessons/stage03_storage/lesson24_service/output.txt)显示子进程退出后恢复至序号 4，删除的 B 没有复活。检查点和并发工作负载后再次打开到序号 14。该服务把向量存在内存、快照和日志中，未将独立的段压实实验并入服务。未做断电、跨进程互斥与真实磁盘损坏验证。

## 四 · 规模与失效边界

[容量模型](lessons/stage04_scale/lesson25_capacity/output.txt)给出一亿、十亿行的假设值。[文件实验](lessons/stage04_scale/lesson26_io/output.txt)按实际系统页大小统计逻辑触页。[分片模拟](lessons/stage04_scale/lesson30_merge/output.txt)中少等 30 ms 的预算差异足以改变第二名。未部署真实集群、未测十亿级数据，也未实现完整 DiskANN。[产品源码课](lessons/stage04_scale/lesson33_products/lesson.md)只实际运行了 Faiss。

## 五 · 找到证据和生成正确答案是两项测试

[第 40 课记录](lessons/stage05_applications/lesson40_evaluation/output.txt)里三道有标准答案的题，按字符重合的 MRR@2 为 0.833，增加改写、双路融合和人工规则后为 1.000。多个变量同时改变，不能归因为 RRF。另两道题单独统计拒答。模型生成和回退见[本地模型实验](models.md)，没有用模型自评代替人工判定。
