"""存算分离发布流程：构建 → 校验 → 发布清单 → 节点装载 → 就绪。

校验失败必须保留旧清单；新节点装载完成前不进入路由；共享带宽
决定同时冷启动的传输下限。老读者继续用旧视图直到引用释放。
[教学流程，不是任一产品的逐行实现]"""


def publish(objects, manifest, candidate, validate):
    """发布候选文件集：校验通过才切换清单，失败保留旧清单。"""
    result = validate(candidate)
    if not result:
        print("校验失败，保留旧清单", manifest, "新节点仍读", objects[manifest])
        return manifest
    version = f"v{int(manifest[1:]) + 1}"
    objects[version] = candidate
    print("校验通过，发布", version, "清单从", manifest, "切换到", version)
    return version


def load_and_serve(objects, manifest, nodes, data_per_node):
    ready, loading = [], list(nodes)
    for node in nodes:
        ready.append(node)
        loading.remove(node)
        print("节点", node, "装载", objects[manifest], "就绪；路由内", ready, "装载中", loading)
    total = len(nodes) * data_per_node
    print("全部就绪后共享链路传输下限", total / 2, "秒（8 GB/节点，链路 2 GB/s）")


if __name__ == "__main__":
    objects = {"v1": ["A"]}
    manifest = "v1"
    old_reader = objects[manifest]
    manifest = publish(objects, manifest, ["A", "坏索引"], lambda files: all(f != "坏索引" for f in files))
    manifest = publish(objects, manifest, ["A", "B"], lambda files: len(files) == 2)
    load_and_serve(objects, manifest, ["node1", "node2"], 8)
    print("旧读者视图", old_reader, "不受发布影响")
