# 第 9 课实验 · 把查询移过分界线

[原理与源码依据](lesson.md#参考文献) · [实验代码](search.py) · [测试](test_search.py)

固定中心 2 和 8。先在数轴上画出 0、1、4、5.1、9、10，再画分界线 5。按行号从 0 开始编号。[1](lesson.md#参考文献)

| 查询 | 精确前两名 ID | 只查最近桶的 ID | 交集占比 |
|---|---|---|---|
|4.9|3、2|2、1|1/2|
|5.2|3、2|3、4|1/2|
|8.5|4、5|4、5|2/2|

以上为教学数据手算。逐次修改 search.py 主入口的 q，比较 nprobe=1 和 2。运行测试前恢复 q=4.9。[2](output.txt)

```sh
python3 lessons/stage02_indexes/lesson09_ivf/search.py
python3 -m unittest -v lessons/stage02_indexes/lesson09_ivf/test_search.py
```

## 参考文献

[1] [第 9 课引用的 Faiss 实现与文档](lesson.md#参考文献)

[2] [实验脚本](search.py)与[默认参数记录](output.txt)
