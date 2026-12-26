"""第 15 课基准：共享数据（dataset.py）+ Faiss 五种索引的参数扫描。

等召回选型：先把每个算法的参数空间扫一遍（HNSW 的 efSearch、
IVF 的 nprobe、IVF-PQ 的精排预算），报告所有达到目标的配置，
再在同一召回门槛下比较延迟与资源。计时取多次重复的全体样本。
输出行格式固定，verify.py 会解析并校验确定的行为。"""

import platform
import resource
import subprocess
import sys
import time
from pathlib import Path

import faiss
import numpy as np
import psutil

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
from dataset import load  # noqa: E402

REPEATS = 3


def cpu_model():
    for cmd, hook in [
        (["sysctl", "-n", "machdep.cpu.brand_string"], None),
        (["lscpu"], lambda out: next(
            (l.split(":", 1)[1].strip() for l in out.splitlines()
             if l.startswith("Model name:")), "")),
    ]:
        try:
            out = subprocess.check_output(cmd, text=True).strip()
            model = hook(out) if hook else out
            if model:
                return model
        except Exception:
            continue
    return platform.processor() or "unknown"


def measure(idx, q, truth, k, cfg):
    """返回 (召回率, 延迟样本, QPS)。同一图/索引换参数，不重建。"""
    if "ef" in cfg:
        idx.hnsw.efSearch = cfg["ef"]
    elif "nprobe" in cfg:
        idx.nprobe = cfg["nprobe"]
    if "refine" in cfg:
        nprobe, max_codes, k_factor = cfg["refine"]
        sp = faiss.IndexRefineSearchParameters()
        sp.base_index_params = faiss.IVFPQSearchParameters(
            nprobe=nprobe, max_codes=max_codes)
        sp.k_factor = k_factor
        params = sp
    else:
        params = cfg.get("params")
    idx.search(q[:5], k, params=params) if params is not None else idx.search(q[:5], k)  # 预热
    times, hits = [], []
    start = time.perf_counter()
    for _ in range(REPEATS):
        for v in q:
            t = time.perf_counter()
            found = (
                idx.search(v[None, :], k, params=params)[1][0]
                if params is not None
                else idx.search(v[None, :], k)[1][0]
            )
            times.append((time.perf_counter() - t) * 1000)
            hits.append(found)
    elapsed = time.perf_counter() - start
    recall = np.mean([len(set(a) & set(b)) / k for a, b in zip(hits, truth)])
    return recall, times, len(q) * REPEATS / elapsed


def run(spec):
    faiss.omp_set_num_threads(1)
    x, q, truth = load()
    start = time.perf_counter()
    idx = faiss.index_factory(32, spec)
    idx.train(x)
    idx.add(x)
    build = time.perf_counter() - start
    size = len(faiss.serialize_index(idx))
    if spec == "HNSW16":
        configs = [(f"efSearch={ef}", dict(ef=ef)) for ef in (16, 32, 64, 128)]
    elif spec == "IVF32,PQ4x6,RFlat":
        configs = [
            (f"nprobe=32,k_factor={kf}", dict(refine=(32, 4096, kf)))
            for kf in (20, 1000)
        ]
    elif spec.startswith("IVF"):
        configs = [(f"nprobe={p}", dict(nprobe=p)) for p in (1, 8, 32)]
    else:
        configs = [("-", {})]
    for name, cfg in configs:
        recall, times, qps = measure(idx, q, truth, 10, cfg)
        if spec == "Flat":
            assert recall == 1, "Flat 必须召回全部近邻"
        rss = psutil.Process().memory_info().rss
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        if sys.platform != "darwin":
            peak *= 1024
        print(
            spec,
            name,
            f"{recall:.3f}",
            *(f"{v:.3f}" for v in np.percentile(times, [50, 95, 99])),
            round(qps),
            round(build * 1000),
            size,
            round(rss / 2**20, 1),
            round(peak / 2**20, 1),
            flush=True,
        )


if __name__ == "__main__":
    if len(sys.argv) > 1:
        run(sys.argv[1])
    else:
        print("Faiss", faiss.__version__, "NumPy", np.__version__,
              "CPU", cpu_model(), "repeats", REPEATS, flush=True)
        print(
            "index probe recall P50/P95/P99(ms) QPS build(ms) bytes RSS/peak(MiB)",
            flush=True,
        )
        for spec in ["Flat", "IVF32,Flat", "HNSW16", "PQ4x6", "IVF32,PQ4x6", "IVF32,PQ4x6,RFlat"]:
            subprocess.run([sys.executable, __file__, spec], check=True)
