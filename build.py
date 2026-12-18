#!/usr/bin/env python3
"""Build blog writeup tĩnh: đọc writeups/**/*.md → site/**/*.html."""
from __future__ import annotations

import html
import os
import re
import shutil
import unicodedata
import zlib
from dataclasses import dataclass, field
from datetime import date, datetime, time, timezone
from email.utils import format_datetime
from pathlib import Path

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape
from pygments import highlight as pygments_highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import TextLexer, get_lexer_by_name
from pygments.util import ClassNotFound

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "writeups"
PAGES = ROOT / "pages"
TEMPLATES = ROOT / "templates"
STATIC = ROOT / "static"
OUT = ROOT / "site"

BASE = os.environ.get("SITE_BASE", "/writeups").rstrip("/")
ORIGIN = os.environ.get("SITE_ORIGIN", "https://quangtd719.github.io").rstrip("/")

SITE = {
    "name": "Quang",
    "description": "Writeup CTF web của Quang — recon, khai thác và ghi chú từ những challenge đã giải.",
    "tagline": "Ghi chép các challenge web đã giải: từ recon, dựng chain khai thác, đến flag cuối cùng.",
    "github": "https://github.com/Quangtd719",
    "profile": "https://quangtd719.pages.dev",
}

TONES = ["vermilion", "amber", "moss", "teal", "plum", "steel"]

LANG_LABELS = {
    "py": "python", "python": "python", "js": "javascript", "javascript": "javascript",
    "ts": "typescript", "sh": "bash", "bash": "bash", "shell": "bash", "zsh": "bash",
    "console": "bash", "txt": "text", "text": "text", "plaintext": "text",
    "html": "html", "css": "css", "json": "json", "yaml": "yaml", "yml": "yaml",
    "xml": "xml", "sql": "sql", "php": "php", "http": "http", "ini": "ini",
}

FM_RE = re.compile(r"\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)", re.S)
FENCE_RE = re.compile(
    r"^(?P<fence>`{3,}|~{3,})[ \t]*(?P<lang>[A-Za-z0-9_+.#-]*)[ \t]*\n"
    r"(?P<code>.*?)^(?P=fence)[ \t]*$",
    re.MULTILINE | re.DOTALL,
)
H1_RE = re.compile(r"\A\s*#\s+[^\n]*\r?\n+")


def url(path: str = "") -> str:
    path = path.lstrip("/")
    if not path:
        return f"{BASE}/" if BASE else "/"
    return f"{BASE}/{path}"


def abs_url(path: str = "") -> str:
    return ORIGIN + url(path)


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", str(text))
    text = text.encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return text or "item"


def split_front_matter(text: str) -> tuple[dict, str]:
    m = FM_RE.match(text)
    if not m:
        return {}, text
    try:
        meta = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError as exc:
        raise SystemExit(f"Front matter YAML lỗi: {exc}")
    if not isinstance(meta, dict):
        raise SystemExit("Front matter phải là YAML mapping")
    return meta, text[m.end():]


def cover_svg(variant: int) -> str:
    head = (
        '<svg class="post-cover__art" viewBox="0 0 240 160" fill="none" '
        'stroke="currentColor" stroke-width="1" aria-hidden="true">'
    )
    if variant == 0:
        inner = "".join(f'<circle cx="236" cy="152" r="{r}"/>' for r in (32, 58, 84, 110, 136))
    elif variant == 1:
        inner = "".join(f'<path d="M{x} 160 L240 {x - 80}"/>' for x in range(128, 233, 16))
    elif variant == 2:
        inner = "".join(
            f'<circle cx="{x}" cy="{y}" r="1.4" fill="currentColor" stroke="none"/>'
            for x in range(152, 236, 12)
            for y in range(18, 100, 12)
        )
    elif variant == 3:
        inner = "".join(
            f'<rect x="{104 + i * 13}" y="{40 - i * 4}" width="86" height="86" '
            f'transform="rotate({15 + i * 11} 148 84)"/>'
            for i in range(4)
        )
    elif variant == 4:
        inner = "".join(
            f'<path d="M{x} 160 V{h}"/>'
            for x, h in zip(range(146, 236, 10), (64, 96, 48, 112, 76, 128, 58, 104, 82))
        )
    else:
        inner = "".join(f'<path d="M136 {y} H236"/>' for y in range(20, 132, 14))
        inner += "".join(f'<path d="M{x} 18 V132" opacity=".35"/>' for x in (176, 208))
    return head + inner + "</svg>"


def render_codeblock(lang: str, code: str) -> str:
    raw = (lang or "").strip().lower()
    label = LANG_LABELS.get(raw, raw or "text")
    try:
        lexer = get_lexer_by_name(raw, stripnl=False, ensurenl=False) if raw else TextLexer()
    except ClassNotFound:
        lexer = TextLexer()
    body = pygments_highlight(code, lexer, HtmlFormatter(nowrap=True))
    if not body:
        body = html.escape(code)
    body = body[:-1] if body.endswith("\n") else body
    return (
        f'<div class="codeblock" data-lang="{html.escape(label)}">'
        '<button class="code-copy" type="button" aria-label="Sao chép đoạn mã">Copy</button>'
        f"<pre><code>{body}</code></pre></div>"
    )


def render_markdown(text: str) -> tuple[str, str, list]:
    blocks: list[str] = []

    def repl(match: re.Match) -> str:
        blocks.append(render_codeblock(match.group("lang") or "", match.group("code")))
        return f"\n\n@@CODEBLOCK{len(blocks) - 1}@@\n\n"

    text = FENCE_RE.sub(repl, text)
    md = markdown.Markdown(
        extensions=["toc", "tables", "footnotes", "attr_list", "md_in_html", "sane_lists"],
        extension_configs={"toc": {"toc_depth": "2-3", "permalink": False}},
    )
    body = md.convert(text)
    body = re.sub(r"<p>@@CODEBLOCK(\d+)@@</p>", lambda m: blocks[int(m.group(1))], body)
    body = re.sub(r"@@CODEBLOCK(\d+)@@", lambda m: blocks[int(m.group(1))], body)
    toc_html = render_toc(md.toc_tokens)
    return body, toc_html, md.toc_tokens


def render_toc(tokens: list) -> str:
    if not tokens:
        return ""

    def walk(items: list) -> str:
        out = ["<ul>"]
        for t in items:
            cls = f"toc__item toc__item--h{t.get('level', 2)}"
            out.append(
                f'<li class="{cls}"><a href="#{t["id"]}">{html.escape(t["name"])}</a>'
                f'{walk(t.get("children") or [])}</li>'
            )
        out.append("</ul>")
        return "".join(out)

    return walk(tokens)


@dataclass
class Post:
    source: Path
    title: str
    ctf: str
    ctf_slug: str
    date: date
    tags: list[str]
    summary: str
    flag: str
    slug: str
    order: int
    content: str = ""
    toc_html: str = ""
    path: str = ""
    date_display: str = ""
    date_short: str = ""
    date_iso: str = ""
    year: int = 0
    reading_time: int = 1
    tone: str = "vermilion"
    cover_svg: str = ""
    number_str: str = ""
    search_text: str = ""


@dataclass
class Event:
    name: str
    slug: str
    posts: list[Post] = field(default_factory=list)


@dataclass
class Tag:
    name: str
    slug: str
    posts: list[Post] = field(default_factory=list)

    @property
    def count(self) -> int:
        return len(self.posts)


def load_posts() -> list[Post]:
    posts: list[Post] = []
    if not SRC.exists():
        return posts
    for path in sorted(SRC.rglob("*.md")):
        if path.name.startswith("_"):
            continue
        rel = path.relative_to(SRC)
        if len(rel.parts) < 2:
            raise SystemExit(f"Writeup phải nằm ở writeups/<ctf-slug>/<challenge-slug>.md: {rel}")
        ctf_slug = rel.parts[0]
        slug = path.stem
        meta, body = split_front_matter(path.read_text(encoding="utf-8"))

        raw_date = meta.get("date") or date.today()
        if isinstance(raw_date, datetime):
            d = raw_date.date()
        elif isinstance(raw_date, str):
            d = date.fromisoformat(raw_date)
        else:
            d = raw_date

        tags = meta.get("tags") or []
        if isinstance(tags, str):
            tags = [t.strip() for t in tags.split(",")]
        tags = [str(t).strip().lower() for t in tags if str(t).strip()]

        body = H1_RE.sub("", body, count=1)
        content, toc_html, _ = render_markdown(body)

        summary = str(meta.get("summary") or meta.get("description") or "").strip()
        if not summary:
            m = re.search(r"<p>(.*?)</p>", content, re.S)
            summary = re.sub(r"<[^>]+>", "", m.group(1)).strip() if m else ""

        words = len(re.findall(r"\w+", re.sub(r"<[^>]+>", " ", content)))
        posts.append(
            Post(
                source=path,
                title=str(meta.get("title") or slug),
                ctf=str(meta.get("ctf") or ctf_slug.replace("-", " ").title()),
                ctf_slug=ctf_slug,
                date=d,
                tags=tags,
                summary=summary,
                flag=str(meta.get("flag") or ""),
                slug=slug,
                order=int(meta.get("order") or 0),
                content=content,
                toc_html=toc_html,
                date_display=d.strftime("%d.%m.%Y"),
                date_short=d.strftime("%d.%m"),
                date_iso=d.isoformat(),
                year=d.year,
                reading_time=max(1, round(words / 190)),
            )
        )

    posts.sort(key=lambda p: (-p.date.toordinal(), p.order, p.title.lower()))
    for i, p in enumerate(posts):
        p.number_str = f"{i + 1:02d}"
        p.path = f"posts/{p.ctf_slug}/{p.slug}/"
        h = zlib.crc32(p.slug.encode("utf-8"))
        p.tone = TONES[h % len(TONES)]
        p.cover_svg = cover_svg((h // 11) % 6)
        p.search_text = " ".join([p.title, p.ctf, p.summary, " ".join(p.tags)]).lower()
    return posts


def build_taxonomies(posts: list[Post]) -> tuple[list[Event], list[Tag]]:
    events: dict[str, Event] = {}
    tags: dict[str, Tag] = {}
    for p in posts:
        ev = events.setdefault(p.ctf_slug, Event(name=p.ctf, slug=p.ctf_slug))
        ev.posts.append(p)
        for tag in p.tags:
            slug = slugify(tag)
            t = tags.setdefault(slug, Tag(name=tag, slug=slug))
            if p not in t.posts:
                t.posts.append(p)

    event_list = sorted(
        events.values(),
        key=lambda e: (-e.posts[0].date.toordinal(), e.name.lower()),
    )
    tag_list = sorted(tags.values(), key=lambda t: (-t.count, t.name.lower()))
    return event_list, tag_list


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    posts = load_posts()
    events, tags = build_taxonomies(posts)

    env = Environment(
        loader=FileSystemLoader(TEMPLATES),
        autoescape=select_autoescape(["html", "xml"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.globals.update(url=url, abs_url=abs_url, site=SITE, tag_slug=slugify)

    recent = posts[:4]
    top_tags = tags[:12]
    updated = f"{posts[0].date.month:02d}/{posts[0].date.year}" if posts else ""
    common = dict(recent=recent, top_tags=top_tags, posts=posts, updated=updated)

    def write(rel: str, content: str) -> None:
        dest = OUT / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding="utf-8")

    # Static assets
    for item in STATIC.iterdir():
        dest = OUT / item.name
        if item.is_dir():
            shutil.copytree(item, dest)
        else:
            shutil.copy2(item, dest)

    # Home
    write(
        "index.html",
        env.get_template("home.html").render(nav="home", **common),
    )

    # Posts
    for i, p in enumerate(posts):
        newer = posts[i - 1] if i > 0 else None
        older = posts[i + 1] if i + 1 < len(posts) else None
        write(
            f"{p.path}index.html",
            env.get_template("post.html").render(
                nav="events", post=p, newer=newer, older=older, **common
            ),
        )

    # Events
    write(
        "events/index.html",
        env.get_template("events.html").render(nav="events", events=events, **common),
    )
    for ev in events:
        write(
            f"events/{ev.slug}/index.html",
            env.get_template("event.html").render(nav="events", event=ev, **common),
        )

    # Tags
    write(
        "tags/index.html",
        env.get_template("tags.html").render(nav="tags", tags=tags, **common),
    )
    for t in tags:
        write(
            f"tags/{t.slug}/index.html",
            env.get_template("tag.html").render(nav="tags", tag=t, **common),
        )

    # Archive
    years: dict[int, list[Post]] = {}
    for p in posts:
        years.setdefault(p.year, []).append(p)
    archive = [{"year": y, "posts": ps} for y, ps in sorted(years.items(), reverse=True)]
    write(
        "archive/index.html",
        env.get_template("archive.html").render(nav="archive", archive=archive, **common),
    )

    # About page
    about_path = PAGES / "about.md"
    if about_path.exists():
        meta, body_md = split_front_matter(about_path.read_text(encoding="utf-8"))
        page_content, _, _ = render_markdown(body_md)
        page = {
            "title": str(meta.get("title") or "Giới thiệu"),
            "summary": str(meta.get("summary") or SITE["description"]),
            "content": page_content,
        }
        write(
            "about/index.html",
            env.get_template("page.html").render(nav="about", page=page, **common),
        )

    # 404
    write("404.html", env.get_template("404.html").render(nav="", **common))

    # Feed + sitemap + robots
    feed_posts = []
    for p in posts:
        dt = datetime.combine(p.date, time(tzinfo=timezone.utc))
        feed_posts.append(
            dict(
                post=p,
                link=abs_url(p.path),
                pub_date=format_datetime(dt),
            )
        )
    write(
        "feed.xml",
        env.get_template("feed.xml").render(feed_posts=feed_posts, **common),
    )

    routes = [("", None)] + [(p.path, p.date_iso) for p in posts]
    routes += [("events/", None)] + [(f"events/{e.slug}/", None) for e in events]
    routes += [("tags/", None)] + [(f"tags/{t.slug}/", None) for t in tags]
    routes += [("archive/", None), ("about/", None)]
    write(
        "sitemap.xml",
        env.get_template("sitemap.xml").render(routes=routes, **common),
    )
    write(
        "robots.txt",
        f"User-agent: *\nAllow: /\nSitemap: {abs_url('sitemap.xml')}\n",
    )

    print(f"Built {len(posts)} posts, {len(events)} events, {len(tags)} tags → {OUT}")


if __name__ == "__main__":
    main()
