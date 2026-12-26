docs = ["故障转移", "主库恢复删除的表", "归档备份"]
queries = [("主库宕机恢复服务", 0), ("删除的表", 1), ("备份", 2)]
for expand in [False, True]:
    hits = 0
    for q, label in queries:
        text = "故障转移" if expand and "宕机" in q else q
        i = max(range(len(docs)), key=lambda j: len(set(text) & set(docs[j])))
        hits += i == label
        print(q, "→", docs[i])
    print("命中", hits, "/", len(queries))
