# 第 2、35、39 课延伸实验 · 真实模型如何改变排序和回答？

[回到课程](README.md) · [问答入口](lessons/stage05_applications/lesson39_rag/rag.py) · [完整运行记录](lessons/stage05_applications/lesson39_rag/model-output.txt)

## 先猜一道题

同一个“恢复”，可以是恢复误删的表，也可以是恢复服务。先打开[四段教学语料](lessons/stage05_applications/lesson39_rag/manual.json)，猜 A 和 B 哪一个更符合“主库宕机后怎么恢复服务”。再对照向量榜、字符 BM25 榜、融合榜和规则筛选后的 ID。[1](#m1)

本次用 llama.cpp b11146（7fe450e19）CPU 推理。BGE 用 CLS 池化、512 维输出、查询指令，仅对问题增加前缀。为便于观察，每题都重新编码公开语料。使用了人工查询扩展和主题筛选，因此不能把整条链路的正确率归给 BGE。Qwen 以温度 0 接受一条候选原文，最多生成 64 个 Token。[1](#m1)[2](#m2)

## 逐题复盘

| 输入意图 | 向量第一名 | 生成与校验 |
|---|---|---|
| 主库宕机 | B | 改写了原句，回退 B |
| 误删表 | A | 逐字通过，附 A |
| 归档备份 | C | 改写了原句，回退 C |
| 演练排班 | C | 内部段落在检索前排除，主题筛选为空，拒答 |
| 天气 | B | 即便向量检索排出第一名，仍因无主题证据而拒答 |

表格来自[原始输出](lessons/stage05_applications/lesson39_rag/model-output.txt)。逐字失败不等于内容一定错误，只说明没有满足这道摘录题的要求。模型加载器报告 `special_eos_id is not in special_eog_ids`，提示词元配置可能不一致。只将本次输出用于流程演示，不据此评判模型优劣。[1](#m1)

## 本地复现

默认课程不依赖模型。可选实验需要 llama.cpp 的 `llama-embedding`、`llama-cli` 和以下两个 GGUF 文件。模型权重不随教材分发。先在根目录运行以下命令，或把路径替换为已有文件。[1](#m1)[3](#m3)[4](#m4)

```sh
mkdir -p .models
curl -fL https://huggingface.co/CompendiumLabs/bge-small-zh-v1.5-gguf/resolve/5bf683e6a1bd454bbb60ba051088c50731d63fcb/bge-small-zh-v1.5-q8_0.gguf -o .models/b.gguf
curl -fL https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/9217f5db79a29953eb74d5343926648285ec7e67/qwen2.5-0.5b-instruct-q4_k_m.gguf -o .models/q.gguf
shasum -a 256 .models/*.gguf
python3 lessons/stage05_applications/lesson39_rag/rag.py --embed .models/b.gguf --generate .models/q.gguf
```

本次使用的文件 SHA-256 依次为 [1](#m1)

```text
5a88d266870fbd27c6f329df60de80e2d4cf3bbd5e6f080bd5c1b2e5abb12039  b.gguf
74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db  q.gguf
```

## 参考文献

<a id="m1"></a>[1] [本课代码](lessons/stage05_applications/lesson39_rag/rag.py)与[模型实测](lessons/stage05_applications/lesson39_rag/model-output.txt)，2026-12-26。

<a id="m2"></a>[2] [BAAI，BGE 模型卡，Model List 与 Usage](https://huggingface.co/BAAI/bge-small-zh-v1.5)，查询前缀与编码方法。

<a id="m3"></a>[3] [CompendiumLabs，BGE 中文 small v1.5 GGUF，Q8_0](https://huggingface.co/CompendiumLabs/bge-small-zh-v1.5-gguf/tree/5bf683e6a1bd454bbb60ba051088c50731d63fcb)。

<a id="m4"></a>[4] [Qwen，Qwen2.5 0.5B Instruct GGUF，Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/tree/9217f5db79a29953eb74d5343926648285ec7e67)。
