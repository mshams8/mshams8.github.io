"""Build the static publication catalogue from publications.json using Python 3.10+."""
from html import escape as esc
import json
import argparse
import build_learning as learning
import build_portfolio as portfolio
from pathlib import Path
import site_header
import publication_links
from shutil import copyfile

BASE = "https://mshams8.github.io/"
ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
PUB = DIST / "publications"
SITE = "Mohamed Shamseldein"
RECORDS = json.loads((ROOT / "publications.json").read_text(encoding="utf-8"))
for record in RECORDS:
    if record["slug"] == learning.PAPER:
        record.update(source=f"Illustrated web edition {learning.BOOK_ED} · {learning.PAGES} pages",
                      online=learning.RELEASE["date"])
        if learning.D:
            record["doi"] = learning.D
GROUPS = {
    "Books": ("Book",),
    "Journal and magazine articles": ("Journal article", "Magazine article"),
    "Conference papers": ("Conference paper",),
    "Book chapters": ("Book chapter",),
    "Doctoral thesis": ("Doctoral thesis",),
    "Accepted manuscripts and preprints": ("Accepted manuscript", "Preprint"),
    "Patent applications": ("Patent application",),
}

def write(path, text):
    path.write_text("\n".join(line.rstrip() for line in text.strip().splitlines()) + "\n", encoding="utf-8")

def schema(data):
    value = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    return f'<script type="application/ld+json">{value}</script>'

def url(r):
    return BASE + "publications/" + r["slug"] + ".html"

def document(title, desc, canonical, head, body):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} | {SITE}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{BASE}assets/social.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:image" content="{BASE}assets/social.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta property="og:type" content="{'website' if canonical.endswith('/') else 'article'}">
<link rel="icon" href="../assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="../assets/styles.css?v=20261031-3">
<link rel="stylesheet" href="../assets/publications.css">
<link rel="stylesheet" href="../assets/learning.css?v=1">
{head}
<script defer src="../assets/statistics.js?v=2"></script>
{site_header.assets(canonical.removeprefix(BASE))}</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
{site_header.header(canonical.removeprefix(BASE))}
<main class="library-wrap" id="main" tabindex="-1">
{body}
</main>
<footer class="library-wrap library-footer">
  <a href="../">Home</a><a href="../#contact">Contact</a>
  <a href="../downloads/Mohamed-Shamseldein-Academic-CV.pdf?v=20261207" data-goatcounter-click="download-academic-cv" download>Academic CV</a>
  <a href="../#site-statistics" class="stats-info" hidden>Visitor privacy</a>
</footer>
</body>
</html>"""

def metadata(r):
    kind = r["kind"]
    if kind == "Book":
        tags = {"title":r["title"],"author":"Shamseldein, Mohamed","publication_date":learning.RELEASE["date"].replace("-","/"), "doi":learning.D,
                "publisher":SITE, "language":"en","pdf_url":learning.B+"Data-Center-Grid-Integration.pdf"}
        return "\n".join(f'<meta name="citation_{k}" content="{esc(v)}">' for k,v in tags.items() if v) + "\n" + schema({"@context":"https://schema.org",**learning.BOOK})
    work_type = {"Doctoral thesis": "Thesis", "Book chapter": "Chapter",
                 "Patent application": "CreativeWork", "Magazine article": "Article"}.get(kind, "ScholarlyArticle")
    work = {"@context": "https://schema.org", "@type": work_type, "url": url(r),
            "name": r["title"], "headline": r["title"], "inLanguage": "en",
            "description": r["summary"], "creativeWorkStatus": kind if kind in
            ("Accepted manuscript","Preprint","Patent application") else "Published"}
    people = []
    for author in r["authors"]:
        person = {"@type": "Person", "name": author}
        if "Shamseldein" in author or "El-Dein" in author:
            person["@id"] = BASE + "#author"
            person["url"] = BASE
        people.append(person)
    work["author"] = people
    if r.get("url"):
        work["sameAs"] = r["url"]
    if r.get("year"):
        work["datePublished"] = r.get("online", r["year"])
    if kind in ("Journal article", "Magazine article", "Book chapter"):
        work["isPartOf"] = {"@type":"Book" if kind == "Book chapter" else "Periodical", "name":r["source"]}
    if "doi" in r:
        work["identifier"] = {"@type":"PropertyValue","propertyID":"DOI","value":r["doi"]}
    if "pdf" in r:
        work["encoding"] = {"@type":"MediaObject","contentUrl":BASE+"publications/"+r["pdf"],"encodingFormat":"application/pdf"}
    if kind in ("Patent application", "Accepted manuscript"):
        return schema(work)
    tags = [("title",r["title"])] + [("author",a) for a in r["authors"]]
    tags.extend([("publication_date", r["year"]), ("language","en")])
    if kind == "Conference paper":
        tags.append(("conference_title",r["source"]))
    elif kind in ("Journal article", "Magazine article"):
        tags.append(("journal_title",r["source"]))
    elif kind == "Doctoral thesis":
        tags.append(("dissertation_institution",r["source"]))
    elif kind == "Book chapter":
        tags.append(("inbook_title",r["source"]))
    if "pages" in r:
        tags.extend(zip(["firstpage","lastpage"], r["pages"]))
    for key in ("volume", "issue", "doi"):
        if key in r:
            tags.append((key,r[key]))
    if "pdf" in r:
        tags.append(("pdf_url", BASE+"publications/"+r["pdf"]))
    return "\n".join(f'<meta name="citation_{key}" content="{esc(value)}">' for key,value in tags) + "\n" + schema(work)

def source_links(r):
    links = []
    if "pdf" in r:
        links.append((r["pdf"],"Read PDF · 10 pages","download-calgary-10502"))
    if "url" in r:
        label = {"Patent application":"View application", "Doctoral thesis":"Read thesis at Waterloo",
                 "Preprint":"Read preprint on arXiv"}.get(r["kind"],"View publication")
        if "pdf" in r:
            label = "CIGRE proceedings"
        elif "cse.cigre.org" in r["url"]:
            label = "Read full article at CIGRE"
        elif "ieeexplore" in r["url"]:
            label = "Read on IEEE Xplore"
        links.append((r["url"],label,"source-"+r["slug"]))
    if "preprint" in r:
        links.append((r["preprint"],"Earlier preprint on arXiv","preprint-"+r["slug"]))
    if not links:
        return ""
    buttons = []
    for i,(href,label,event) in enumerate(links):
        style = "button button-dark" if i == 0 else "secondary-link"
        buttons.append(f'<a class="{style}" href="{esc(href)}" data-goatcounter-click="{event}">{label}</a>')
    return '<div class="source-links">' + " ".join(buttons) + "</div>"

def detail(r):
    if r["kind"] == "Book":
        return document(r["title"],r["summary"],url(r),metadata(r),learning.book_detail())
    year = " · " + r["year"] if r["year"] else ""
    if r.get("online") and r["year"] != r["online"][:4]:
        year += " issue · Online " + r["online"][:4]
    doi = f'<p class="identifier">DOI {esc(r["doi"])}</p>' if "doi" in r else ""
    heading = "Abstract" if r.get("pdf") else "Research summary"
    body = f"""
<article class="study">
  <p class="eyebrow">{esc(r['kind'] + year)}</p>
  <h1>{esc(r['title'])}</h1>
  <p class="byline">{esc(" · ".join(r['authors']))}</p>
  <p class="venue">{esc(r['source'])}</p>
  {source_links(r)}
  <section><h2>{heading}</h2><p>{esc(r['summary'])}</p></section>
  <section class="citation"><h2>Citation</h2><p>{esc(r['citation'])}</p>{doi}</section>
  {learning.related(r["slug"])}
  {program_context(r["slug"])}
  <a class="secondary-link" href="./">← Browse all publications</a>
</article>"""
    return document(r["title"],r["summary"][:235].rsplit(" ",1)[0]+"…" if len(r["summary"])>235 else r["summary"],url(r),metadata(r),body)

def program_context(slug):
    matches = [(f"../research/{key}.html", p.title) for key,p in portfolio.PROGRAMS.items() if slug in p.evidence]
    topics = [(f"../topics/{key}.html", t.title) for key,t in portfolio.TOPICS.items() if slug == t.paper]
    if not matches and not topics:
        return ""
    return "<section><h2>Engineering context</h2>"+portfolio.links(matches+topics)+"</section>"

def featured_book(r):
    slug = esc(r["slug"])
    doi = esc(r["doi"])
    return f"""<li class="pub-feature" data-keywords="{esc(' '.join(r['authors']))} {doi} Book {r['year']}">
  <a class="pub-cover" href="{slug}.html" aria-label="View Data Center Grid Integration book details">
    <figure>
      <b>Data Center<br>Grid Integration</b>
      <img src="../assets/campus-cutaway.webp" alt="Data center cutaway showing the grid intake, UPS, server racks, rooftop cooling and standby generators." width="1536" height="1024">
      <figcaption>Mohamed Shamseldein</figcaption>
    </figure>
  </a>
  <div class="pub-feature-copy">
    <div class="pub-tag">Featured book · {r['year']}</div>
    <h3><a href="{slug}.html">{esc(r['title'])}</a></h3>
    <p>Edition {learning.BOOK_ED} · {learning.PAGES} pages · {learning.EXPERIMENTS}&nbsp;interactive&nbsp;experiments · Free access</p>
    <p class="pub-doi"><a href="https://doi.org/{doi}" data-goatcounter-click="current-archive">DOI {doi}</a></p>
    <div class="pub-actions">
      <a href="{learning.B}" data-goatcounter-click="book-open">Read book</a>
      <a href="{learning.B}Data-Center-Grid-Integration.pdf" data-goatcounter-click="book-pdf" download>Download PDF</a>
      <a href="{learning.C}" data-goatcounter-click="course-open">Interactive course</a>
      <a href="{slug}.html#cite" data-goatcounter-click="book-cite">Cite</a>
    </div>
  </div>
</li>"""


def catalogue(records):
    groups, options = [], []
    for group,kinds in GROUPS.items():
        items = [r for r in records if r["kind"] in kinds]
        items.sort(key=lambda r:r["year"], reverse=True)
        options.append(f'<option>{esc(group)}</option>')
        rows = []
        for r in items:
            if r["slug"] == learning.PAPER:
                rows.append(featured_book(r))
                continue
            subtitle = r["source"]
            if r["kind"] in ("Accepted manuscript", "Preprint", "Patent application"):
                subtitle = r["kind"] + " · " + subtitle
            rows.append(f"""<li data-keywords="{esc(' '.join(r['authors'])+' '+r.get('doi',''))}">
  <span>{r['year'] or 'Accepted'}</span>
  <div><h3><a href="{r['slug']}.html">{esc(r['title'])}</a></h3>
  <p>{esc(subtitle)}</p></div>
</li>""")
        groups.append(f'<section class="collection"><h2>{esc(group)}</h2><ul>' + "\n".join(rows) + "</ul></section>")
    head = schema({"@context":"https://schema.org","@type":"CollectionPage","name":"Publications",
                   "url":BASE+"publications/","mainEntity":{"@type":"ItemList","itemListElement":[
                       {"@type":"ListItem","position":i,"url":url(r),"name":r["title"]}
                       for i,r in enumerate(records,1)]}})
    head += '\n<link rel="stylesheet" href="../assets/featured-book.css"><script defer src="../assets/catalogue.js"></script>'
    body = f"""
<div class="catalogue">
<h1>Publications</h1>
<div class="library-links">
  <a href="../downloads/Mohamed-Shamseldein-Publications.txt?v={publication_links.publication_date():%Y%m%d}" data-goatcounter-click="download-publications" download>Download publication list</a>
  <a href="https://scholar.google.com/citations?user=W94On5EAAAAJ&amp;hl=en">Google Scholar ↗</a>
</div>
<div id="filters" hidden>
  <label>Search publications<input type="search" placeholder="Title, author, year or DOI" id="query"></label>
  <label>Publication type<select id="kind"><option value="">All types</option>{''.join(options)}</select></label>
  <p role="status" id="matches"></p>
</div>
{''.join(groups)}
</div>"""
    return document("Publications","Browse power system engineering research by Mohamed Shamseldein, with article summaries, citations and links to published work.",BASE+"publications/",head,body)

if __name__ == "__main__":
    assert len({r["slug"] for r in RECORDS}) == len(RECORDS)
    PUB.mkdir(exist_ok=True)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--next-learning", action="store_true",
                        help="Use the coordinated next-edition book links in an isolated private build.")
    args = parser.parse_args()
    learning.build(RECORDS, portfolio.knowledge_resources(True))
    program_urls = portfolio.build(RECORDS)
    for record in RECORDS:
        if "pdf" in record:
            copyfile(DIST / "downloads" / record["pdf"], PUB / record["pdf"])
        write(PUB / (record["slug"] + ".html"), detail(record))
    write(PUB / "index.html", catalogue(RECORDS))
    publication_links.sync(write=True)
    urls = [BASE, BASE+"publications/", BASE+"learn/", BASE+"learn/videos.html"] + [url(r) for r in RECORDS]
    # Include one URL per public full-text file, using the Scholar citation URL.
    urls.extend(program_urls)
    urls.append(BASE+"professional/biography.html")
    urls.extend(BASE+"publications/"+r["pdf"] for r in RECORDS if "pdf" in r)
    rows = "\n".join(f"  <url><loc>{esc(link)}</loc></url>" for link in urls)
    write(DIST / "sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+rows+'\n</urlset>')

    import build_resources
    build_resources.update()
