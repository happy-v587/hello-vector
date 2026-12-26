# 第 3 课 · 如何判断两个向量是否相似？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson02_embedding/lesson.md) · [下一课](../lesson04_topk/lesson.md)

## 两根箭头指向同一处，长度不同怎么办？

把第 2 课的两个主题画成坐标轴。问题 q=(1,0)，文档 A=(4,0)，B=(1,1)。A 方向完全相同，但它的端点距 q 有 3 格。B 的端点只差 1 格。选哪篇取决于你打算比较什么。[1](#r1)

### 走街道、拉直线、看方向

两点坐标分别差 3 和 4 时，沿横竖街道走要 3+4=7 格，叫曼哈顿距离。拉直线是 √(3²+4²)=5，叫欧氏距离。距离越小越近。[2](#r2)[1](#r1)

内积把对应位置相乘再相加，q 与 A 得 4，与 B 得 1。把内积除以两边的长度，就得到夹角余弦，A 得 1，B 约 0.707。若 B 换成 (9,9)，余弦不变，内积却反超。零向量没有方向，代码选择拒绝对它计算余弦。[1](#r1)

### 推导一次等价条件

归一化就是每个分量除以整条向量的长度。把两个单位向量的平方距离展开，得到 ‖x‖²+‖y‖²−2x·y=2−2x·y。因此只有在这组条件下才可以直接使用这个换算公式。[1](#r1)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [3](#r3)。

```sh
python3 lessons/stage01_foundations/lesson03_distance/demo.py
```

```text
(4, 0) 距离 3.000 内积 4 余弦 1.000
(1, 1) 距离 1.000 内积 1 余弦 0.707
(9, 9) 距离 12.042 内积 9 余弦 0.707
```

把 B 放大九倍，先预测三种排名。下一课把两篇扩展到一万篇，保留前十名。

## 参考文献

<a id="r1"></a>[1] [Boyd 与 Vandenberghe，Introduction to Applied Linear Algebra，§1.1、1.4、3.1–3.2、3.4、4.2](https://web.stanford.edu/~boyd/vmls/vmls.pdf)（查阅于 2026-12-26）

<a id="r2"></a>[2] [SciPy，cityblock，距离定义](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.cityblock.html)（查阅于 2026-12-26）

<a id="r3"></a>[3] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
