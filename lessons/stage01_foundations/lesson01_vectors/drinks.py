preference = [2, 1]  # 先写甜度，再写酸度
menu = {
    "柠檬茶": [2, 5],
    "茉莉茶": [3, 1],
    "百香果茶": [5, 5],
}

from math import sqrt

results = []
for name, taste in menu.items():
    sweet_diff = taste[0] - preference[0]
    sour_diff = taste[1] - preference[1]
    distance = sqrt(sweet_diff * sweet_diff + sour_diff * sour_diff)
    results.append((distance, name))

results.sort()
for distance, name in results:
    print(f"{name} 距离 {distance:.2f}")
print("推荐", results[0][1])
