"""阶段二共享基准数据与精确答案。

生成参数固定（4096 行 × 32 维，200 次查询，K=10，种子 42），
结果保存到 data.npz。第 15 课的 Faiss 对照与 engine 的索引切换
都读同一份数据，精确答案由 Flat 全扫给出。[教学构造]"""

from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "data.npz"


def make():
    rng = np.random.default_rng(42)
    x, q = [rng.random((n, 32), dtype=np.float32) for n in (4096, 200)]
    truth = np.array([np.argsort(((x - v) ** 2).sum(1))[:10] for v in q])
    return x, q, truth


if __name__ == "__main__":
    x, q, truth = make()
    np.savez(DATA, x=x, q=q, truth=truth)
    print("已保存", DATA, "x", x.shape, "q", q.shape, "truth", truth.shape)


def load():
    if not DATA.exists():
        raise FileNotFoundError(f"先运行 {__file__} 生成共享数据")
    data = np.load(DATA)
    return data["x"], data["q"], data["truth"]
