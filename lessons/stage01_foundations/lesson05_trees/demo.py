"""维度退化对照：同一分布下，随维度增加，最近邻与最远邻的距离差
越来越小，区域下界能排除的候选变少，剪枝失效。结果依赖分布，
随机均匀数据是教学样本，不是对所有数据的结论。"""

import numpy as np

for q in [1, 4.9]:
    best = 2
    lower = max(0, 5 - q)
    print("查询", q, "下界", round(lower, 2), "可剪枝", lower > best)

rng = np.random.default_rng(7)
n, queries = 2000, 20
for dim in [1, 2, 4, 8, 16, 32]:
    x = rng.random((n, dim))
    qs = rng.random((queries, dim))
    dist = np.sqrt(((x[None, :, :] - qs[:, None, :]) ** 2).sum(axis=2))
    ratios = dist.min(axis=1) / dist.max(axis=1)
    print("维度", dim, "最近/最远距离比均值", round(float(ratios.mean()), 3))
