for n in [10**8, 10**9]:
    row = 768 * 4 + 64 * 4 + 24
    replicas, fraction = 2, 0.1
    disk = n * row * replicas
    ram = n * (96 + row * fraction) * replicas
    print(
        n,
        "两副本磁盘 GB",
        disk / 1e9,
        "内存 GB",
        round(ram / 1e9, 2),
        "额外重建一份磁盘 GB",
        n * row / 1e9,
    )
