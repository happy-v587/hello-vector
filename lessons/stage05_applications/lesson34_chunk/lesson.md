# 第 34 课 · 如何把一篇长文档存入向量数据库？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../../stage04_scale/lesson33_products/lesson.md) · [下一课](../lesson35_model/lesson.md)

## 找到正确手册，却没找到限制条件

一页写着“适用版本 8.0”，下一段才解释故障转移。若只把第二段交给回答者，版本条件就消失了。把原文拆成可单独检索的小段叫**切分**。先保留章节标题和父文档，再决定每段多长。[1](#r1)

本课用的文档与第 39 课同一份：[四页有编号的教学手册](../lesson39_rag/manual.json)。第 1 行的“适用版本 8.0”是限制条件，切分前后都在同一份文档里可核对——缺了条件的段落和不缺的段落，可以对照着看。

### 固定窗口怎样走？

八行手册，每段四行、重叠一行，起点依次是 1、4、7。第 4 行出现在两段里，边界保留了上下文，也会增加重复。若切分单位是字符，不能把字符数直接当作模型的 Token 数。[1](#r1)[2](#r2)

### 不丢出处的设计

下面用“文档 ID、版本、起止行”定位子段。长手册可先按标题和语义边界分组，过长才滑窗。回答时根据子段回取父段，更新时先建新版本再撤下旧标识。这是把切分和第 22 课的版本可见性组合起来的课程方案——**第 39 课的知识库把本课的键格式直接用作存储主键**（如 `B:L2-3`），更新一篇手册后，引用它的回答只依赖保存的新数据，重启结果一致。[1](#r1)[3](#r3)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [4](#r4)。

```sh
python3 lessons/stage05_applications/lesson34_chunk/demo.py
```

```text
manual:v1:L1-4 ['概览', '主库', '复制', '适用8.0']
manual:v1:L4-7 ['适用8.0', '故障转移', '检查', '恢复']
manual:v1:L7-8 ['恢复', '附录']
```

把 overlap 调到与 size 相同，为什么必须拒绝？再把限制条件移到第 4 行，看两段是否都包含它。下一课固定切分结果，只改变编码。

## 参考文献

<a id="r1"></a>[1] [Microsoft，Chunk documents，Fixed-size chunking 与 Content overlap considerations](https://learn.microsoft.com/en-us/azure/search/vector-search-how-to-chunk-documents)（查阅于 2026-12-26）

<a id="r2"></a>[2] [Hugging Face，LLM Course，第 2 章 Tokenizers](https://huggingface.co/learn/llm-course/chapter2/4)（查阅于 2026-12-26）

<a id="r3"></a>[3] [PostgreSQL 17，§13.1 Introduction to MVCC](https://www.postgresql.org/docs/17/mvcc-intro.html)（查阅于 2026-12-26）

<a id="r4"></a>[4] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
