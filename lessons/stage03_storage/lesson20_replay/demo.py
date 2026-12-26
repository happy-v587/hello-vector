def recover(state, last, log):
    for line in log.splitlines(keepends=True):
        if not line.endswith("\n"):
            break
        number, key, value = line.split()
        n = int(number)
        if n <= last:
            continue
        if n != last + 1:
            raise ValueError("日志缺号")
        state[key] = value
        last = n
    return state, last


log = "21 A new\n22 B ok\n23 C unfin"
snapshot = recover({"A": "old"}, 20, log)
print(snapshot)
assert recover(*snapshot, log) == snapshot
