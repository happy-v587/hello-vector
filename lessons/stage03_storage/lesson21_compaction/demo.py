"""可见版本选择与实际压实分开演示。

段是 (key, version, distance) 记录列表，distance 为 None 表示删除标记。
全量压实可以丢弃最新版本是删除标记的键；只合并一部分段时不能丢，
因为未参与合并的段里可能还有更旧版本需要被遮住。"""


def visible(rows):
    latest = {}
    for key, version, distance in sorted(rows, key=lambda r: r[1]):
        latest[key] = distance
    return {k: d for k, d in latest.items() if d is not None}


def compact(segments, names, partial=False):
    """合并指定段：按主键留最新版本。全量合并（覆盖全部段）时，
    最新版本是删除标记的键可以直接丢弃；部分合并必须保留。"""
    merged = {}
    for name in names:
        for key, version, distance in segments[name]:
            if key not in merged or version > merged[key][0]:
                merged[key] = (version, distance)
    if not partial:
        merged = {k: v for k, v in merged.items() if v[1] is not None}
    return [(key, v, d) for key, (v, d) in sorted(merged.items())]


if __name__ == "__main__":
    segments = {
        "seg1": [("A", 1, 1), ("B", 2, 3)],
        "seg2": [("A", 3, 9)],
        "seg3": [("A", 4, None)],  # 删除标记
    }
    rows = [r for s in segments.values() for r in s]
    print("三条记录时可见", visible(rows[:3]))
    print("加上删除标记后可见", visible(rows))
    all_names = list(segments)
    print("全量压实前", all_names, sum(len(segments[n]) for n in all_names), "条记录")
    print("全量压实后", compact(segments, all_names), "A 的删除标记已覆盖全部旧版本，可丢弃")
    partial = compact(segments, ["seg1", "seg2"], partial=True)
    print("只合并 seg1+seg2", partial)
    print(
        "部分合并不碰 seg3 的删除标记：它仍要遮住 seg1/seg2 里的旧 A，不能丢"
    )
    assert visible(partial) == {"A": 9, "B": 3}
    assert visible(compact(segments, all_names)) == {"B": 3}
