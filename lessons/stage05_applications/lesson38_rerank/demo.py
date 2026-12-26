docs = ["恢复删除的表", "主库故障后恢复服务", "备份手册"]
for count in [1, 2, 3]:
    ranked = sorted(docs[:count], key=lambda d: "恢复服务" in d, reverse=True)
    print("候选", count, "第一名", ranked[0])
