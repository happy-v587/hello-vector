# 第 7 课实验 · 从零组装检索器

[原理与引用](lesson.md#参考文献) · [实验代码](flat.py) · [回归测试](test_flat.py)

## 预测与手算

数据 101=(0,0)、205=(2,0)，查询 (1,0)。先预测 search 结果，再解释同分时为什么 101 在前。删除 101 后，两次批量查询分别返回什么？遮住正文第 5 节的输出核对。

<details class="orca-details">
<summary>核对答案</summary>

中点 (1,0) 到两点距离都是 1，按 ID 升序 101 先返回：[(1.0, 101), (1.0, 205)]。删除后两次查询都只剩 205：[[(2.0, 205)], [(0.0, 205)]]。

</details>

## 单变量修改

1. `top_k` 改成 0 和 -1：确认都在入口报错。
2. 插入三维向量 `(1, 2, 3)`：确认报错后原有数据不变。

## 反例与迁移

1. 重复 ID：`db.insert(101, (5, 0))` 应报 KeyError。
2. NaN：`db.insert(102, (float("nan"), 0))` 应报 ValueError。
3. 迁移：第 15 课的[共享数据](../../stage02_indexes/dataset.py)由 Flat 判卷；用本课的 `VectorDB` 读入它并保存精确答案，与[阶段二引擎](../../stage02_indexes/engine.py)的 Flat 输出逐条对照。

```sh
python3 lessons/stage01_foundations/lesson07_flat/flat.py
python3 -m unittest -v lessons.stage01_foundations.lesson07_flat.test_flat
```
