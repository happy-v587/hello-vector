"""verify.py 的负面测试：损坏的输出必须让校验失败。

覆盖第 15 课基准（缺行、乱序、错误召回、乱码）与链接检查
（HTML img/a 入口缺失）。这些测试本身不修改仓库文件。"""

import tempfile
import unittest
from pathlib import Path

import verify

GOOD = """Faiss 1.16.1 NumPy 2.4.2 CPU Apple M4 repeats 3
index probe recall P50/P95/P99(ms) QPS build(ms) bytes RSS/peak(MiB)
Flat - 1.000 0.011 0.012 0.013 89314 2 524333 52.9 52.9
IVF32,Flat nprobe=1 0.207 0.003 0.003 0.005 328842 4 561547 55.2 55.2
IVF32,Flat nprobe=8 0.690 0.006 0.007 0.007 158690 4 561547 56.4 56.4
IVF32,Flat nprobe=32 1.000 0.014 0.016 0.017 69835 4 561547 56.4 56.4
HNSW16 efSearch=16 0.784 0.007 0.009 0.010 129169 62 1113786 55.8 55.8
HNSW16 efSearch=32 0.912 0.013 0.015 0.016 77416 62 1113786 57.1 57.1
HNSW16 efSearch=64 0.981 0.024 0.027 0.028 40955 62 1113786 57.1 57.1
HNSW16 efSearch=128 0.998 0.052 0.055 0.058 19108 62 1113786 57.1 57.1
PQ4x6 - 0.252 0.020 0.022 0.024 48681 1795 20566 52.9 52.9
IVF32,PQ4x6 nprobe=1 0.156 0.004 0.005 0.006 238576 1794 57780 53.6 53.6
IVF32,PQ4x6 nprobe=8 0.261 0.009 0.010 0.011 110621 1794 57780 54.9 54.9
IVF32,PQ4x6 nprobe=32 0.283 0.024 0.026 0.026 41952 1794 57780 54.9 54.9
IVF32,PQ4x6,RFlat nprobe=32,k_factor=20 0.897 0.047 0.050 0.052 21355 1794 582154 54.1 54.1
IVF32,PQ4x6,RFlat nprobe=32,k_factor=1000 1.000 0.507 0.534 0.540 1963 1794 582154 55.4 55.4"""


def with_row(output, old, new):
    return output.replace(old, new)


class TestVerifyNegative(unittest.TestCase):
    def test_good_passes(self):
        verify.check_benchmark(GOOD)

    def test_missing_row_fails(self):
        broken = "\n".join(GOOD.splitlines()[:5])  # 只剩 Flat 与两行 IVF
        with self.assertRaises(AssertionError):
            verify.check_benchmark(broken)

    def test_wrong_flat_recall_fails(self):
        broken = with_row(GOOD, "Flat - 1.000", "Flat - 0.999")
        with self.assertRaises(AssertionError):
            verify.check_benchmark(broken)

    def test_full_probe_invariant_fails(self):
        broken = with_row(
            GOOD, "IVF32,Flat nprobe=32 1.000", "IVF32,Flat nprobe=32 0.500"
        )
        with self.assertRaises(AssertionError):
            verify.check_benchmark(broken)

    def test_nonmonotonic_fails(self):
        broken = with_row(GOOD, "HNSW16 efSearch=64 0.981", "HNSW16 efSearch=64 0.500")
        with self.assertRaises(AssertionError):
            verify.check_benchmark(broken)

    def test_wrong_name_fails(self):
        broken = with_row(GOOD, "HNSW16 efSearch=16", "HNSW32 efSearch=16")
        with self.assertRaises(AssertionError):
            verify.check_benchmark(broken)

    def test_garbage_fails(self):
        for bad in ["BROKEN 1\nBROKEN 64", "乱码输出", ""]:
            with self.assertRaises(AssertionError):
                verify.check_benchmark(bad)

    def test_link_check_covers_html(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "page.md"
            page.write_text(
                '<img src="missing.svg">\n<a href="missing.md">x</a>\n'
                '[ok](real.md)\n'
            )
            (Path(tmp) / "real.md").write_text("# t")
            with self.assertRaises(AssertionError):
                verify.check_links(page)

    def test_link_check_anchor(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "page.md"
            page.write_text("[x](real.md#no-such-anchor)\n")
            (Path(tmp) / "real.md").write_text("# t\n<a id=\"r1\"></a>")
            with self.assertRaises(AssertionError):
                verify.check_links(page)


if __name__ == "__main__":
    unittest.main()
