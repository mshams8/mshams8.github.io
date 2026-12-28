"""Generate the reviewed public directory and practice pages. No network access."""
import csv, json, re
from html import escape as e
from pathlib import Path
from site_header import DIST, header, assets

ROOT = DIST.parent
BASE = "https://mshams8.github.io/"
BOOK = "/data-center-grid-integration/"
pages = {
    "tools": ("Engineering tools", "Find a tool for your grid study", "Choose a study and the access you have. Each entry links to the official documentation and a related exercise you can run in your browser."),
    "research/data-centers": ("Research hub", "Data center grid research", "Read the public evidence behind a connection study. Follow each source to a related chapter and worked example."),
    "challenges": ("Monthly challenge", "Make a connection decision", "Choose one record to request, make a recommendation and check your reasoning. The featured case rotates monthly. All six are available for practice."),
    "collaborate": ("Collaborate", "Work with Mohamed", "Propose a classroom trial, contribute an open model or suggest a research question about data center grid integration.")
}
def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text('utf8') != text:
        path.write_text(text, encoding="utf8", newline="\n")

def lesson(ch, lab):
    n=int(lab[:2])
    link=f'models/{n}.html#guide' if n>40 else f'experiments/{lab}/'
    return f'<a href="{BOOK}chapter-{int(ch):02}.html">Chapter {ch}</a><a href="{BOOK}{link}">Lab {n:02} guide →</a>'

def directory(key):
    tools = key=="tools"
    with (ROOT/'resources.psv').open(encoding='utf8') as f:
        rows=[r for r in csv.DictReader(f,delimiter='|') if r['collection']==key]
    def select(field,label):
        choices=''.join(f'<option>{e(v)}</option>' for v in sorted({r[field] for r in rows}))
        return f'<label>{label}<select name="{field}"><option value="">All</option>{choices}</select></label>'
    intro = ('Model references describe behavior implemented in a simulator. Check the host software licence separately. '
             f'<a href="{BOOK}models/">Compare five live models →</a>' if tools else
             f'<a href="{BOOK}requirements/compare/">Compare international sources</a> · <a href="{BOOK}events.html">Field cases</a> · <a href="{BOOK}research-library.html">Research library</a>')
    result=f'''<div class="context">{intro}</div><form id="filter" hidden role="search">
    <label>Search by keyword<input type="search" name="q" placeholder="{'Try PSCAD or storage' if tools else 'Try recovery or planning'}"></label>
    {select('topic','Study' if tools else 'Topic')}{select('type','Access' if tools else 'Publisher')}
    <button type="reset">Reset</button></form><p role="status" id="count">{len(rows)} entries</p><div class="list">'''
    for r in rows:
        anchor=re.sub('[^a-z0-9]+','-',r['name'].lower()).strip('-')
        result+=f'''<article id="{anchor}" data-topic="{e(r['topic'])}" data-type="{e(r['type'])}">
        <div><span class="kicker">{e(r['topic'])}</span><h2>{e(r['name'])}</h2><span class="pill">{e(r['type'])}</span></div>
        <div><p>{e(r['description'])}</p><p class="limit">{e(r['limit'])}</p>
        <div class="links"><a href="{e(r['url'])}">Official source ↗</a>{lesson(r['chapter'], r['lab'])}</div>
        <small>Source checked <time>{r['checked']}</time></small></div></article>\n'''
    write(DIST/('tools' if tools else 'research/data-centers')/'catalogue.json',json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
    return result+f'''</div><p class="context">Entries are selected by the author. Check current terms and revisions at the source. <a href="/collaborate/?topic=resource">Suggest a resource</a> · <a href="catalogue.json">Download catalogue (JSON)</a></p>'''

def casebook():
    cases=json.loads((ROOT/'challenges.json').read_text('utf8'))
    options=''.join(f'<option value="{k}">{e(title)}</option>' for k,title,*_ in cases)
    html=f'''<form id="picker" hidden><label>Choose a case<select name="case">{options}</select></label>
    <button type="button" id="month">This month</button></form>
    <p id="featured" role="status"></p><p class="fine">Fictional projects and illustrative limits. One record per attempt. Your answers stay on this page.</p>'''
    for k,title,topic,a,b,brief,ask,r1,r2,choices,correct,solution,lab,ch,key in cases:
        records=''.join(f'<button type="button" data-record="{i}" data-evidence="{e(r[1])}">{e(r[0])}</button>' for i,r in enumerate((r1,r2)))
        choices_html=''.join(f'<label><input type="radio" required name="answer" value="{i}"> {e(v)}</label>' for i,v in enumerate(choices))
        html+=f'''<section class="case" id="{k}" data-correct="{correct}" data-key="{key}">
        <span class="kicker">{topic}</span><h2>{e(title)}</h2>
        <svg viewBox="0 0 360 105" role="img" aria-label="Grid through meter to {a} and {b}">
        <path d="M38 52 H200 V24 H260 M200 52 V80 H260" fill="none" stroke="#76dfc8" stroke-width="2"/>
        <circle cx="200" cy="52" r="4" fill="#ffbe73"/>
        {''.join(f'<g transform="translate({x} {y})"><rect x="-{width/2}" y="-17" width="{width}" height="34" rx="4" fill="#164856" stroke="#8fd8c9"/><text text-anchor="middle" y="5" font-size="13" fill="white">{text}</text></g>' for x,y,width,text in [(39,52,58,'Grid'),(135,52,69,'Meter'),(292,24,118,a),(292,80,118,b)])}</svg>
        <p>{e(brief)}</p><p><strong>{e(ask)}</strong></p>
        <form class="attempt" hidden><fieldset><legend>1 · Which record would you request?</legend>{records}</fieldset>
        <div class="returned" role="status"></div><fieldset hidden><legend>2 · Choose a recommendation</legend>{choices_html}<label><input type="radio" name="answer" value="unknown"> The record is insufficient</label><button>Check my answer</button></fieldset></form>
        <p class="verdict" tabindex="-1" hidden></p>
        <details class="solution"><summary>Worked solution</summary><p>{e([r1,r2][key][1])}</p><p>{e(solution)}</p><div class="links">{lesson(ch,lab)}</div></details>
        <noscript><p>{e(r1[1])} {e(r2[1])}</p></noscript>
        <div class="links"><button class="again" hidden>Try again</button><a href="?case={k}">Link to this case</a><a href="/collaborate/?topic=case">Suggest a case</a></div></section>'''
    return html

def collaboration():
    return '''<section class="contactbox"><h2>Propose a collaboration</h2>
    <p>For a class, include the course, level and assignment. For research, describe the question, public data and proposed contribution. For a model, include the repository, licence and a reproducible example.</p>
    <p><strong>Public information only.</strong> Leave out customer details, unpublished applications, internal documents and proprietary settings. Contributions are reviewed before use.</p>
    <form id="draft" hidden><label>What would you like to do?<select name="topic">
    <option value="teaching">Use the course in a class</option><option value="research">Propose joint research</option>
    <option value="validation">Independently reproduce a result</option><option value="model">Contribute an open model or dataset</option>
    <option value="resource">Suggest a resource or correction</option><option value="case">Suggest a fictional challenge</option>
    <option value="talk">Invite Mohamed to speak</option></select></label>
    <label>Public reference (optional)<input type="url" name="source" pattern="https://.+" placeholder="https://" maxlength="260"></label>
    <label>Proposal<textarea name="proposal" rows="4" required maxlength="600" placeholder="What would you like to work on together?"></textarea></label>
    <div class="links"><button>Open email draft</button><button type="button" id="copy">Copy draft</button></div><p role="status"></p>
    <textarea aria-label="Draft to copy" readonly hidden></textarea></form>
    <p>Review your draft in your email app before sending. This site does not submit or save your message.</p>
    <a id="mail" href="mailto:mohamed.shamseldein@eng.asu.edu.eg">mohamed.shamseldein@eng.asu.edu.eg</a></section>
    <div class="links"><a href="/data-center-grid-integration/teach/">Teaching package</a><a href="/data-center-grid-integration/reader-feedback.html">Book corrections</a><a href="/professional/speaking.html">Past talks</a></div>'''

def render(route):
    label,title,desc=pages[route]
    url=BASE+route+'/'
    path=route+'/index.html'
    body=directory('research' if route.startswith('research') else route) if route in ('tools','research/data-centers') else casebook() if route=='challenges' else collaboration()
    schema={'@context':'https://schema.org','@type':'ContactPage' if route=='collaborate' else 'CollectionPage','url':url,'name':title,'description':desc,'author':{'@type':'Person','name':'Mohamed Shamseldein','url':BASE}}
    links=''.join(f'<a href="/{r}/"'+(' aria-current="page"' if r==route else '')+f'>{v[0]}</a>' for r,v in pages.items())
    write(DIST/path,f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | Mohamed Shamseldein</title><link rel="canonical" href="{url}">
<meta name="description" content="{desc}"><meta property="og:type" content="website"><meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}"><meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}assets/social.jpg">
<script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script>
<link rel="stylesheet" href="/assets/resources.css">{assets(path)}
<link rel="stylesheet" href="/shared26.css"><link rel="stylesheet" href="/assets/portfolio26.css">
<script defer src="/shared26.js"></script>
<script src="/assets/resources.js" defer></script><script src="/assets/statistics.js?v=2" defer></script></head>
<body><a class="jump skip-link" href="#main">Skip to content</a>{header(path)}
<main id="main" tabindex="-1"><nav class="local" aria-label="Engineering resources">{links}</nav>
<div class="mast"><span class="kicker">Data Center Grid Integration</span><h1>{title}</h1><p>{desc}</p></div>
{body}</main><footer>Personal educational resources by <a href="/">Mohamed Shamseldein</a>. Views are my own. <a href="/#contact">Contact</a></footer></body></html>
''')

def update():
    for route in pages:
        render(route)
    for f in DIST.rglob("*.html"):
        s=f.read_text('utf8')
        base='../'*len(f.relative_to(DIST).parent.parts)
        if 'Engineering tools</a>' not in s.split('</header>')[0]:
            s,n=re.subn(r'(<a [^>]*>Learning overview</a>)',lambda m:m[1]+''.join(f'\n<a href="{base}{r}/">{v[0]}</a>' for r,v in pages.items()),s,count=1)
            assert n,f
        if f.relative_to(DIST).as_posix() in ('index.html','learn/index.html','research/index.html'):
            if '<!--resource-links-->' not in s:
                if 'class="dc-links"' in s:
                    pos=s.index('</div>',s.index('class="dc-links"'))
                    insert='<!--resource-links-->'+''.join(f'<a href="/{r}/">{v[0]}</a>' for r,v in pages.items())
                else:
                    pos=s.index('</div>',s.index('class="intro"'))
                    insert='<!--resource-links--><p><a href="/research/data-centers/">Data center research hub →</a> · <a href="/collaborate/">Propose a collaboration →</a></p>'
                s=s[:pos]+insert+s[pos:]
        write(f,s)
    for file in ('sitemap.xml','llms.txt'):
        path=DIST/file
        s=path.read_text('utf8')
        for r,v in pages.items():
            url=BASE+r+'/'
            if file=='sitemap.xml' and f'<loc>{url}</loc>' not in s:
                s=s.replace('</urlset>',f'<url><loc>{url}</loc></url>\n</urlset>')
            if file=='llms.txt' and f']({url})' not in s:
                s=s.replace('## Research and teaching\n','## Research and teaching\n'+f'- [{v[0]}]({url})\n')
        write(path,s)

if __name__=='__main__':
    update()
