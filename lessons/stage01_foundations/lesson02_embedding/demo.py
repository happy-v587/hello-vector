"""同一对文本，先比较字面，再试着比较主题。"""

words = ["主库", "宕机", "故障转移"]


def by_word(text):
    return [int(word in text) for word in words]


def overlap(left, right):
    # 两个位置都为 1 时，这一列才计 1 分。
    return sum(a * b for a, b in zip(left, right, strict=True))


def by_topic(text):
    recovery = "宕机" in text or "故障转移" in text
    backup = "备份" in text or "归档" in text
    return [int(recovery), int(backup)]


if __name__ == "__main__":
    question = "主库宕机"
    title = "故障转移"
    print("按词记录", words)
    for text in [question, title, "主库故障转移"]:
        print(text, by_word(text))
    print("原题共同词数", overlap(by_word(question), by_word(title)))
    print("换标题后共同词数", overlap(by_word(question), by_word("主库故障转移")))
    print("按主题记录", ["恢复服务", "日常备份"])
    for text in [question, title, "定时归档", "主库无法连接"]:
        print(text, by_topic(text))
    print("原题共同主题数", overlap(by_topic(question), by_topic(title)))
