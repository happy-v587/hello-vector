"""重放状态表：快照基线、逐行重放、幂等与半条记录。

日志规则（换行提交、缺号报错、幂等、尾部截断）是本课教学协议，
不是 LevelDB 的 Table Format 协议，正文引用已按此更正。"""


def recover(state, last, log, trace=False):
    for line in log.splitlines(keepends=True):
        if not line.endswith("\n"):
            if trace:
                print("尾部半条", repr(line), "→ 丢弃，停下")
            break
        number, key, value = line.split()
        n = int(number)
        if n <= last:
            if trace:
                print(n, key, value, "→ 已包含，跳过（幂等）")
            continue
        if n != last + 1:
            raise ValueError("日志缺号")
        state[key] = value
        last = n
        if trace:
            print(n, key, value, "→ 状态", dict(state), "基线", last)
    return state, last


if __name__ == "__main__":
    snapshot = ({"A": "old"}, 20)
    log = "21 A new\n22 B ok\n23 C unfin"
    print("快照", snapshot[0], "基线序号", snapshot[1])
    recovered = recover(dict(snapshot[0]), snapshot[1], log, trace=True)
    print("恢复结果", recovered)
    print("再重放一遍")
    again = recover(*recovered, log, trace=True)
    assert again == recovered
