# 第 2 课 · 计算机如何理解一段文字？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson01_vectors/lesson.md) · [下一课](../lesson03_distance/lesson.md)

## “宕机”两个字没出现，还能搜到吗？

你问“主库宕机”，手册标题却是“故障转移”。先做个小字典，把主库、宕机、故障转移分别记成三个位置。问题是 [1,1,0]，标题是 [0,0,1]。逐位相乘再相加，结果为 0。字面没有交集。[1](#r1)

### 从人工打分到学习表示

沿用饮料的办法。把两个位置换成“恢复服务”和“日常备份”，人为把问题和标题都标为 [1,0]。这回能匹配了。可谁来替新出现的句子打分？这是手写规则的瓶颈。[2](#r2)

分词器先把文字切成模型认识的片段，再映射成编号。编号只是查找入口，编号相邻不表示意思接近。以 Sentence-BERT 为例，模型结合上下文给每个片段生成一排数，再通过池化把多排数汇成一句话的向量。训练时利用句子对之间的关系调整参数。最终这组数叫嵌入（Embedding），通常不能像甜度那样逐维命名。[3](#r3)[4](#r4)

### 一次查询的两条路径

文档可以预先编码保存，提问时只编码问题，再到同一个可比较的空间找近邻。短问题找长段落属于非对称检索，使用模型约定的查询和文档入口，别自行交换前缀。[2](#r2)

### 把第一课的菜单换成两篇手册

先遮住表格最后一列。每行都是一个要表示的对象。第一课由店员决定甜度，这里由我们指定主题。试着给“主库无法连接”填一行，再去看脚本里的词表。[5](#r5)

| 文本 | 恢复服务 | 日常备份 | 谁给的分 |
|---|---:|---:|---|
| 主库宕机 | 1 | 0 | 手写规则 |
| 故障转移 | 1 | 0 | 手写规则 |
| 定时归档 | 0 | 1 | 手写规则 |

“无法连接”不在词表中，程序会给出 [0,0]。这时问题出在表示阶段，后面即使逐条精确计算也补不回丢失的线索。[5](#r5)

```mermaid
flowchart LR
 A[文档] --> B[切分词元] --> C[文档编码] --> D[保存每篇的向量]
 Q[用户问题] --> E[查询编码] --> F[比较向量]
 D --> F --> G[文档排名]
```

图中两条路径允许文档先算、查询后算。想看一个真正模型的输出，可以对照第 39 课的向量排名。注意区分“生成坐标”和“拿坐标比较”这两步。[2](#r2)[6](#r6)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [5](#r5)。

```sh
python3 lessons/stage01_foundations/lesson02_embedding/demo.py
```

```text
主库宕机 [1, 0]
故障转移 [1, 0]
定时归档 [0, 1]
```

删掉字典中的“宕机”，再观察结果。实验用人工规则隔离“学会同义表达”这个目标，没有运行预训练模型。下一课专门看两排数怎样变成一个分数。

进一步验证：用真实中文模型编码同一组问题，观察原始向量排名与最终返回是否一致。[6](#r6)

## 参考文献

<a id="r1"></a>[1] [scikit-learn，Feature extraction，Text feature extraction 与 Tf–idf term weighting](https://scikit-learn.org/stable/modules/feature_extraction.html)（查阅于 2026-12-26）

<a id="r2"></a>[2] [Sentence Transformers，Semantic Search，Symmetric vs. Asymmetric Semantic Search](https://www.sbert.net/examples/sentence_transformer/applications/semantic-search/README.html)（查阅于 2026-12-26）

<a id="r3"></a>[3] [Hugging Face，LLM Course，第 2 章 Tokenizers](https://huggingface.co/learn/llm-course/chapter2/4)（查阅于 2026-12-26）

<a id="r4"></a>[4] [Reimers 与 Gurevych，Sentence-BERT，§3 Model](https://arxiv.org/pdf/1908.10084)（查阅于 2026-12-26）

<a id="r5"></a>[5] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。

<a id="r6"></a>[6] [BGE 与 Qwen 的模型版本、复现步骤和原始记录](../../../models.md)。
