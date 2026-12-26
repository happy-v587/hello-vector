# 五个阶段的实验报告

[课程入口](README.md) · [大纲](syllabus.md) · [完成状态账本](docs/status.md)

2026-12-26 本地运行，macOS 26.5.2 arm64（CPU Apple M4），Python 3.13.5、NumPy 2.4.2、Faiss CPU 1.16.1、psutil 7.2.2。以下均为教学样本。每课末尾附对应脚本、结果文件和引用。源码研读和本地安装版本分开记录。

## 一 · 先验证精确答案

[第 7 课](lessons/stage01_foundations/lesson07_flat/lesson.md)对同分记录按 ID 排序。删除 101 后查询只剩 205，批量查询与逐条计算采用相同入口。[运行记录](lessons/stage01_foundations/lesson07_flat/output.txt) 固定数据与精确答案保存在 [data.npz](lessons/stage02_indexes/dataset.py)（4096×32、200 问、Top-10），供第二阶段引擎与第 15 课复用。

## 二 · 参数扫完，再谈选型

[第 15 课基准](lessons/stage02_indexes/lesson15_benchmark/output.txt) · [自写 IVF-PQ 的独立对照](lessons/stage02_indexes/lesson14_ivfpq/pq-output.txt) · [阶段二引擎切换](lessons/stage02_indexes/engine_demo.py)

固定 4096 行、32 维、200 次查询和 K=10，计时取 3 次重复。召回率与行序是确定行为，由 verify.py 解析校验（缺行、乱序、错误召回必须失败）。等召回 0.90 门槛下的达标配置：

| 配置 | Recall@10 | P95 (ms) | QPS | 序列化字节 |
|---|---:|---:|---:|---:|
| Flat | 1.000 | 0.013 | 89314 | 524333 |
| IVF32,Flat nprobe=32 | 1.000 | 0.017 | 69835 | 561547 |
| HNSW16 efSearch=32 | 0.912 | 0.016 | 77416 | 1113786 |
| HNSW16 efSearch=64 | 0.981 | 0.028 | 40955 | 1113786 |
| HNSW16 efSearch=128 | 0.998 | 0.058 | 19108 | 1113786 |
| IVF32,PQ4x6,RFlat nprobe=32,k_factor=1000 | 1.000 | 0.534 | 1963 | 582154 |

上一轮只测了 HNSW 默认 efSearch=16（0.784），把“没调参”误写成“算法不达标”；本轮在同一个图上扫 16/32/64/128 后，HNSW 从 0.912 起可达标。PQ 靠“粗排 + 全量精排”也能达标，代价是 P95 最慢、文件最大。未做生产规模、多次重复置信区间分析。

## 三 · 进程恢复与段压实

[第 24 课记录](lessons/stage03_storage/lesson24_service/output.txt)显示子进程退出后恢复至序号 4，删除的 B 没有复活。服务现在接入真实落盘段：checkpoint 只记序号、数据在段里；再写 10 行后 flush 出第二个段，压实合并成一个；重启经过段与 WAL 恢复，可见行一致。同进程双 writer 被目录锁拒绝（修复了确认后静默丢一条的缺陷），查询在空库也会拒绝坏输入。未做断电、跨进程互斥与真实磁盘损坏验证。

## 四 · 规模与失效边界

[容量模型](lessons/stage04_scale/lesson25_capacity/output.txt)给出一亿、十亿行的假设值，每项来源与缺项见第 25 课正文。[文件实验](lessons/stage04_scale/lesson26_io/output.txt)按实际系统页大小统计逻辑触页。[Vamana 构建](lessons/stage04_scale/lesson27_vamana/output.txt)记录两遍构图覆盖率与“不补反向边”的断连对照。[分片模拟](lessons/stage04_scale/lesson30_merge/output.txt)中少等 30 ms 的预算差异足以改变第二名。未部署真实集群、未测十亿级数据，也未实现完整 DiskANN。[产品源码课](lessons/stage04_scale/lesson33_products/lesson.md)主线只实际运行了 Faiss。

## 五 · 找到证据和生成正确答案是两项测试

[第 40 课记录](lessons/stage05_applications/lesson40_evaluation/output.txt)不再报“0.833→1.000”。消融把每个开关单独打开：原词字符重合与查询扩展 1.0，双路融合降到 0.833（开发集逐问显示“每日备份”被挤到第 2），主题筛选在训练/开发集拉回 1.0、测试集 0.667——原因是规则误拒答 1 次。忠实度改为对实际答案拆断言核对：10/10 断言出自引用原文，错误拒答 1。规则拒答与证据相关性分开统计；模型生成和回退见[本地模型实验](models.md)，没有用模型自评代替人工判定。
