"""分片路由：取模与范围两种分片键，以及安全搬迁的四个阶段。

安全搬迁不是“算完新归属就切换”：先保留旧路由继续服务，复制
数据期间新写入走双写，切换后验证，最后才下线旧路由。这里只
演示时序，不是任一产品的迁移实现。"""

from collections import Counter

ids = range(12)
print("取模", Counter(i % 3 for i in ids))
print("范围", Counter(i // 4 for i in ids))
print("三片变四片，迁移 ID", [i for i in ids if i % 3 != i % 4])
print("同一租户", Counter(7 % 3 for i in ids))


def migrate():
    old_route = {i: i % 3 for i in ids}
    new_route = {i: i % 4 for i in ids}
    events = []
    events.append("阶段 1 旧路由继续服务，新写入仍按 i%3")
    events.append("阶段 2 复制要搬的记录到新片，同时双写新旧两片")
    events.append("阶段 3 切换路由为 i%4，读旧片的请求继续得到服务")
    events.append("阶段 4 核对无新写入依赖旧路由后，下线旧数据")
    moved = [i for i in ids if old_route[i] != new_route[i]]
    events.append(f"需要搬动的 ID {moved}（9/12），但不是一次性搬完")
    for line in events:
        print(line)


migrate()
