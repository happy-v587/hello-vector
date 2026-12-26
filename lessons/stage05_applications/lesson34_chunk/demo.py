def chunks(lines, size, overlap):
    if not 0 <= overlap < size:
        raise ValueError("窗口必须前进")
    for start in range(0, len(lines), size - overlap):
        end = min(start + size, len(lines))
        yield f"manual:v1:L{start + 1}-{end}", lines[start:end]
        if end == len(lines):
            break


for key, lines in chunks(
    ["概览", "主库", "复制", "适用8.0", "故障转移", "检查", "恢复", "附录"], 4, 1
):
    print(key, lines)
