import resource
import subprocess
import sys
import time

import faiss
import numpy as np
import psutil


def run(spec):
    faiss.omp_set_num_threads(1)
    rng = np.random.default_rng(42)
    x, q = [rng.random((n, 32), dtype=np.float32) for n in (4096, 200)]
    truth = np.array([np.argsort(((x - v) ** 2).sum(1))[:10] for v in q])
    start = time.perf_counter()
    idx = faiss.index_factory(32, spec)
    idx.train(x)
    idx.add(x)
    build = time.perf_counter() - start
    size = len(faiss.serialize_index(idx))
    for probe in [1, 8, 32] if spec.startswith("IVF") else [0]:
        if probe:
            idx.nprobe = probe
        idx.search(q[:5], 10)
        times, hits = [], []
        start = time.perf_counter()
        for v in q:
            t = time.perf_counter()
            hits.append(idx.search(v[None, :], 10)[1][0])
            times.append((time.perf_counter() - t) * 1000)
        elapsed = time.perf_counter() - start
        recall = np.mean([len(set(a) & set(b)) / 10 for a, b in zip(hits, truth)])
        if spec == "Flat":
            assert recall == 1
        rss = psutil.Process().memory_info().rss
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        if sys.platform != "darwin":
            peak *= 1024
        print(
            spec,
            probe,
            f"{recall:.3f}",
            *(f"{v:.3f}" for v in np.percentile(times, [50, 95, 99])),
            round(len(q) / elapsed),
            round(build * 1000),
            size,
            round(rss / 2**20, 1),
            round(peak / 2**20, 1),
        )


if __name__ == "__main__":
    if len(sys.argv) > 1:
        run(sys.argv[1])
    else:
        print("Faiss", faiss.__version__, "NumPy", np.__version__, flush=True)
        print(
            "index probe recall P50/P95/P99(ms) QPS build(ms) bytes RSS/peak(MiB)",
            flush=True,
        )
        for spec in ["Flat", "IVF32,Flat", "HNSW16", "PQ4x6", "IVF32,PQ4x6"]:
            subprocess.run([sys.executable, __file__, spec], check=True)
