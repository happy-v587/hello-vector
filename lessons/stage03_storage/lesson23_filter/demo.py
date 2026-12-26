"""过滤式向量搜索：选择性、候选预算、图“经过/返回”两个集合。"""

versions = ["5.7", "8.0", "5.7", "8.0"]
allowed = [v == "8.0" for v in versions]
ranked = list(range(4))
print("位图", "".join(str(int(v)) for v in allowed))
print("先取再筛", [i for i in ranked[:2] if allowed[i]])
print("先筛再取", [i for i in ranked if allowed[i]][:2])

# 反例 1：选择性 1/2，固定扩大两倍仍不够
versions8 = ["5.7", "8.0", "5.7", "8.0", "5.7", "5.7", "8.0", "8.0"]
allowed8 = [v == "8.0" for v in versions8]
ranking = [0, 2, 4, 5, 1, 3, 6, 7]  # 符合条件的位置在末尾四个
budget = 4  # 目标前二的两倍
print("选择性", sum(allowed8), "/", len(allowed8))
print("符合条件的位置在末尾，预算", budget, "先取再筛",
      [i for i in ranking[:budget] if allowed8[i]][:2])
print("先筛再取", [i for i in ranking if allowed8[i]][:2])

# 反例 2：图节点“可以经过”与“可以返回”是两个集合
graph_paths = {0: [1], 1: [2], 2: [3]}  # 1 可以经过（通往 3），但本身不可返回
returnable = {0, 3}
for node in [1, 3]:
    print("节点", node, "可经过", node in graph_paths[0] or any(node in v for v in graph_paths.values()),
          "可返回", node in returnable)
