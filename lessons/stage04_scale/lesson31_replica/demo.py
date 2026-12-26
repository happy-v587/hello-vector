"""副本事件时序：写确认、复制、失联与切换。

三副本 A(主)、B、C。多数派确认 = 写入成功；读旧副本仍可能看到
旧值；A 失联后只能从 B/C 里选新的合法主。本例只展示时序与版本
差异，没有运行选主协议。[教学时序]"""


def timeline(write_version, confirmations, leader_down, read_replica):
    events = []
    a, b, c = 7, 7, 7  # 三个副本的版本
    events.append(f"初始 A/B/C 版本 {a}/{b}/{c}")
    a = write_version
    events.append(f"A 写入版本 {a}，向 B、C 复制")
    if "B" in confirmations:
        b = a
    if "C" in confirmations:
        c = a
    events.append(
        f"确认来自 {sorted(confirmations)}，多数派 {'成立' if len(confirmations) >= 2 else '不成立'}，"
        f"是否回复成功 {'是' if len(confirmations) >= 2 else '否'}"
    )
    events.append(f"此时版本 A/B/C = {a}/{b}/{c}")
    if leader_down == "A":
        events.append("A 失联，剩余副本 B/C")
    events.append(
        f"读 {read_replica} 得到版本 "
        f"{locals()[read_replica.lower()] if read_replica != 'A' or leader_down != 'A' else '不可用'}"
    )
    return events


if __name__ == "__main__":
    for leader_down in ["A"]:
        for read in ["C", "B"]:
            for event in timeline(8, ["B"], leader_down, read):
                print(event)
            print("---")
    for event in timeline(8, ["B", "C"], "A", "C"):
        print(event)
