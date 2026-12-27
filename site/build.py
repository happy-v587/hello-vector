"""Stage the tracked course content and build it with Hugo."""

import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

SITE = Path(__file__).resolve().parent
ROOT = SITE.parent
OVERVIEW = {
    "syllabus.md": (1, "课程大纲"),
    "results.md": (30, "实验报告"),
    "models.md": (31, "本地模型实战"),
}
ASSETS = {".svg", ".txt", ".png", ".jpg", ".jpeg", ".webp"}
STAGES = (
    ("stage01_foundations", "向量数据库基础"),
    ("stage02_indexes", "向量索引算法"),
    ("stage03_storage", "向量数据库内核"),
    ("stage04_scale", "大规模向量数据库架构"),
    ("stage05_applications", "向量数据库应用"),
)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True)


def write_page(path, body, **metadata):
    path.parent.mkdir(parents=True, exist_ok=True)
    front_matter = json.dumps({"type": "docs", **metadata}, ensure_ascii=False)
    path.write_text(f"{front_matter}\n\n{body}", encoding="utf-8")


def title_anchor(title):
    slug = re.sub(r"[^\w\s-]", "", title.lower()).replace(" ", "-")
    return f'<span id="{slug}"></span>\n\n'


def stage_course(project):
    content = project / "content"
    landing = (ROOT / "README.md").read_text(encoding="utf-8")
    # The repository cover stays on GitHub. In the docs shell the page title
    # comes from front matter and the introductory links use Markdown hooks.
    intro, body = landing.split("## Hello Vector 是什么？", 1)
    intro = re.sub(r'<p align="center">\s*<img[^>]*>\s*</p>\s*', "", intro, count=1)
    intro = re.sub(r'<a href="([^"]+)">([^<]+)</a>', r'[\2](\1)', intro)
    intro = intro.replace('<p align="center">', "").replace("</p>", "").strip()
    write_page(content / "_index.md",
               f'{title_anchor("Hello Vector")}{intro}\n\n## Hello Vector 是什么？{body}',
               title="Hello Vector", layout="list")

    write_page(content / "lessons" / "_index.md", "", title="课程目录", weight=10)
    write_page(content / "docs" / "_index.md", "", title="课程账本", weight=40)
    for stage, (directory, title) in enumerate(STAGES, start=1):
        write_page(content / "lessons" / directory / "_index.md", "",
                   title=f"{stage} · {title}", weight=stage * 10)

    for name in filter(None, git("ls-files", "-z").split("\0")):
        source = Path(name)
        in_course = source.parts[0] in {"docs", "lessons"}
        if (in_course and source.suffix == ".md") or name in OVERVIEW:
            text = (ROOT / source).read_text(encoding="utf-8")
            heading, separator, remainder = text.partition("\n")
            if not heading.startswith("# ") or not separator:
                raise ValueError(f"Expected a top-level title in {source}")
            title = heading.removeprefix("# ").strip()
            lesson = re.search(r"/lesson(\d+)_", name)
            weight, link_title = OVERVIEW.get(name, (90, title))
            if lesson:
                weight = int(lesson[1]) * 2 + (source.name == "lab.md")
            write_page(content / source, title_anchor(title) + remainder.lstrip("\n"),
                       title=title, linkTitle=link_title, weight=weight,
                       url=f"/{source.with_suffix('.html').as_posix()}")
        elif in_course and source.suffix in ASSETS:
            target = project / "static" / source
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / source, target)

    data = project / "data"
    data.mkdir()
    (data / "course.json").write_text(json.dumps({
        "revision": git("rev-parse", "HEAD").strip(),
    }), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--base-url")
    args = parser.parse_args()
    with TemporaryDirectory(prefix="hello-vector-hugo-") as folder:
        project = Path(folder)
        for name in ("hugo.yaml", "go.mod", "go.sum"):
            shutil.copyfile(SITE / name, project / name)
        shutil.copytree(SITE / "layouts", project / "layouts")
        stage_course(project)
        command = ["hugo", "--minify", "--destination", str(args.destination.resolve())]
        if args.base_url:
            command.extend(["--baseURL", args.base_url])
        subprocess.run(command, cwd=project, check=True)


if __name__ == "__main__":
    main()
