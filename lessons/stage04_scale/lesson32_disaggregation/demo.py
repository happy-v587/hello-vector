objects = {"v1": ["A"]}
manifest = "v1"
old_reader = objects[manifest]
objects["v2"] = ["A", "B"]
assert len(objects["v2"]) == 2
manifest = "v2"
print("旧读者", old_reader, "新读者", objects[manifest])
for nodes in [1, 2, 4]:
    print(nodes, "冷节点，理想传输下限", nodes * 8 / 2, "秒")
