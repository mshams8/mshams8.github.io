"""Build the learning hub, video library and research cross-links. No network needed."""
from pathlib import Path
import site_header
import json, math, re
from datetime import date
from html import escape as esc

ROOT=Path(__file__).resolve().parent
DIST=ROOT/'dist'
BASE='https://mshams8.github.io/'
B=BASE+'data-center-grid-integration/'
C=B+'course/'
REGISTRY=json.loads((ROOT/'learning-release.json').read_text('utf8'))
RELEASE={key:value for key,value in REGISTRY.items() if key != 'candidate'}
BOOK_ED=RELEASE['book']
COURSE_ED=RELEASE['course']
PAGES=RELEASE['pages']
LESSONS=RELEASE['lessons']
EXPERIMENTS=RELEASE['experiments']
D=RELEASE['doi']
ARCHIVE=RELEASE['archive']
BOOK_STEM='book-'+BOOK_ED.replace('.', '-')
COURSE_STEM='course-'+COURSE_ED.replace('.', '-')

def display_date(iso):
    day=date.fromisoformat(iso)
    return f'{day:%B} {day.day}, {day.year}'

BOOK_DATE=display_date(RELEASE['date'])
COURSE_DATE=display_date(RELEASE['course_date'])
TITLE='Data Center Grid Integration'
SUB='Assessing and Mitigating Reliability and Affordability Risks'
PAPER='data-center-grid-integration'
AUTHOR={'@type':'Person','@id':BASE+'#author','name':'Mohamed Shamseldein','url':BASE,'sameAs':'https://orcid.org/0000-0001-9062-2329'}
BOOK={'@type':'Book','@id':B+'#book','name':TITLE+': '+SUB,'url':B,'bookEdition':BOOK_ED,'creativeWorkStatus':RELEASE['status'].capitalize(),'author':AUTHOR,'datePublished':RELEASE['date'],'numberOfPages':PAGES,'inLanguage':'en','isAccessibleForFree':True,'image':BASE+'assets/campus-cutaway.webp','encoding':{'@type':'MediaObject','contentUrl':B+f'Data-Center-Grid-Integration-{BOOK_ED}.pdf','encodingFormat':'application/pdf'}}
COURSE={'@type':'Course','@id':C+'#course','name':TITLE,'description':f'A free, self-paced course with {LESSONS} lessons and {EXPERIMENTS} interactive Python experiments on reliability, planning and cost recovery.','provider':AUTHOR,'author':AUTHOR,'version':COURSE_ED,'url':C,'datePublished':RELEASE['course_date'],'inLanguage':'en','isAccessibleForFree':True,'isBasedOn':{'@id':B+'#book'},'hasCourseInstance':{'@type':'CourseInstance','courseMode':'online, self-paced','url':C}}
if D:
    BOOK['identifier']='https://doi.org/'+D
    COURSE['isPartOf']={'@type':'CreativeWork','@id':BOOK['identifier'],'name':'Book and course archive'}
VIDEOS=json.loads((ROOT/'videos.json').read_text('utf8'))
LABS={
2:('campus-power-paths','02-campus','Which path keeps the servers running?','Switch the UPS topology and compare what each power path draws from the grid.'),
3:('ride-through-and-return','03-dip','What does the grid meter see during a dip?','Change voltage and current limits. Compare the battery contribution with the campus recovery ramp.'),
4:('oscillations-and-shafts','04-spectrum','Can a meter hide an oscillation?','Change the reporting rate and filter to see what frequency and amplitude survive.'),
6:('select-mitigation','06-converter','How much reactive support is left?','Allocate limited converter current between active and reactive power.'),
7:('dispatch-and-recovery','07-dispatch','Can the site sustain a four-hour reduction?','Test the energy budget and see how quickly deferred work and battery charging can return.'),
8:('models-and-validation','08-perc1','When does the load reconnect?','Change the PERC1 timing settings and trace the fraction of load that returns.'),
10:('capacity-and-investment','10-headroom','What if the onsite generator trips?','Compare available grid capacity before and after losing local generation.'),
11:('rates-and-recovery','11-billing','Who pays when demand falls short?','Change the measured peak and see how a minimum billing demand affects the charge.'),
12:('investment-deferral','12-deferral','Can flexibility defer construction?','Check the required relief each year, then compare the present value of both plans.')}
LABS.update({
 14:('oscillations-and-shafts','cluster-timing','Can staggered jobs still oscillate?','Move three jobs apart and compare the fundamental with the third harmonic.'),
 15:('oscillations-and-shafts','shaft-response','What drives a shaft mode?','Sweep disturbance frequency and separate the effects of damping and battery response.'),
 16:('select-mitigation','smoothing-options','Shape the job or buffer the load?','Compare the residual MW swing, energy requirement and an assumed change in runtime.')})
LABS.update({
 17:('ride-through-and-return','dip-counter','Why can a third dip change the outcome?','Vary the timing of repeated dips and track when the UPS transfers.'),
 18:('connection-assessment','voltage-screen','Does the site meet the voltage and recovery criteria?','Compare the test trace against the selected screening thresholds.'),
 19:('models-and-validation','held-out-dip','Can a fitted model predict another dip?','Use a second disturbance to distinguish settings that fit the first.')})
study_chapter={14:4,15:4,16:6,17:3,18:5,19:8}
LABS.update({20: ('', 'dc-hold-up', 'How long can the DC link support the PSU?', 'Change DC capacitance and load to compare stored energy and hold-up time.'), 21: ('', 'sampled-spectrum', 'Which oscillation survives the reporting rate?', 'Adjust the signal and reporting rate to see the observed frequency.'), 22: ('', 'weak-grid', 'When does a steady-state voltage solution disappear?', 'Compare the voltage solutions as the loading changes.'), 23: ('', 'frequency-response', 'How fast does frequency rise after demand falls?', 'Explore the initial frequency response to an imbalance.'), 24: ('', 'risk-deferral', 'How much delivery risk can a deferral tolerate?', 'Test how delivery probability changes the value of deferral.')})
workbench_chapter={20: 2, 21: 4, 22: 5, 23: 3, 24: 12}
LABS.update({25: ('', 'import-recovery', 'Why charge a battery after a voltage dip?', 'Compare the grid meter with and without charging while the UPS returns.'), 26: ('', 'voltage-fluctuation', 'Does a voltage swing predict flicker?', 'Change repetition frequency and grid strength. Decide which measurement is still needed.'), 27: ('', 'storage-coordination', 'Can two storage devices amplify a swing?', 'Share a command between a battery and a fast buffer, then introduce delay.')})
workbench_chapter.update({25:3,26:4,27:6})
LABS.update({28: ('', 'ohio-dips', 'Why did two Ohio sites respond differently?', 'Compare three Ohio field events and change the timing of a simulated dip counter.'), 29: ('', 'recovery-clock', 'When does the recovery clock start?', 'Distinguish retained power from recovery after voltage returns to normal.'), 30: ('', 'shared-connection', 'Could a campus become a power exporter?', 'Test loss of load, loss of generation and battery limits behind one meter.')})
workbench_chapter.update({28:3,29:5,30:9})
LABS.update({31: ('', 'impedance-scan', 'When can converter controls destabilize the bus?', 'Predict whether bypass will change damping. Sweep the same bus with two assumed load admittances, then change grid strength.'), 32: ('', 'model-holdout', 'Can a model fitted to one dip predict another?', 'Start with the 200 ms calibration dip. Predict the 400 ms holdout before opening it. Compare two simplified recovery rules against a balanced averaged EMT reference.'), 33: ('', 'ringdown', 'Forced oscillation or negative damping?', 'A large oscillation can occur even with positive damping. Turn off a sinusoidal input and inspect the next two seconds.'), 34: ('', 'cooling-shift', 'How long can cooling demand be reduced?', 'Reduce cooling power at a 100 MW campus. Check both the temperature during dispatch and the import peak needed to remove stored heat.')})
workbench_chapter.update({31:4,32:8,33:4,34:7})
LABS.update({35: ('', 'dip-envelope', 'When does the UPS stop drawing power?', 'Predict whether the input timer expires. Move the dip across the curve, then check the boundary itself.'), 36: ('', 'source-recovery', 'How does grid strength change voltage during recovery?', 'As active current returns, will the connection voltage fall back below your target? Compare the same demand command on two networks.'), 37: ('', 'repeat-reserve', 'Will the battery cover the third dip?', 'A single event fits within the reserve. Check the third event without resetting the stored energy.'), 38: ('', 'retain-import', 'Which mitigation preserves grid demand?', 'Compare full input cessation with a rectifier that stays active. Both can protect the servers. Which one retains more grid MW?')})
workbench_chapter.update({35:8,36:8,37:8,38:8})
LABS.update({43: ('', 'recovery-balance', 'Has the data center actually recovered?', 'Add IT, cooling and charging at the meter at the same instant.'), 44: ('', 'baseline-window', 'Which pre-event demand should be used?', 'Compare recovery against the last sample and the preceding mean.')})
workbench_chapter.update({43:9,44:5})
LABS.update({39: ('', 'startup-drift', 'Did the disturbance cause the entire drop?', 'Predict the apparent drop one second after the step. Compare it with a run without the event.'), 40: ('', 'strength-gain', 'Does a stronger grid change the damping?', 'Predict which combinations of grid strength and feedback make the oscillation grow.'), 41: ('', 'shared-mode', 'Can two stable controls interact?', 'Compare the isolated units with the least damped and most damped directions of motion.'), 42: ('', 'commissioning-fit', 'Does the model predict a second test?', 'Fit a synthetic 5 MW test. Freeze the settings before assessing a separate 10 MW command.')})
workbench_chapter.update({39:8,40:5,41:8,42:9})
# A related exercise is an instructional analogy, not a replication of a paper.
LINKS={
'centralized-ups-control':(3,'kATOO9KGCEo'),'data-centre-frequency-response':(7,'kATOO9KGCEo'),
'wide-area-damping':(4,'-LXX-BA4Mg0'),'load-modulation-resonance':(4,'AL8zSkZFgDc'),
'large-electronic-loads':(2,'OlHcY4dxCNQ'),'split-station-architecture':(2,'TAWakKkTgx0'),
'lvrt-margin-screening':(8,'FufHCR011O4'),'cigre-2026-large-loads':(10,'t6JOV_ugyxE'),
'staged-data-centre-assessment':(10,'4EMBF0CClxI'),'large-load-governance':(11,'QWiNZH35qE0'),
'cigre-hydrogen-hubs':(7,'T0ImsvfRydY'),'co-located-ai-hydrogen-storage':(7,'T0ImsvfRydY'),
'hydrogen-ai-impedance':(4,'T0ImsvfRydY'),'grid-mind':(5,'7Iptuisx2Zc'),
'dsa-safetybench':(9,'musX54OY90g'),'generative-grid-control':(9,'musX54OY90g'),
'resilient-grid-dispatch':(9,'musX54OY90g'),'ac-feasibility-screening':(5,'7Iptuisx2Zc'),
'meshed-distribution-power-flow':(5,'7Iptuisx2Zc'),'radial-power-flow-certification':(5,'7Iptuisx2Zc'),
'hybrid-gnn-lse':(5,'7Iptuisx2Zc')}
def a(href,label,key='',dl=False,cls='under'):
    extra=f' data-goatcounter-click="{key}"' if key else ''
    return f'<a class="{cls}" href="{esc(href)}"{extra}{" download" if dl else ""}>{esc(label)}</a>'
def archive_link(label):
    return a('https://doi.org/'+D, label, 'current-archive') if D else ''

def cite(course=False):
    f=COURSE_STEM if course else BOOK_STEM
    return ' '.join(a('../downloads/'+f+'.'+ext,label,f+'-'+ext,True) for ext,label in [('bib','BibTeX'),('ris','RIS'),('json','CSL JSON')])
LABS.update({45: ('', '41-explorer', 'PERC1 and PERC2 recovery timers', 'Predict grid demand 300 ms after voltage recovery. Compare two simplified rules with the same dip and the same 80 MW UPS input and 20 MW cooling load.'), 46: ('', '42-explorer', 'Who supports the UPS DC link?', 'The UPS feeds 80 MW of IT equipment while 20 MW of cooling stays grid-fed. Follow the capacitor and battery during the first 2 ms of a dip on the 80 MVA rectifier base.'), 47: ('', '43-explorer', 'Reactive support during a voltage dip', 'Compare a static var compensator (SVC) with a static synchronous compensator (STATCOM) at their capacitive limits.'), 48: ('', '44-explorer', 'When does battery support end?', 'A battery energy storage system (BESS) supports a 100 MW site. Follow discharge, the reserve floor and recharge with 90% efficiency in each direction.'), 49: ('', '45-explorer', 'Grid-forming control at the current limit', 'A grid-forming (GFM) source initially delivers 80 MW on a 100 MVA base. Compare two ways of limiting active and reactive current.')})
LABS.update({50: ('', '46-explorer', 'UPS tuning and shaft torque', 'Compare recorded shaft, campus and DC responses in the SSTI workshop.'), 51: ('', '47-explorer', 'Staggered workloads', 'Compare recorded shaft, campus and DC responses in the SSTI workshop.'), 52: ('', '48-explorer', 'Active support and response time', 'Compare recorded shaft, campus and DC responses in the SSTI workshop.')})
study_chapter.update({50:4,51:4,52:6})
def lab(n):
    if 50<=n<=52:return B+'ssti/mitigation.html#lab-'+str(n-4)
    if 45<=n<=49:return B+"models/"+str(n-4)+".html"
    if n in workbench_chapter:return B+'labs/bench.html?lab='+LABS[n][1]
    return C+LABS[n][0]+'.html#'+(LABS[n][1] if n in study_chapter else 'experiment')
def source(n):return '../downloads/python/'+LABS[n][1]+'.py'
def watch(i):return 'https://www.youtube.com/watch?v='+i

def refresh_homepage():
    page = DIST/'index.html'
    # The homepage is maintained by hand. Preserve its existing line endings.
    with page.open(encoding='utf8', newline='') as stream:
        html = stream.read()
    html = re.sub(r'<header\b[^>]*>.*?</header>', lambda _: site_header.header("index.html"), html, count=1, flags=re.S)
    fields = {
        'book-byline': (f'M. Shamseldein · Book {BOOK_ED} and Course {COURSE_ED} · {BOOK_DATE}'
                        + (' · ' + archive_link('Zenodo DOI') if D else '')),
    }
    for key, value in fields.items():
        pattern = rf'(<p\b[^>]*data-learning="{key}"[^>]*>).*?(</p>)'
        html, count = re.subn(pattern, lambda m: m[1] + value + m[2], html, flags=re.S)
        if count != 1:
            raise ValueError(f'Expected one homepage field for {key}, found {count}')
    page.write_text(html, encoding='utf8', newline='')

def related(slug):
    if slug not in LINKS:return ''
    n,i=LINKS[slug]
    lines=[a(watch(i),'Watch · '+VIDEOS[i]['title'],'video-'+i),
           a(B+f'chapter-{n:02d}.html',f'Read Chapter {n} · '+{2:'Campus equipment',3:'UPS response',4:'Oscillations',5:'Connection assessment',7:'Flexibility and recovery',8:'Model validation',9:'Operating decisions',10:'Capacity needs',11:'Cost recovery'}[n],f'book-chapter-{n:02d}')]
    if n in LABS:
        lines.extend([a(lab(n),'Experiment · '+LABS[n][2],f'lab-{n:02d}'),a(source(n),'Download the experiment in Python',f'python-{n:02d}',True)])
    return '<section class="related-study"><h2>Explore the engineering question</h2><p>These resources explain related concepts. The teaching examples use their own assumptions.</p><div>'+''.join(lines)+'</div></section>'
def book_detail():
    return f"""<article class="study"><p class="eyebrow">Book · 2026 · Illustrated edition {BOOK_ED}</p>
    <h1>{TITLE}: {SUB}</h1><p class="byline">Mohamed Shamseldein</p>
    <p class="venue">{BOOK_DATE} · {PAGES} pages · Free to read</p>
    <div class="source-links">{a(B,'Read the book →','book-open',False,'button button-dark')}{a(B+f'Data-Center-Grid-Integration-{BOOK_ED}.pdf','Download PDF','book-pdf',True)}{a(C,'Take the course','course-open')}</div>
    <section><h2>From a voltage dip to a connection decision</h2><p>Follow power from the grid to the servers, compare field observations with simulated behaviour and assess alternatives to a network upgrade. In the closing case, a new campus competes for capacity with rising demand from other customers. How much load could connect now, and what must the site guarantee in later years?</p></section>
    <section class="citation" id="cite"><h2>Cite the book</h2><p>M. Shamseldein, <i>{TITLE}: {SUB}</i>, illustrated ed. {BOOK_ED}, {BOOK_DATE}. {archive_link('DOI '+D) if D else a(B,B,'book-open')}</p>
    <div class="small-links">{cite()}{a('https://doi.org/'+ARCHIVE['doi'],f"Archived edition {ARCHIVE['edition']} and DOI",'book-doi')}</div></section>
    <section><h2>Cite the companion course</h2><p>M. Shamseldein, <i>{TITLE}</i>, self-paced course {COURSE_ED}, {COURSE_DATE}. {a(C,C,'course-open')}</p><div class="small-links">{cite(True)} {archive_link('Shared book and course archive')}</div></section>
    <div class="small-links">{a('../learn/','Explore the labs')}{a('./','All publications')}</div></article>"""
def case():
    template = (ROOT/'connection_lab.html').read_text('utf8').strip()
    links = a('../downloads/python/connection-40mw.py','Python model','python-case',True) + a(B+'chapter-13.html#applying-the-decision-to-a-campus-request','Read the book decision →','book-chapter-13')
    return (template.replace('LAB_ID','lab')
            .replace('LAB_TITLE','Can the grid accommodate a new data centre?')
            .replace('LAB_LINKS',links).replace('Data center demand','Data centre demand'))

def hub(resources):
    items=[]
    for n,(_,_,q,blurb) in LABS.items():
        ch=workbench_chapter.get(n,study_chapter.get(n,n))
        items.append(f"""<article class="lab-card"><p class="eyebrow">Lesson {ch:02}</p><h3>{esc(q)}</h3><p>{esc(blurb)}</p><div class="small-links">{a(lab(n),'Try it →',f'lab-{n:02d}')}{a(source(n),'Python ↓',f'python-{n:02d}',True)}{a(B+f'chapter-{ch:02d}.html'+('#'+LABS[n][1] if n in study_chapter else ''),'Chapter '+str(ch),f'book-chapter-{n:02d}')}</div></article>""")
    return f"""<section class="container learn-start">
    <p class="eyebrow">Engineering Knowledge Centre</p><h1>Data Center Grid Integration</h1>
    <p class="intro-copy">How can a data center be integrated into the grid reliably and affordably?</p><div class="link-row">{a(B,'Read the book →','book-open',False,'button button-dark')}{a(C,'Explore the course','course-open',False,'button button-secondary')}{a(B+'teach/','Teach','teach-open',False,'button button-secondary')}{a(C+'ride-through-and-return.html?preview=1#experiment','Try the voltage-dip experiment →','dip-preview')}</div></section>
    <section id="books" class="container learn-book"><figure style="order:-1"><img src="../assets/campus-cutaway.webp" width="1536" height="1024" alt="Campus cutaway with numbered equipment: 1 grid intake, 2 UPS and batteries, 3 server racks, 4 rooftop cooling plant and 5 outdoor standby generators."><figcaption>1 Grid intake · 2 UPS and batteries · 3 Servers · 4 Cooling · 5 Standby generators<br>Book figure 1.1</figcaption></figure>
    <div><p class="eyebrow">Illustrated book · Edition {BOOK_ED}</p><h2>What changes at the grid connection?</h2>
    <p class="intro-copy">Follow the equipment inside a campus through a disturbance. Then use field records and worked examples to weigh reliability, flexibility and the cost of new capacity.</p>
    <div class="link-row">{a(B,'Read the free book →','book-open',False,'button button-dark')}{a(B+f'Data-Center-Grid-Integration-{BOOK_ED}.pdf',f'PDF · {PAGES} pages','book-pdf',True)}</div><div class="small-links">{a('../publications/data-center-grid-integration.html#cite','Cite this book')} {archive_link('Current edition on Zenodo')}{a('https://doi.org/'+ARCHIVE['doi'],f"Zenodo archive · {ARCHIVE['edition']} ↗",'book-doi')}</div></div></section>
    <nav class="container" aria-label="More learning resources"><div class="topic-links">{a('#resources','Resource guide')}{a('#books','Books')}{a('#courses','Courses')}{a('#lab','Engineering lab')}{a(B+'studies.html','Field studies and films')}{a('videos.html','Video library →','video-library')}</div></nav>
    <section id="courses" class="container course-pair"><h2>Choose a course</h2><div>
    <article><p class="eyebrow">Free · Self-paced · Interactive Engineering Edition {COURSE_ED}</p><h3>Data Center Grid Integration</h3><p>Test {EXPERIMENTS} engineering questions across {LESSONS} lessons, run Python in your browser and write a recommendation for a campus connection.</p>{a(C,'Start the interactive course →','course-open')} {archive_link('Download the archived course')}</article>
    <article><p class="eyebrow">Professional course · Udemy</p><h3>Data Center Grid Integration for Power Engineers</h3><p>Prefer a guided video course? Preview the lectures, syllabus and current price on Udemy.</p>{a('https://www.udemy.com/course/data-center-grid-integration-for-power-engineers/','View the Udemy course ↗','udemy-course')}</article></div></section>
    {resources}{case()}<section class="container experiment-section" id="experiments"><p class="eyebrow">Interactive experiments</p><p><a class="under" href="https://mshams8.github.io/data-center-grid-integration/research/ride-through/">PSCAD ride-through guide and interactive replay →</a> · <a class="under" href="https://mshams8.github.io/data-center-grid-integration/research/ride-through/Book-with-PSCAD-guide.pdf">Book with guide (166 pages)</a></p><p>The 166-page book and course archive includes all 38 experiments and <a href="https://mshams8.github.io/data-center-grid-integration/pscad/">13 PSCAD video tutorials with practice files</a>.</p><h2>{EXPERIMENTS} questions to test in your browser</h2>
    <p class="intro-copy">Predict the answer, change one input and explain the result. Each experiment includes editable Python. You can also {a(B+'assets/Python-experiments.zip',f'download all {EXPERIMENTS} scripts','python-all',True)}.</p>
    <div class="lab-grid">{''.join(items)}</div></section>
    <section class="watch-band"><div class="container"><div><p class="eyebrow">Video library</p><h2>See the studies in action</h2><p>Choose a short explanation or watch the full course, then follow the links to the research.</p></div>{a('videos.html','Browse 17 videos →','video-library',False,'button button-light')}</div></section>"""


def video_page(papers):
    videos=[];graph=[];cats=[]
    for i,v in VIDEOS.items():
        cat=v['category']
        if cat not in cats:cats.append(cat)
        n=v['chapter'];p=v['paper'];img=v['image'];title=esc(v['title'])
        links=[a('../publications/'+p+'.html','Related research','research-'+p),a(B+f'chapter-{n:02d}.html','Chapter '+str(n),f'book-chapter-{n:02d}')]
        if n in LABS:links.append(a(lab(n),'Try the lab',f'lab-{n:02d}'))
        assert p in papers
        videos.append(f"""<article class="video" data-topic="{esc(cat)}"><a href="{watch(i)}" data-goatcounter-click="video-{i}"><div class="still"><img src="../{img}" width="1280" height="720" loading="lazy" alt=""><span aria-hidden="true">▶</span></div>
        <p class="eyebrow">{esc(cat)}</p><h2>{title}</h2></a><p>{esc(v['description'])}</p><div class="small-links">{''.join(links)}</div></article>""")
        graph.append({'@type':'VideoObject','@id':watch(i),'name':v['title'],'url':watch(i),'uploadDate':v['date'],'thumbnailUrl':BASE+img,'embedUrl':'https://www.youtube.com/embed/'+i,'description':v['description'],'author':AUTHOR,'about':{'@type':'Thing','name':cat},'isRelatedTo':{'@type':'CreativeWork','url':BASE+'publications/'+p+'.html'}})
    buttons=''.join(f'<button type="button" aria-pressed="{"true" if c=="All" else "false"}">{esc(c)}</button>' for c in ['All']+cats)
    html=f"""<div class="container learn-start"><p class="eyebrow">Mohamed Shamseldein · Technical videos</p><h1>Power systems on video</h1><p class="intro-copy">Watch a field case or a research explanation on YouTube. Each video links to a related paper and a chapter for further study.</p>
    <div class="topic-filter" hidden><div role="group" aria-label="Filter videos by topic">{buttons}</div><p role="status" id="video-count"></p></div>
    <div class="video-grid">{''.join(videos)}</div><div class="small-links">{a('https://www.youtube.com/@mohamedshamseldein4343','More on YouTube ↗','youtube-channel')}{a('./#lab','Try the connection lab →','lab-home')}</div></div>"""
    return html,graph

def learning_page(name,title,desc,main,graph):
    path=BASE+'learn/'+('' if name=='index.html' else name)
    data={'@context':'https://schema.org','@graph':[{'@type':'CollectionPage','name':title,'url':path,'author':AUTHOR,'hasPart':[{'@id':x['@id']} for x in graph]},*graph]}
    ld=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    html=f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} | Mohamed Shamseldein</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{path}"><meta property="og:url" content="{path}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta name="twitter:card" content="summary_large_image"><meta property="og:image" content="{BASE}assets/social.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:image" content="{BASE}assets/social.jpg"><meta property="og:type" content="website">
<link rel="icon" href="../assets/favicon.svg"><link rel="stylesheet" href="../assets/styles.css?v=20261031-3">
<link rel="stylesheet" href="../assets/learning.css?v=2">
<link rel="stylesheet" href="../assets/connection-lab.css?v=1"><script defer src="../assets/connection-lab.js?v=1"></script>
<script type="application/ld+json">{ld}</script>
<script defer src="../assets/learning.js?v=2"></script><script defer src="../assets/statistics.js?v=2"></script>{site_header.assets('learn/' + name)}</head>
<body class="learn-page"><a class="skip-link" href="#main">Skip to content</a>{site_header.header('learn/' + name)}
<main id="main" tabindex="-1">{main}</main>
<footer class="container learn-foot"><a href="../">← Personal website</a><a href="../#teaching">Teaching</a><a href="../#contact">Get in touch</a></footer></body></html>"""
    (DIST/'learn'/name).write_text(html.strip()+'\n','utf8',newline='\n')

def build(records, resources):
    refresh_homepage()
    (DIST/'learn').mkdir(exist_ok=True)
    ids={r['slug'] for r in records}
    assert set(LINKS)<=ids
    learning_page('index.html','Data Center Grid Integration — Engineering Knowledge Centre',f'Explore a free book, {LESSONS} self-paced lessons, an adjustable connection case and {EXPERIMENTS} interactive Python experiments.',hub(resources),[BOOK,COURSE])
    h,g=video_page(ids)
    learning_page('videos.html','Power systems video library','Watch Mohamed Shamseldein explain data centre reliability, load modelling, grid costs, AI and hydrogen. Find the related research, book chapters and labs.',h,g)
    # An original sampling diagram. Two illustrative sinusoids pass through the same samples.
    def line(freq):
        return ' '.join(f'{x+28},{174-67*math.cos(2*math.pi*freq*x/840)}' for x in range(0,585,2))
    dots=''.join(f'<circle cx="{x+28}" cy="{174-67*math.cos(2*math.pi*7*x/840)}" r="5" fill="#ffce70"/>' for x in range(0,585,28))
    (DIST/'assets/lessons/sampling.svg').write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360">
<rect width="640" height="360" fill="#0c3446"/><g fill="white" font-family="Arial,sans-serif" font-weight="bold"><text x="28" y="64" font-size="38">What does a PMU see?</text><text x="28" y="310" font-size="28">23 Hz or 7 Hz at 30 reports/s?</text></g>
<polyline fill="none" stroke="#78c1d5" stroke-width="3" points="{line(23)}"/><polyline fill="none" stroke="white" stroke-width="4" points="{line(7)}"/>{dots}</svg>''','utf8')
    for entry in VIDEOS.values():assert (DIST/entry['image']).is_file()
