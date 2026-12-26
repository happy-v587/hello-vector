truth = list("ABCD")
for got in ["ACEF", "DCBA"]:
    print(got, "Recall@4", len(set(got) & set(truth)) / len(truth))
print("估算读取秒数", 10_000_000 * 768 * 4 / 60e9)
