for q in [1, 4.9]:
    best = 2
    lower = max(0, 5 - q)
    print("查询", q, "下界", round(lower, 2), "可剪枝", lower > best)
