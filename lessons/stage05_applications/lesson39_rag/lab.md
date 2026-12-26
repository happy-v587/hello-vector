# 第 39 课实验 · 知识库问答

[原理与引用](lesson.md#参考文献) · [实验代码](rag.py) · [语料](manual.json) · [回归测试](test_rag.py)

## 预测与手算

遮住 output.txt。五个问题里哪两个会回答“证据不足”？为什么“归档备份看哪里”的主题筛选里会出现 A 的段落？核对后解释。

<details class="orca-details">
<summary>核对答案</summary>

“演练排班”和“天气如何”主题筛选为空，拒答。A:L2-3 含“先确认备份时间点”，命中“备份”主题，所以出现在归档问题的筛选中，但重排后 C 的段落排第一。

</details>

## 单变量修改

1. 把 manual.json 里 B 的第 2 行改成“主库不可用时，请查阅故障转移手册（修订版）。”，重新导入，检查引用内容变化。
2. `--corpus` 指定同一目录运行两次：第二次应从落盘段恢复，而不是重新导入。

## 反例与迁移

1. 删除 B 页后问“主库宕机后怎么恢复服务？”，应得“证据不足”而不是旧答案。
2. 只留 internal 页，确认权限过滤后的零候选不崩溃。
3. 迁移：`--embed .models/b.gguf --generate .models/q.gguf` 走真实模型路径，对照 [model-output.txt](model-output.txt) 的逐字回退。

```sh
python3 lessons/stage05_applications/lesson39_rag/rag.py
python3 -m unittest -v lessons.stage05_applications.lesson39_rag.test_rag
```
