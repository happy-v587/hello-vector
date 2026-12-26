"""先演示不安全的交错：读者中途看到 A1/B2（从未发布过的组合）。
再演示锁 + 不可变视图：旧读者整个扫描都看到自己拿到的那份。"""

from threading import Event, Lock, Thread

lock, ready, published = Lock(), Event(), Event()
current = {"A": 1, "B": 1}


def unsafe_reader():
    """无锁版本：读完 A 再读 B，中间写者把两者都换成 2。"""
    a = current["A"]
    published.wait()  # 写者此时已把 A、B 都改成 2
    b = current["B"]
    print("不安全读者", {"A": a, "B": b}, "← 拼出了从未发布过的组合")


def reader():
    with lock:
        snapshot = current  # 不可变视图：之后只读这份旧字典
    ready.set()
    published.wait()
    print("旧读者", snapshot)


if __name__ == "__main__":
    thread = Thread(target=unsafe_reader)
    thread.start()
    with lock:
        current = {"A": 2, "B": 2}
    published.set()
    thread.join()

    # 重置事件，演示安全版本
    published.clear()
    ready.clear()
    thread = Thread(target=reader)
    thread.start()
    ready.wait()
    with lock:
        current = {"A": 3, "B": 3}
    published.set()
    thread.join()
    print("新读者", current)
