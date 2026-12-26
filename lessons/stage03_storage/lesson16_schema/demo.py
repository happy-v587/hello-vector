def validate(row):
    if not isinstance(row["version"], str) or len(row["vector"]) != 2:
        raise ValueError("版本必须为字符串，向量必须为二维")
    return row["id"]


for version in ["8.0", 8.0]:
    try:
        print("通过", validate({"id": 101, "version": version, "vector": [1, 0]}))
    except ValueError as error:
        print(error)
