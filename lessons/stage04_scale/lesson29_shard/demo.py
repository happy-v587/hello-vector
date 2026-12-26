from collections import Counter

ids = range(12)
print("取模", Counter(i % 3 for i in ids))
print("范围", Counter(i // 4 for i in ids))
print("三片变四片，迁移 ID", [i for i in ids if i % 3 != i % 4])
print("同一租户", Counter(7 % 3 for i in ids))
