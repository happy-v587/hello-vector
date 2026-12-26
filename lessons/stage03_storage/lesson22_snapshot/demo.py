from threading import Event, Lock, Thread

lock, ready, published = Lock(), Event(), Event()
current = {"A": 1, "B": 1}


def reader():
    with lock:
        snapshot = current
    ready.set()
    published.wait()
    print("旧读者", snapshot)


thread = Thread(target=reader)
thread.start()
ready.wait()
with lock:
    current = {"A": 2, "B": 2}
published.set()
thread.join()
print("新读者", current)
