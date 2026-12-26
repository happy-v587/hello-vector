# 第 24 课实验 · 单机服务故障测试

[原理与引用](lesson.md#参考文献) · [服务代码](service.py) · [回归测试](test_service.py)

## 预测与手算

遮住 output.txt。子进程写入 A、更新 A、插入 B、删除 B 后异常退出。预测重开后的可见行与序号；再预测“第二个 Service 对象打开同一目录”的结果。

<details class="orca-details">
<summary>核对答案</summary>

可见行只剩 A=(2,0)，序号 4。同进程双开被目录锁拒绝，打印“目录已被另一个服务打开”。checkpoint 后再写 10 行并 flush：两个段文件，压实后一个段。

</details>

## 单变量修改

1. 把 `checkpoint` 里的“先替换快照、再截断日志”交换顺序，在纸上标出风险窗口。
2. 把 `search` 的默认 k 改成 0，运行 `test_invalid_query`，确认校验失败。

## 反例与迁移

1. 手动往 WAL 追加一条同序号不同内容的记录，确认恢复时报“日志冲突”。
2. 迁移：第 39 课的[知识库](../../stage05_applications/lesson39_rag/rag.py)用同一服务存四维主题向量与原文元数据，运行它的测试观察同一套恢复语义在应用层生效。

```sh
python3 lessons/stage03_storage/lesson24_service/service.py
python3 -m unittest -v lessons.stage03_storage.lesson24_service.test_service
python3 -m unittest -v lessons.stage05_applications.lesson39_rag.test_rag
```
