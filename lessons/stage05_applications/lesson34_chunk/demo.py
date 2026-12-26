"""固定窗口切分：只返回起止行号与文本，不打印；主入口负责演示。"""


def chunks(lines, size, overlap):
    if not 0 <= overlap < size:
        raise ValueError("窗口必须前进")
    for start in range(0, len(lines), size - overlap):
        end = min(start + size, len(lines))
        yield start, end, lines[start:end]
        if end == len(lines):
            break


def chunk_keys(doc, version, lines, size, overlap):
    """把切分结果编成可定位来源的键：文档 ID、版本、起止行。"""
    return [
        (f"{doc}:v{version}:L{start + 1}-{end}", text)
        for start, end, text in chunks(lines, size, overlap)
    ]


if __name__ == "__main__":
    for key, lines in chunk_keys(
        "manual",
        1,
        ["概览", "主库", "复制", "适用8.0", "故障转移", "检查", "恢复", "附录"],
        4,
        1,
    ):
        print(key, lines)
