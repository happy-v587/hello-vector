# 第 26 课 · 为什么把 HNSW 直接放到磁盘上可能很慢？

[首页](../../../README.md) · [大纲](../../../syllabus.md) · [上一课](../lesson25_capacity/lesson.md) · [下一课](../lesson27_vamana/lesson.md)

## 取 4 字节为什么会牵动一整页？

把图的邻居编号想成书中的页码。要等读完第一页才知道下一页在哪，访问之间有依赖。若从页内只取 4 字节，而一次未命中按 4096 字节读入，模型中的读放大就是 1024 倍。真实读取粒度取决于布局和系统。[1](#r1)[2](#r2)

### 映射文件和常驻内存有何区别？

mmap 把文件区域映射到进程地址空间。能用下标访问不代表每次访问都已命中内存。顺序扫描可能重复使用同一页，随机跳转则可能不断触及新页。NVMe 可以利用多个队列处理并发请求，异步提交可让独立读取重叠，但无法消除下一地址未知的依赖。[3](#r3)[2](#r2)[1](#r1)

下面创建一个临时文件。两组查询各读 64 个字节，比较涉及的逻辑页数。写入已经可能预热缓存，所以实验不把触页数当成物理 I/O 次数。[3](#r3)

## 动手验证

在项目根目录运行[本课代码](demo.py)。环境见[复现实验](../../../README.md#复现实验)。本课手算、图表和实验数据均为教学构造，演示结果见 [4](#r4)。

```sh
python3 lessons/stage04_scale/lesson26_io/demo.py
```

```text
步长 1 逻辑页 1
步长 16384 逻辑页 64
```

把步长从一页减到半页，预测触页数。下一课从图的连接方式减少依赖跳数。

## 参考文献

<a id="r1"></a>[1] [Subramanya 等，DiskANN，NeurIPS 2019，§2–3、算法 1–3](https://papers.nips.cc/paper_files/paper/2019/file/09853c7fb1d3f8ee67a61b6bf4a7f8e6-Paper.pdf)（查阅于 2026-12-26）

<a id="r2"></a>[2] [Linux Kernel，Multi-Queue Block IO Queueing Mechanism，Operation](https://docs.kernel.org/block/blk-mq.html)（查阅于 2026-12-26）

<a id="r3"></a>[3] [Linux man-pages，mmap(2)，DESCRIPTION](https://man7.org/linux/man-pages/man2/mmap.2.html)（查阅于 2026-12-26）

<a id="r4"></a>[4] 本课实验 · [demo.py](demo.py) · [运行记录](output.txt) · 复现命令见上文。
