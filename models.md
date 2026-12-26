# 第 2、35、38、39 课延伸实验 · 真实模型如何改变排序和回答？

[回到课程](README.md) · [问答入口](lessons/stage05_applications/lesson39_rag/rag.py) · [模型对比实验](lessons/stage05_applications/model_experiments.py) · [完整运行记录](lessons/stage05_applications/lesson39_rag/model-output.txt) · [模型对比记录](lessons/stage05_applications/model-comparison-output.txt)

## 先猜一道题

同一个“恢复”，可以是恢复误删的表，也可以是恢复服务。先打开[四页有编号的教学语料](lessons/stage05_applications/lesson39_rag/manual.json)，猜哪一段更符合“主库宕机后怎么恢复服务”，再对照向量榜、字符 BM25 榜、融合榜和规则筛选后的 ID。[1](#m1)

本次用 llama.cpp b11146（7fe450e19）CPU 推理。BGE 用 CLS 池化、512 维输出；Qwen 作嵌入对照时用 last 池化、896 维输出；编码均做 L2 归一化。为便于观察，每题都重新编码公开语料。使用了人工查询扩展和主题筛选，因此不能把整条链路的正确率归给 BGE。[1](#m1)[2](#m2)

## 两个编码器与一次重排的真实对照

[模型对比实验](lessons/stage05_applications/model_experiments.py)固定语料、切分、问题与标签，规则只作基线：[记录](lessons/stage05_applications/model-comparison-output.txt)

| 编码器 | 维度 | 命中 | 说明 |
|---|---|---:|---|
| 字符重合（规则基线） | — | 3/3 | 不是模型，不作“学会”证据 |
| BGE small-zh v1.5 | 512 | 3/3 | 专用嵌入模型，CLS 池化 |
| Qwen2.5-0.5B last 池化 | 896 | 1/3 | 通用生成模型当编码器，效果取决于任务 |

重排对照：规则基线 `['B', 'A']`；Qwen 逐对“相关/不相关”判断 `['B', 'A']`（A 判不相关）。**专用重排模型（如 bge-reranker）的通道已实现**（`--rerank` 参数走 llama-retrieval），本机离线环境没有该模型文件，这一行实测待补；有网络后下载任一 bge-reranker GGUF 即可跑通。[3](#m3)

## 逐题复盘（BGE + Qwen 问答）

| 输入意图 | 向量第一名 | 生成与校验 |
|---|---|---|
| 主库宕机 | B:L2-3 | 生成了改写步骤，逐字失败，回退原文 B:L2-3 |
| 误删表 | A:L1-2 | 生成了改写句，逐字失败，回退原文 A:L1-2 |
| 归档备份 | C:L1-2 | 生成了改写句，逐字失败，回退原文 C:L1-2 |
| 演练排班 | 排名存在 | 内部段落在检索前排除，主题筛选为空，拒答 |
| 天气 | 排名存在 | 即便向量检索排出第一名，仍因无主题证据而拒答 |

表格来自[原始输出](lessons/stage05_applications/lesson39_rag/model-output.txt)。逐字失败不等于内容一定错误，只说明没有满足这道摘录题的要求。模型加载器报告 `special_eos_id is not in special_eog_ids`，提示词元配置可能不一致。只将本次输出用于流程演示，不据此评判模型优劣。[1](#m1)

## 本地复现：从零安装到跑通

默认课程不依赖模型。可选实验需要 llama.cpp 的 `llama-embedding`、`llama-cli`（重排通道还需要 `llama-retrieval`）和 GGUF 文件。模型权重不随教材分发。

**第 1 步 · 安装 llama.cpp 的固定提交。** 本页实验用 7fe450e19：

```sh
git clone https://github.com/ggml-org/llama.cpp
cd llama.cpp && git checkout 7fe450e19
cmake -B build -DGGML_METAL=OFF
cmake --build build -j --target llama-embedding llama-cli llama-retrieval
export PATH="$PWD/build/bin:$PATH"
```

macOS 用 Homebrew 可替代：`brew install llama.cpp`。**第 2 步 · 验证工具与版本：**

```sh
llama-embedding --version && llama-cli --version
```

**第 3 步 · 下载模型并核对 SHA-256。** 先在根目录运行：[4](#m4)[5](#m5)

```sh
mkdir -p .models
curl -fL https://huggingface.co/CompendiumLabs/bge-small-zh-v1.5-gguf/resolve/5bf683e6a1bd454bbb60ba051088c50731d63fcb/bge-small-zh-v1.5-q8_0.gguf -o .models/b.gguf
curl -fL https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/9217f5db79a29953eb74d5343926648285ec7e67/qwen2.5-0.5b-instruct-q4_k_m.gguf -o .models/q.gguf
shasum -a 256 .models/*.gguf
```

**第 4 步 · 跑通与对照：**

```sh
python3 lessons/stage05_applications/lesson39_rag/rag.py --embed .models/b.gguf --generate .models/q.gguf
python3 lessons/stage05_applications/model_experiments.py
```

本次使用的文件 SHA-256 依次为 [1](#m1)

```text
5a88d266870fbd27c6f329df60de80e2d4cf3bbd5e6f080bd5c1b2e5abb12039  b.gguf
74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db  q.gguf
```

## 失败诊断表

| 症状 | 原因 | 处理 |
|---|---|---|
| `llama-embedding: command not found` | 工具未安装或不在 PATH | 第 1 步构建后 `export PATH`；Homebrew 用户检查 `/opt/homebrew/bin` |
| `failed to open model file` | 模型路径错误 | `ls -la .models/` 确认文件名与 `--embed/--generate` 参数一致 |
| SHA-256 与上表不一致 | 下载中断或文件被替换 | 删除后重新 `curl -fL` 下载 |
| 超时（`TimeoutExpired`） | CPU 推理慢或上下文不足 | 增加脚本里的 timeout；确认 `-c 512/1024` 足够 |
| 输出不是 JSON 数组 | 版本差异（旧版 llama-embedding 不支持 `--embd-output-format array`） | 升级到 7fe450e19 或更新格式参数 |
| 嵌入条数或维度不对 | 池化参数或输入行数不符 | 检查 `--pooling cls`（BGE）/`last`（Qwen 对照）与文本行数；BGE 应为 512 维、Qwen 896 维 |
| `special_eos_id is not in special_eog_ids` | 提示词元配置不一致 | 已知警告，只用于流程演示时忽略；生产使用请按模型卡重新配置 |

输出条数与维度由脚本校验（嵌入列表长度 = 问题数 + 文档数，维度与上表一致），并显式记录归一化设置（L2 归一化、余弦等价于归一化内积）。失败时先对照上表，再带着症状提问。

## 参考文献

<a id="m1"></a>[1] [本课代码](lessons/stage05_applications/lesson39_rag/rag.py)与[模型实测](lessons/stage05_applications/lesson39_rag/model-output.txt)，2026-12-26。

<a id="m2"></a>[2] [BAAI，BGE 模型卡，Model List 与 Usage](https://huggingface.co/BAAI/bge-small-zh-v1.5)，查询前缀与编码方法。

<a id="m3"></a>[3] [模型对比实验](lessons/stage05_applications/model_experiments.py)与[记录](lessons/stage05_applications/model-comparison-output.txt)，2026-12-26。

<a id="m4"></a>[4] [CompendiumLabs，BGE 中文 small v1.5 GGUF，Q8_0](https://huggingface.co/CompendiumLabs/bge-small-zh-v1.5-gguf/tree/5bf683e6a1bd454bbb60ba051088c50731d63fcb)。

<a id="m5"></a>[5] [Qwen，Qwen2.5 0.5B Instruct GGUF，Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/tree/9217f5db79a29953eb74d5343926648285ec7e67)。
