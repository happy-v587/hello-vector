"""Run from repository root. Checks local structure and behavior, not scholarly validity."""

import re
import subprocess
import sys
from pathlib import Path


def check_links(file):
    for href in re.findall(r"\]\(([^)]+)\)", file.read_text()):
        if href.startswith(("http://", "https://")):
            continue
        name, _, anchor = href.partition("#")
        dest = file.parent / name if name else file
        assert dest.is_file(), (file, href)
        if anchor:
            text = dest.read_text()
            assert f'id="{anchor}"' in text or f"# {anchor}" in text, (file, href)


def run(script):
    return subprocess.check_output(
        [sys.executable, script], text=True, timeout=180
    ).strip()


def stable(text):
    return re.sub(r"(共 |端到端 ms )[0-9.]+", r"\1TIME", text)


def verify():
    pages = sorted(Path("lessons").glob("*/*/lesson.md"))
    assert len(pages) == 40
    refs = 0
    for file in [*Path(".").glob("*.md"), *Path("lessons").rglob("*.md")]:
        check_links(file)
    for n, page in enumerate(pages, 1):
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
        script = re.search(r"python3 (lessons/[^\n]+\.py)", body)[1]
        output = run(script)
        expected = (page.parent / "output.txt").read_text().strip()
        assert expected in body, page
        if n == 15:
            assert len(output.splitlines()) == 11
            assert output.splitlines()[2].split()[2] == "1.000"
        elif n == 26:
            assert output.splitlines()[0].endswith(" 1") and output.endswith(" 64")
        else:
            assert stable(output) == stable(expected), (page, output, expected)
    extra = pages[13].parent
    assert run(extra / "ivfpq.py") == (extra / "pq-output.txt").read_text().strip()
    print(f"40 课与附加 IVF-PQ 运行通过，{refs} 条参考条目、编号和本地链接检查通过。")


if __name__ == "__main__":
    verify()
