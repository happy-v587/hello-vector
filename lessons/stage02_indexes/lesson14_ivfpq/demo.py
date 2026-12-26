x = [101.4, 101.1]
q, center = 101.1, 100
codes = [round(v - center) for v in x]
order = sorted(range(len(x)), key=lambda i: abs(q - center - codes[i]))
for count in [1, 2]:
    print(
        "候选",
        order[:count],
        "精排第一",
        min(order[:count], key=lambda i: abs(x[i] - q)),
    )
