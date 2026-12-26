from math import ceil

cached = {0, 1}
order = [0, 1, 2, 3, 4, 5, 6, 7]
for width in [1, 2, 4]:
    reads = [i for i in order if i not in cached]
    batches = [reads[i : i + width] for i in range(0, len(reads), width)]
    assert len(batches) == ceil(len(reads) / width)
    print("W", width, "批次", batches, "模拟读取轮数", len(batches))
