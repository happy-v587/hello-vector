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


def render(source, pages, files, prefix, revision):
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
    destination.mkdir(parents=True, exist_ok=True)
    homepage_theme(destination)
    for path in sorted(pages):
        output = destination / page_path(path)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(render(path, pages, files, prefix, revision), encoding="utf-8")
    for path in sorted(files):
        output = destination / path
        output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / path, output)
    print(f"Built {len(pages)} pages and {len(files)} course assets")


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2].rstrip("/"))
