"""Shared header for the static portfolio. Run this file to update navigation only."""
from pathlib import Path
import re

DIST = Path(__file__).resolve().parent / "dist"
BOOK = "https://mshams8.github.io/data-center-grid-integration/"


def header(path):
    path = path.lstrip("/")
    if path.endswith("/"):
        path += "index.html"
    root = "../" * path.count("/")
    home = root or "#home"
    active = {
        "research": "Research", "publications": "Publications",
        "learn": "Learning", "topics": "Learning",
    }.get(path.split("/")[0])
    if path.startswith("professional/"):
        active = "About" if path.endswith(("experience.html","biography.html")) else "Speaking"

    def current(label):
        if label != active:
            return ""
        mode = "page" if path in ("research/index.html", "publications/index.html",
                                  "professional/speaking.html") else "location"
        return f' aria-current="{mode}"'

    return f'''<header class="ms-header">
  <div class="ms-bar">
    <a class="ms-name" href="{home}" aria-label="Mohamed Shamseldein, home"><span class="ms-mark" aria-hidden="true">MS<span>.</span></span><span>Mohamed Shamseldein</span></a>
    <button class="ms-menu" aria-label="Portfolio menu" type="button" aria-expanded="false" aria-controls="ms-links" hidden><span>Menu</span><svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M3 5h18M3 12h18M3 19h18"/></svg></button>
    <nav id="ms-links" aria-label="Main navigation">
      <details>
        <summary{current("About")}>About</summary>
        <div>
          <a href="{root}#about">About Mohamed</a>
          <a href="{root}professional/biography.html">Biography and profiles</a>
          <a href="{root}professional/experience.html">Professional experience</a>
          <a href="{root}professional/speaking.html#awards">Awards and recognition</a>
          <a href="{root}#downloads">Résumé and CV</a>
        </div>
      </details>
      <a href="{root}research/"{current("Research")}>Research</a>
      <a href="{root}publications/"{current("Publications")}>Publications</a>
      <details>
        <summary{current("Learning")}>Learning</summary>
        <div>
          <a href="{root}learn/" data-goatcounter-click="learning-home">Learning overview</a>
          <a href="{root}tools/">Engineering tools</a>
          <a href="{root}research/data-centers/">Research hub</a>
          <a href="{root}challenges/">Monthly challenge</a>
          <a href="{root}collaborate/">Collaborate</a>
          <a href="{BOOK}" data-goatcounter-click="book-open">Read the book</a>
          <a href="{BOOK}course/" data-goatcounter-click="course-open">Explore the course</a>
          <a href="{BOOK}teach/" data-goatcounter-click="teach-open">Teach</a>
          <a href="{BOOK}labs/">Engineering labs</a>
          <a href="{root}learn/#lab">Grid connection lab</a>
          <a href="{root}topics/">Technical guides</a>
          <a href="{root}learn/videos.html">Video library</a>
        </div>
      </details>
      <a href="{root}professional/speaking.html"{current("Speaking")}>Speaking</a>
      <a href="{root}#contact">Contact</a>
    </nav>
    <a class="ms-book" href="{BOOK}" data-goatcounter-click="book-open">Free book <span aria-hidden="true">↗</span></a>
  </div>
</header>'''


def assets(path):
    base = "../" * path.count("/") + "assets/"
    return (f'<link rel="stylesheet" href="{base}navigation.css">'
            f'<script defer src="{base}navigation.js"></script>')


def refresh():
    for page in DIST.rglob("*.html"):
        path = page.relative_to(DIST).as_posix()
        before = page.read_text(encoding="utf-8")
        html, count = re.subn(r"<header\b[^>]*>.*?</header>", lambda _: header(path),
                              before, count=1, flags=re.S)
        if not count:
            raise ValueError(f"No page header in {path}")
        if "assets/navigation.css" not in html:
            html = html.replace("</head>", assets(path) + "</head>", 1)
        if html != before:
            page.write_text(html, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    refresh()
