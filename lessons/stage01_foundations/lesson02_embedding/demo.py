concepts = [("故障转移", "宕机"), ("备份", "归档")]


def encode(text):
    return [int(any(word in text for word in group)) for group in concepts]


for text in ["主库宕机", "故障转移", "定时归档"]:
    print(text, encode(text))
