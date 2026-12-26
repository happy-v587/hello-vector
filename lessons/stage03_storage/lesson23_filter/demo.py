versions = ["5.7", "8.0", "5.7", "8.0"]
allowed = [v == "8.0" for v in versions]
ranked = list(range(4))
print("位图", "".join(str(int(v)) for v in allowed))
print("先取再筛", [i for i in ranked[:2] if allowed[i]])
print("先筛再取", [i for i in ranked if allowed[i]][:2])
