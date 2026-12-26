# 第 20 课实验 · 重放状态表

[原理与引用](lesson.md#参考文献) · [实验代码](demo.py)

## 预测与手算

快照 `{'A': 'old'}`、基线 20。日志三行：`21 A new`、`22 B ok`、`23 C unfin`（末尾无换行）。遮住 output.txt，逐行写出状态与基线，再核对。

<details class="orca-details">
<summary>核对答案</summary>

21 行后状态 `{'A': 'new'}`、基线 21；22 行后 `{'A': 'new', 'B': 'ok'}`、基线 22；23 行末尾无换行，丢弃停止。恢复结果 `({'A': 'new', 'B': 'ok'}, 22)`。

</details>

## 单变量修改

1. 把 21 改成 23：观察“缺号报错”。
2. 给 23 行补上换行：观察 C 进入状态，恢复结果多出什么。

## 反例与迁移

1. 再重放一遍同一日志：状态不再变化（幂等），运行记录只打印跳过行。
2. 迁移：第 24 课的[服务](../lesson24_service/service.py)把同样的规则接进真实恢复（旧日志跳过、缺号报错、同序号冲突报错），运行它的回归测试对照：

```sh
python3 lessons/stage03_storage/lesson20_replay/demo.py
python3 -m unittest -v lessons.stage03_storage.lesson24_service.test_service
```
