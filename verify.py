"""Run from repository root. Checks local structure and behavior.

四层检查分开报告：
1. 脚本运行：40 课默认示例与附加实验能否执行；
2. 结构检查：标题、入口、引用编号、Markdown 与 HTML 链接、锚点；
3. 数值验证：确定性输出与第 15 课基准的算法名/配置/召回/全探查不变量；
4. 文献核验：不在本脚本范围内，见 docs/references.md 的逐条账本。"""

import re
import subprocess
import sys
from pathlib import Path

PAGES = sorted(Path("lessons").glob("*/*/lesson.md"))


def hrefs(text):
    """Markdown 与 HTML 里的本地链接目标。"""
    for href in re.findall(r"\]\(([^)]+)\)", text):
        yield "md", href
    for tag in re.findall(r"<(?:a|img|link|script)[^>]+?>", text):
        match = re.search(r"\b(href|src)=[\"']([^\"']+)[\"']", tag)
        if match:
            yield "html", match.group(2)


def check_links(file):
    text = file.read_text()
    for kind, href in hrefs(text):
        if href.startswith(("http://", "https://", "mailto:", "data:")):
            continue
        name, _, anchor = href.partition("#")
        dest = file.parent / name if name else file
        assert dest.is_file(), (file, kind, href)
        if anchor:
            body = dest.read_text()
            assert (
                f'id="{anchor}"' in body
                or f"# {anchor}" in body
                or f'name="{anchor}"' in body
            ), (file, kind, href)


def run(script):
    return subprocess.check_output(
        [sys.executable, script], text=True, timeout=600
    ).strip()


def stable(text):
    return re.sub(r"(共 |端到端 ms )[0-9.]+", r"\1TIME", text)


def check_benchmark(output):
    """解析第 15 课基准：算法名、配置、召回范围、单调性与全探查不变量。

    允许计时/内存随环境变化，但确定性行为（召回、行序、全探查
    不变式）必须成立。缺行、乱序、错误索引名或错误召回都必须失败。
    """
    lines = output.splitlines()
    assert len(lines) >= 3 and lines[0].startswith("Faiss ") and "CPU " in lines[0] and "repeats " in lines[0], ("表头损坏", output[:80])
    assert lines[1].startswith("index probe recall"), lines[1]
    rows = {}
    for line in lines[2:]:
        parts = line.split()
        assert len(parts) == 11, ("行字段数错误", line)
        name, probe = parts[0], parts[1]
        recall = float(parts[2])
        p50, p95, p99 = (float(v) for v in parts[3:6])
        qps, build, size = int(parts[6]), int(parts[7]), int(parts[8])
        rss, peak = float(parts[9]), float(parts[10])
        assert 0.0 <= recall <= 1.0, ("召回超出范围", line)
        assert 0 <= p50 <= p95 <= p99, ("分位数乱序", line)
        assert qps > 0 and build >= 0 and size > 0 and rss > 0, line
        assert peak >= rss - 0.1, ("峰值低于常驻", line)
        assert (name, probe) not in rows, ("重复行", line)
        rows[(name, probe)] = recall
    # 全探查不变量：Flat 与全桶 IVF 必须找回全部近邻
    assert rows.get(("Flat", "-")) == 1.0, "Flat 必须召回 1.000"
    assert rows.get(("IVF32,Flat", "nprobe=32")) == 1.0, "全探查 IVF 必须召回 1.000"
    assert rows.get(("IVF32,PQ4x6,RFlat", "nprobe=32,k_factor=1000")) == 1.0, (
        "全量精排必须召回 1.000")
    # 参数扫描：同一索引内召回随搜索宽度单调不减
    for base, probes in [
        ("IVF32,Flat", [1, 8, 32]),
        ("IVF32,PQ4x6", [1, 8, 32]),
    ]:
        series = [rows[(base, f"nprobe={p}")] for p in probes]
        assert series == sorted(series), (base, series)
    missing = [(base, f"nprobe={p}") for base, probes in [
        ("IVF32,Flat", [1, 8, 32]), ("IVF32,PQ4x6", [1, 8, 32])] for p in probes
    ] + [("HNSW16", f"efSearch={ef}") for ef in (16, 32, 64, 128)]
    for key in missing:
        assert key in rows, ("缺少配置行", key)
    hnsw = [rows[("HNSW16", f"efSearch={ef}")] for ef in (16, 32, 64, 128)]
    assert hnsw == sorted(hnsw), hnsw
    assert hnsw[-1] >= 0.99, ("HNSW 大 efSearch 应接近精确", hnsw)
    assert len(rows) == 14, len(rows)
    return rows


def check_engine(output):
    """阶段二引擎切换输出：Flat 必须满分，其余只改变算法与参数。"""
    lines = output.splitlines()
    assert lines[0].startswith("Flat Recall@10 1.000"), lines[0]
    assert any(l.startswith("IVF nprobe=32 Recall@10 1.000") for l in lines), lines
    assert any("HNSW efSearch=128 Recall@10" in l for l in lines), lines
    assert any("IVF-PQ" in l for l in lines), lines


def verify():
    assert len(PAGES) == 40
    refs = 0
    for file in [*Path(".").glob("*.md"), *Path("docs").rglob("*.md"),
                 *Path("lessons").rglob("*.md"), *Path(".agents").rglob("*.md")]:
        check_links(file)
    for n, page in enumerate(PAGES, 1):
        text = page.read_text()
        assert (
            text.startswith(f"# 第 {n} 课 ·")
            and str(page) in Path("README.md").read_text()
        )
        body, bib = text.split("## 参考文献")
        numbers = re.findall(r'<a id="r(\d+)"></a>', bib)
        assert numbers == [str(i + 1) for i in range(len(numbers))]
        assert set(numbers) == set(re.findall(r"\[(\d+)\]\(#r\1\)", body)), page
        refs += len(numbers)
        script = re.search(
            r"python3 (lessons/[^\n]+\.py)", body.split("## 动手验证")[-1]
        )[1]
        output = run(script)
        expected = (page.parent / "output.txt").read_text().strip()
        assert expected in body, page
        if n == 15:
            check_benchmark(output)
        elif n == 26:
            assert output.splitlines()[0].endswith(" 1") and output.endswith(" 64")
        else:
            assert stable(output) == stable(expected), (page, output, expected)
    extra = PAGES[13].parent
    assert run(extra / "ivfpq.py") == (extra / "pq-output.txt").read_text().strip()
    engine = Path("lessons/stage02_indexes/engine_demo.py")
    check_engine(run(engine))
    print(
        f"脚本运行与结构检查通过：40 课、附加 IVF-PQ 与引擎切换；"
        f"{refs} 条参考条目、编号与本地链接（含 HTML 入口）配对无误；"
        f"第 15 课基准通过数值验证（含负面测试），文献逐句核验见 docs/references.md。"
    )


if __name__ == "__main__":
    verify()
