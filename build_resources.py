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
    "challenges": ("Monthly challenge", "Make a connection decision", "Choose evidence and defend your decision in six fictional grid studies."),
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
             f'<a href="{BOOK}models/">Explore five interactive model studies →</a>' if tools else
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
        <div class="links"><a href="{e(r['url'])}" aria-label="Official source for {e(r['name'])}">Official source ↗</a>{lesson(r['chapter'], r['lab'])}</div>
        <small>Source checked <time>{r['checked']}</time></small></div></article>\n'''
    write(DIST/('tools' if tools else 'research/data-centers')/'catalogue.json',json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
    return result+f'''</div><p class="context">Entries are selected by the author. Check current terms and revisions at the source. <a href="/collaborate/?topic=resource">Suggest a resource</a> · <a href="catalogue.json">Download catalogue (JSON)</a></p>'''

def diagram(key):
    """Draw only the initial evidence. Keep record-dependent values out of the prompt."""
    parts=[]
    def path(d):
        parts.append(f'<path d="{d}" stroke="#84dccc" stroke-width="2" fill="none"/>')
    def label(x,y,t,accent=False):
        color='#ffce8b' if accent else 'white'
        parts.append(f'<text x="{x}" y="{y}" text-anchor="middle" font-size="15" fill="{color}">{e(t)}</text>')
    def box(x,y,w,title,value=''):
        h=46 if value else 34
        parts.append(f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="5" fill="#164856" stroke="#8fd8c9"/>')
        label(x,y-4 if value else y+5,title)
        if value: label(x,y+15,value,True)
    if key=='opening':
        alt='The 96 MW station meter includes the existing 24 MW load and both proposed 38 MW halls.'
        path('M90 83H187M187 29V137M187 29H218M187 83H218M187 137H218')
        box(85,83,148,'Station meter','96 MW limit')
        for y,t,v in [(29,'Existing','24 MW'),(83,'Hall A','38 MW'),(137,'Hall B','38 MW')]:
            box(269,y,120,t,v)
    elif key=='isolation':
        alt='Each train has 34 MW available. A controlled transfer path can shift load between the two trains.'
        path('M83 35V130M257 35V130M83 83H257')
        for x,t,v in [(83,'A','36 MW'),(257,'B','29 MW')]:
            box(x,30,139,'Train '+t,'34 MW limit')
            box(x,136,139,'Load '+t,v)
        box(170,83,145,'Controlled transfer')
    elif key=='recovery':
        alt='At second 5 the 114 MW meter reading includes IT, cooling and battery charging.'
        path('M100 83H172M172 32V134M172 32H206M172 83H206M172 134H206')
        box(81,83,146,'Meter at 5 s','114 MW')
        for y,t in [(32,'IT supply'),(83,'Cooling'),(134,'Charger')]:
            box(259,y,142,t)
    elif key=='reserve':
        alt='Start with 10 MWh above reserve. Recharge between two 12 MW calls of 30 minutes each.'
        label(170,30,'Start with 10 MWh above reserve')
        path('M60 83H290')
        for x in (114,234): path(f'M{x-6} 78l6 5-6 5')
        box(55,83,94,'Call 1','12 MW')
        box(170,83,104,'Recharge')
        box(285,83,94,'Call 2','12 MW')
        for x in (55,285): label(x,135,'30 min',True)
    elif key=='delay':
        alt='Reserved capacity is 65 MW. The metered peak is 18 MW. The contract determines billing demand.'
        for y,t,v in [(30,'Reserved',65),(105,'Peak',18)]:
            label(170,y,f'{t} · {v} MW')
            parts.append(f'<rect x="27" y="{y+12}" width="{286*v/65:.2f}" height="20" rx="3" fill="#84dccc"/>')
    elif key=='voltage':
        alt='The meter sees net reactive import. A 35 Mvar load and two switchable banks share the bus.'
        path('M70 49H270M170 49V105M70 145V105H270V145')
        box(80,49,142,'Meter','Net Q import')
        box(260,49,142,'Load','35 Mvar')
        box(70,140,112,'Bank 1')
        box(270,140,112,'Bank 2')
    else:
        raise ValueError(key)
    return f'<svg viewBox="0 0 340 166" role="img" aria-label="{e(alt)}">{"".join(parts)}</svg>'



def casebook():
    cases=json.loads((ROOT/'challenges.json').read_text('utf8'))
    options=''.join(f'<option value="{r[0]}">{i} · {e(r[-1]["short"])}</option>' for i,r in enumerate(cases,1))
    html=f'''<form id="picker" hidden><label>Choose a case<select name="case">{options}</select></label>
    <button type="button" id="month">This month</button></form>
    <p id="featured" role="status"></p>'''
    for index,(k,title,topic,brief,ask,r1,r2,choices,correct,solution,lab,ch,key,coach) in enumerate(cases):
        records=''.join(f'<button type="button" data-record="{i}" data-evidence="{e(r[1])}">{e(r[0])}</button>' for i,r in enumerate((r1,r2)))
        choices_html=''.join(f'<label><input type="radio" required name="answer" value="{i}"> {e(v)}</label>' for i,v in enumerate(choices))
        next_case=cases[(index+1)%len(cases)]
        html+=f'''<section class="case" id="{k}" data-correct="{correct}" data-key="{key}" data-gap="{e(coach['gap'])}">
        <span class="kicker">Case {index+1} of {len(cases)} · {e(topic)}</span><h2 tabindex="-1">{e(title)}</h2>
        {diagram(k)}
        <p>{e(brief)}</p><p><strong>{e(ask)}</strong></p>
        <noscript><p>Choose a record. If you need more evidence, open the other one before answering.</p>
        <details><summary>{e(r1[0])}</summary><p>{e(r1[1])}</p></details>
        <details><summary>{e(r2[0])}</summary><p>{e(r2[1])}</p></details>
        <ul>{''.join(f'<li>{e(v)}</li>' for v in choices)}<li>The record is insufficient</li></ul></noscript>
        <form class="attempt" hidden autocomplete="off"><fieldset><legend>1 · Which record would you request?</legend>{records}</fieldset>
        <div class="returned" tabindex="-1"></div><fieldset hidden><legend>2 · What does the evidence support?</legend>{choices_html}<label><input type="radio" name="answer" value="unknown"> The record is insufficient</label><button>Check my answer</button></fieldset></form>
        <p class="verdict" tabindex="-1" hidden></p>
        <button type="button" class="request" hidden>Request {e([r1,r2][key][0])}</button>
        <div class="decision"><h3>3 · Give your recommendation</h3><p>{e(coach['follow'])}</p>
        <label>Decision, conditions and remaining uncertainty (optional)<textarea rows="3" autocomplete="off" placeholder="What would you recommend and why?"></textarea></label>
        <small>Notes stay on this page until you retry or reload.</small></div>
        <details class="solution"><summary>Worked solution and recommendation</summary><p>{e(solution)}</p>
        <h3>Engineering decision</h3><p>{e(coach['decision'])}</p><div class="links">{lesson(ch,lab)}</div></details>
        <div class="case-actions" hidden><button type="button" class="next" data-next="{next_case[0]}">Next case · {e(next_case[-1]['short'])} →</button>
        <button type="button" class="choose">Choose another case</button><button type="button" class="again">Try again</button></div>
        <div class="links"><a href="?case={k}">Link to this case</a><a href="/collaborate/?topic=case">Suggest a case</a></div></section>'''
    return html+study_links()

def study_links():
    return f'''<aside class="practice-path"><h2>Make a full connection recommendation</h2>
    <p>Take the 300 MW project from an initial request to a written decision. Identify the limiting condition, specify what must be verified and explain what happens if a control fails.</p>
    <div class="links"><a href="{BOOK}course/capstone-300.html">Start the 300 MW capstone →</a>
    <a href="/downloads/connection-decision-record.md" download>Download the decision template (.md)</a></div></aside>'''

def resource_index():
    """Search records for the companion reader. Exclude answers and decision text."""
    rows=[]
    for route,(label,title,desc) in pages.items():
        url = BOOK+'challenges/' if route=='challenges' else '/'+route+'/'
        rows.append([label,title,url,desc,label+' '+route])
    chapters={'recovery':9,'opening':10,'delay':11,'reserve':7,'voltage':5,'isolation':2}
    for r in json.loads((ROOT/'challenges.json').read_text('utf8')):
        target=BOOK+f'chapter-{chapters[r[0]]:02d}.html#engineering-challenge'
        rows.append(['Engineering challenge',r[1],target,r[3],r[2]+' '+r[-1]['short']+' monthly challenge '+r[0]])
    for route in ('tools','research/data-centers'):
        for r in json.loads((DIST/route/'catalogue.json').read_text('utf8')):
            anchor=re.sub('[^a-z0-9]+','-',r['name'].lower()).strip('-')
            rows.append(['Engineering tool' if route=='tools' else 'Research source',r['name'],'/'+route+'/#'+anchor,r['description'],r['topic']+' '+r['type']])
    rows.extend([['Connection project','300 MW capstone',BOOK+'course/capstone-300.html','Assess a large connection and defend your recommendation.','planning project'],
                 ['Planning template','Connection decision template','/downloads/connection-decision-record.md','Record your conditions, evidence and remaining uncertainty. Download the Markdown template.','recommendation decision record']])
    # Build from published pages only. Keep private notes and response forms out.
    from bs4 import BeautifulSoup
    labels={'publications':'Publication','topics':'Technical guide','research':'Research',
            'learn':'Learning resources','professional':'Professional profile'}
    for section,label in labels.items():
        for file in sorted((DIST/section).glob('*.html')):
            url='/'+file.relative_to(DIST).as_posix().removesuffix('index.html')
            doc=BeautifulSoup(file.read_text('utf8'),'html.parser')
            heading=doc.find('h1')
            if not heading:
                continue
            def meta(key):
                tag=doc.find('meta',attrs={'name':key})
                return tag.get('content','') if tag else ''
            title=meta('citation_title') or heading.get_text(' ',strip=True)
            tags=' '.join(meta(k) for k in ('citation_journal_title','citation_publication_date','citation_doi','citation_author'))
            if section=='professional' and file.name=='biography.html':
                tags+=' '+' '.join(json.loads(doc.select_one('script[type="application/ld+json"]').string)['mainEntity']['alternateName'])+' ORCID IEEE Xplore'
            rows.append([label if file.name!='index.html'  else 'Directory',title,url,
                         meta('description') or title,tags.strip()+' '+file.stem.replace('-',' ')])
    rows.extend([['Profile','About Mohamed Shamseldein','/index.html#about','Professional experience, research and teaching.','biography author'],
                 ['Contact','Contact Mohamed Shamseldein','/index.html#contact','Get in touch about teaching or research.','contact email']])
    write(DIST/'assets/resource-index.json' ,json.dumps(rows,ensure_ascii=False,indent=2)+'\n')



def collaboration():
    return '''<section class="contactbox"><h2>Propose a collaboration</h2>
    <p>For a class, include the course, level and assignment. For research, describe the question, public data and proposed contribution. For a model, include the repository, licence and a reproducible example.</p>
    <p><strong>Public information only.</strong> Leave out customer details, unpublished applications, internal documents and proprietary settings. Contributions are reviewed before use.</p>
    <form id="draft" hidden><label>What would you like to do?<select name="topic">
    <option value="teaching">Use the course in a class</option><option value="research">Propose joint research</option>
    <option value="validation">Independently reproduce a result</option><option value="model">Contribute an open model or dataset</option>
    <option value="resource">Suggest a resource or correction</option><option value="case">Suggest a fictional challenge</option>
    <option value="talk">Invite Mohamed to speak</option></select></label>
    <label>Public link (optional, https://)<input type="url" name="source" pattern="https://.+" placeholder="https://" maxlength="260"></label>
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
<link rel="stylesheet" href="/assets/resources.css?v=3">{assets(path)}
<link rel="stylesheet" href="/shared26.css"><link rel="stylesheet" href="/assets/portfolio26.css">
<script defer src="/shared26.js"></script>
<script src="/assets/resources.js?v=3" defer></script><script src="/assets/statistics.js?v=2" defer></script></head>
<body><a class="jump skip-link" href="#main">Skip to content</a>{header(path)}
<main id="main" tabindex="-1" class="{route.split(chr(47))[0]}"><nav class="local" aria-label="Engineering resources">{links}</nav>
<div class="mast"><span class="kicker">Data Center Grid Integration</span><h1>{title}</h1><p>{desc}</p></div>
{body}</main><footer>Personal educational resources by <a href="/">Mohamed Shamseldein</a>. Views are my own. <a href="/#contact">Contact</a></footer></body></html>
''')

def update():
    for route in pages:
        render(route)
    resource_index()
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
        if f==DIST/'index.html' and 'class="hero-practice"' not in s:
            marker='Explore an experiment</a>'
            assert marker in s
            s=s.replace(marker,marker+'<a class="hero-practice" href="/challenges/?case=recovery">Try a challenge →</a>',1)
            pos=s.index('</nav>',s.index('class="dc-role"'))+6
            s=s[:pos]+"""
<div class="advanced-practice"><strong>For experienced planners</strong>
<a href="/data-center-grid-integration/course/capstone-300.html">Assess a 300 MW connection →</a>
<a href="/downloads/connection-decision-record.md" download>Download the decision template (.md)</a></div>"""+s[pos:]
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
