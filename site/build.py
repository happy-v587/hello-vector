"""Build the GitHub Pages course from the repository's tracked content."""

import re
import shutil
import subprocess
import sys
from collections import Counter
from html import escape
from pathlib import Path
from urllib.parse import quote, unquote, urljoin, urlsplit, urlunsplit
from urllib.request import urlopen

from bs4 import BeautifulSoup
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
HOME = "https://happy-v587.github.io/"
REPO = "https://github.com/happy-v587/hello-vector"
LANDING = Path("README.md")
ROOT_PAGES = {LANDING, Path("syllabus.md"), Path("results.md"), Path("models.md")}
MARKDOWN = MarkdownIt("gfm-like", {"linkify": False})
TEMPLATE = (ROOT / "site/page.html").read_text(encoding="utf-8")
ASSETS = {".svg", ".txt", ".png", ".jpg", ".jpeg", ".webp"}
STAGES = (
    "向量数据库基础",
    "向量索引算法",
    "向量数据库内核",
    "大规模向量数据库架构",
    "向量数据库应用",
)


def homepage_theme(destination):
    with urlopen(HOME, timeout=30) as response:
        homepage = BeautifulSoup(response.read(), "html.parser")
    stylesheet = next(
        link for link in homepage.select('link[rel="stylesheet"][href]')
        if urlsplit(link["href"]).path.startswith("/scss/main.min.")
    )
    url = urljoin(HOME, stylesheet["href"])
    if urlsplit(url).netloc != urlsplit(HOME).netloc:
        raise ValueError("Expected a stylesheet served by the personal site")
    with urlopen(url, timeout=30) as response:
        css = response.read().decode()
    # The theme's font and image paths are relative to its original stylesheet.
    css = re.sub(
        r"""url\(\s*(['"]?)([^)'"]+)\1\s*\)""",
        lambda match: f'url("{urljoin(url, match[2])}")',
        css,
    )
    (destination / "theme.css").write_text(css, encoding="utf-8")


def page_path(source):
    return Path("index.html") if source == LANDING else source.with_suffix(".html")


def course_index(pages):
    stages = {number: [] for number in range(1, len(STAGES) + 1)}
    for page in sorted(pages):
        match = re.fullmatch(r"lessons/stage(\d+)_\w+/lesson(\d+)_\w+/lesson\.md", page.as_posix())
        if match:
            stage, lesson = map(int, match.groups())
            title = next(token.content for token in MARKDOWN.parse(
                (ROOT / page).read_text(encoding="utf-8")
            ) if token.type == "inline")
            title = re.sub(r"^第\s*\d+\s*课\s*·\s*", "", title)
            stages[stage].append((page, f"{lesson:02d}", title))
    return stages


def course_navigation(source, prefix, stages):
    def link(path, label):
        current = ' aria-current="page"' if source == path else ""
        href = "/" if path == LANDING else f"/{quote(page_path(path).as_posix())}"
        return f'<a href="{prefix}{href}"{current}>{label}</a>'

    overview = ''.join(
        f"<li>{link(path, label)}</li>"
        for path, label in (
            (LANDING, "课程首页"),
            (Path("syllabus.md"), "课程大纲"),
            (Path("results.md"), "实验报告"),
            (Path("models.md"), "本地模型实战"),
        )
    )
    groups = []
    for stage, label in enumerate(STAGES, start=1):
        lessons = stages[stage]
        expanded = (source == LANDING and stage == 1) or any(
            source.parent == path.parent for path, _, _ in lessons
        )
        state = " open" if expanded else ""
        labels = (
            (path, f'<span class="lesson-number">{number}</span><span>{escape(title)}</span>')
            for path, number, title in lessons
        )
        rows = ''.join(
            f"<li>{link(path, title)}</li>" for path, title in labels
        )
        groups.append(
            f'<details class="course-stage"{state}><summary>{escape(label)}</summary>'
            f'<ul>{rows}</ul></details>'
        )
    return f'<ul class="course-overview">{overview}</ul>{"".join(groups)}'


def page_outline(content):
    headings = content.select("h2[id], h3[id]")
    if not headings:
        return ""
    links = ''.join(
        f'<li class="outline-{heading.name}"><a href="#{quote(heading["id"])}">'
        f'{escape(heading.get_text())}</a></li>'
        for heading in headings
    )
    return (
        '<aside class="course-outline"><nav aria-label="本页目录">'
        f'<h2>本页目录</h2><ul>{links}</ul></nav></aside>'
    )


def render(source, pages, files, prefix, revision, stages):
    content = BeautifulSoup(MARKDOWN.render((ROOT / source).read_text(encoding="utf-8")), "html.parser")
    if source == LANDING:
        cover = content.select_one('p:has(img[src="docs/images/hello-vector.svg"])')
        if cover:
            cover.decompose()
        content.insert(0, content.new_tag("h1", string="Hello Vector"))
    counts = Counter()
    for heading in content.select("h1,h2,h3,h4,h5,h6"):
        slug = re.sub(r"[^\w\s-]", "", heading.get_text().lower()).replace(" ", "-")
        if slug and not heading.has_attr("id"):
            occurrence = counts[slug]
            counts[slug] += 1
            heading["id"] = f"{slug}-{occurrence}" if occurrence else slug

    for element in content.select("a[href], img[src]"):
        attr = "href" if element.name == "a" else "src"
        url = urlsplit(element[attr])
        if url.scheme or url.netloc or not url.path or url.path.startswith("/"):
            continue
        target = (ROOT / source.parent / unquote(url.path)).resolve().relative_to(ROOT)
        if target in pages:
            path = f"{prefix}/{quote(page_path(target).as_posix())}"
        elif target in files:
            path = f"{prefix}/{quote(target.as_posix())}"
        else:
            kind = "tree" if (ROOT / target).is_dir() else "blob"
            path = f"{REPO}/{kind}/{revision}/{quote(target.as_posix())}"
        element[attr] = urlunsplit(("", "", path, url.query, url.fragment))

    for diagram in content.select("pre > code.language-mermaid"):
        diagram.parent.replace_with(content.new_tag("pre", attrs={"class": "mermaid"}, string=diagram.get_text()))
    for table in content.select("table"):
        table["class"] = [*table.get("class", []), "table"]
        table.wrap(content.new_tag("div", attrs={"class": "table-responsive"}))

    first_heading = content.find("h1")
    title = first_heading.get_text() if first_heading else "Hello Vector"
    title = title if source == LANDING else f"{title} | Hello Vector"
    return (TEMPLATE.replace("@BASE@", prefix).replace("@TITLE@", escape(title))
            .replace("@NAVIGATION@", course_navigation(source, prefix, stages))
            .replace("@OUTLINE@", page_outline(content))
            .replace("@CONTENT@", str(content)))


def main(destination, prefix):
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode()
    paths = {Path(name) for name in tracked.split("\0") if name}
    pages = {
        path for path in paths
        if path in ROOT_PAGES or (path.suffix == ".md" and path.parts[0] in {"docs", "lessons"})
    }
    files = {
        path for path in paths
        if path.parts[0] in {"docs", "lessons"}
        and path.suffix in ASSETS
    }
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    stages = course_index(pages)
    destination.mkdir(parents=True, exist_ok=True)
    homepage_theme(destination)
    for path in sorted(pages):
        output = destination / page_path(path)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(render(path, pages, files, prefix, revision, stages), encoding="utf-8")
    for path in sorted(files):
        output = destination / path
        output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / path, output)
    print(f"Built {len(pages)} pages and {len(files)} course assets")


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2].rstrip("/"))
