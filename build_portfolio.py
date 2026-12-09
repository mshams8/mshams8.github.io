"""Build author-owned research programs, topic notes and professional pages."""
import json
from html import escape
from pathlib import Path

import build_learning as learning
from research_content import CHECKS, PROGRAMS, TOPICS

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
SITE = learning.BASE
BOOK = learning.B
COURSE = learning.C
CV = "../downloads/Mohamed-Shamseldein-Academic-CV.pdf"
RESUME = "../downloads/Mohamed-Shamseldein-Industry-Resume.pdf"

def link(href, label):
    return f'<a href="{escape(href, quote=True)}">{escape(label)}</a>'

def links(items):
    return '<ul class="route-list">' + ''.join(f'<li>{link(href, text)}</li>' for href, text in items) + '</ul>'

def part(title, text):
    return f'<section><h2>{escape(title)}</h2><p>{escape(text)}</p></section>'

def block(title, markup):
    return f'<section><h2>{escape(title)}</h2>{markup}</section>'

def page(path, title, description, contents, kind="WebPage"):
    url = SITE + path.removesuffix("index.html")
    graph = {"@context":"https://schema.org","@type":kind,"@id":url,"name":title,
             "description":description,"author":{"@id":SITE+"#author"},"inLanguage":"en","url":url,"isAccessibleForFree":True}
    nav = [("../#about","About"),("../professional/experience.html","Experience"),("../research/","Research"),
           ("../publications/","Publications"),("../learn/","Learning"),("../learn/#experiments","Engineering labs"),
           ("../professional/speaking.html","Speaking and recognition"),("../#contact","Contact")]
    html = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} | Mohamed Shamseldein</title><meta name="description" content="{escape(description,quote=True)}">
<link rel="canonical" href="{url}"><meta property="og:title" content="{escape(title,quote=True)}">
<meta property="og:description" content="{escape(description,quote=True)}"><meta property="og:url" content="{url}">
<meta property="og:type" content="{'article' if kind == 'TechArticle' else 'website'}"><meta property="og:image" content="{SITE}assets/campus-cutaway.webp">
<meta name="twitter:card" content="summary_large_image"><link rel="icon" href="../assets/favicon.svg">
<link rel="stylesheet" href="../assets/portfolio.css"><script defer src="../assets/topics.js"></script>
<script type="application/ld+json">{json.dumps(graph,ensure_ascii=False).replace("<", chr(92)+"u003c")}</script><script defer src="../assets/statistics.js?v=2"></script></head>
<body><a class="skip" href="#main">Skip to content</a><header><div class="mast"><a class="name" href="../">Mohamed Shamseldein</a>
<nav aria-label="Main navigation">{''.join(link(href, label) for href,label in nav)}</nav></div></header>
<main id="main" tabindex="-1"><div class="intro"><h1>{escape(title)}</h1><p>{escape(description)}</p></div>{contents}</main>
<footer>{link("../learn/#scope","Educational use and evidence")} · {link("../","Personal website")} · {link("../#contact","Contact")} · {link("../learn/","Engineering Knowledge Centre")}</footer></body></html>'''
    output = DIST / path
    output.parent.mkdir(exist_ok=True)
    output.write_text(html+'\n',encoding="utf8",newline="\n")
    return url

def reading(chapter, experiment, film):
    lesson = {5:"connection-assessment", 9:"operating-handover"}.get(chapter) or learning.LABS[chapter][0]
    return links([(BOOK+f"chapter-{chapter:02d}.html",f"Read Chapter {chapter}"),
                  (COURSE+lesson+".html","Study the lesson · "+lesson.replace("-"," ")),
                  (learning.lab(experiment),learning.LABS[experiment][2]),
                  (learning.watch(film),learning.VIDEOS[film]["title"])])

def bibliography(slugs, publications):
    return '<ul class="research-list">'+''.join(
        '<li>'+link("../publications/"+slug+".html",publications[slug]["title"])+
        '<small>'+escape(publications[slug]["kind"]+' · '+(publications[slug]["year"] or publications[slug]['source']))+'</small></li>'
        for slug in slugs)+'</ul>'

def catalogue(entries, label):
    return (f'<div data-search hidden><label for="topic-search">Search {escape(label)}</label>'
            '<input type="search" id="topic-search" autocomplete="off"><span id="search-count" role="status"></span></div>'
            '<div class="route-cards">'+''.join(f'<article data-resource><h2>{link(href,title)}</h2><p>{escape(description)}</p></article>'
            for href,title,description in entries)+'</div>')

def public_targets(next_learning=False):
    if next_learning:
        return {"labs":BOOK+"labs/","requirements":BOOK+"requirements/","capstone":COURSE+"capstone-300.html",
                "comparison":BOOK+"research/model-comparison/"}
    return {"labs":"#experiments","requirements":BOOK+"appendix-d.html","capstone":COURSE+"connection-decision.html#decision-rubric",
            "comparison":learning.lab(19)}

def knowledge_resources(next_learning):
    target = public_targets(next_learning)
    items = [(BOOK,"Read the technical book"),(COURSE,"Work through the engineering course"),(target['labs'],"Run a laboratory"),
             (BOOK+"research-library.html","Find a primary source"),(target["requirements"],"Compare requirements by jurisdiction"),
             (BOOK+"studies.html","Explore field cases and films"),("videos.html","Browse the video library"),
             ("../topics/","Browse engineering topics"),(target["capstone"],"Write a connection recommendation"),
             ("../downloads/commissioning-record.md","Download a commissioning record template (Markdown)"),
             ("../downloads/connection-decision-record.md","Download a connection recommendation template (Markdown)"),
             (COURSE+"assets/research/readme.txt","Read the teaching data dictionary and attribution"),
             (BOOK+"assets/Python-experiments.zip","Download the Python teaching code (ZIP)"),
             (target["comparison"],"Compare predictions with a held-out disturbance")]
    groups = [
        ("Study and investigate", [0,1,2,5,6,7]),
        ("Find evidence", [3,4,11,12,13]),
        ("Record a decision", [8,9,10]),
    ]
    cards = "".join('<div><h3>'+label+'</h3>'+links([items[index] for index in indices])+'</div>' for label,indices in groups)
    scope = ('<div id="scope"><h3>Educational use and evidence</h3><p>These are personal educational resources. '
             'A teaching calculation illustrates its stated assumptions. A connection decision requires applicable local requirements, '
             'project-specific evidence, validated models and the responsible authority’s approval. Completing a lesson records personal progress. '
             'Professional certification is a separate process. Views are the author’s own.</p></div>')
    return '<section id="resources" class="container knowledge-links"><h2>Find an engineering resource</h2><div class="knowledge-groups">'+cards+'</div>'+scope+'</section>'

def build(records):
    publications = {r["slug"]:r for r in records}
    urls = []
    for slug, p in PROGRAMS.items():
        body = part("Engineering challenge",p.challenge)+part("Method",p.method)+part("Research contributions",p.result)
        body += block("Selected publications",bibliography(p.evidence,publications))+part("Software and teaching data",p.software)
        body += block("Study the methods",reading(p.chapter,p.experiment,p.film))+part("Open research question",p.direction)
        body += block("Collaboration","<p>"+escape(p.collaborate)+"</p>"+link("../#contact","Discuss a research question"))
        body += block("Related engineering topics",links([("../topics/"+s+".html",TOPICS[s].title) for s in p.topics]))
        urls.append(page("research/"+slug+".html",p.title,p.question,body))
    urls.append(page("research/index.html","Power-system research programs","Explore four connected areas through their engineering questions, publications, methods and learning resources.",
                     catalogue([(s+".html",p.title,p.question) for s,p in PROGRAMS.items()],"research programs"),"CollectionPage"))
    for slug,t in TOPICS.items():
        body = part("Engineering question",t.question)+part("How to investigate",t.action)+part("What limits the conclusion",t.limit)
        body += part("Illustrative engineering check",CHECKS[slug])
        if slug == "perc-models":
            body += block("Model documentation",links([
                ("https://www.powerworld.com/files/Power-Electronic-Reconnecting-and-Ceasing-PERC1-Load-Model.pdf","PowerWorld · PERC1 block diagram and logic"),
                ("https://www.powerworld.com/WebHelp/Content/TransientModels_HTML/Load%20Characteristic%20PERC2.htm","PowerWorld · PERC2 logic and model parameters")]))
        body += block("Read, calculate and watch",reading(t.chapter,t.experiment,t.film))
        body += block("Research and related topics",bibliography((t.paper,),publications)+links([
            ("../research/"+t.program+".html",PROGRAMS[t.program].title),(t.related+".html",TOPICS[t.related].title),
            ("./","All technical topics")]))
        urls.append(page("topics/"+slug+".html",t.title,t.summary,body,"TechArticle"))
    urls.append(page("topics/index.html","Data center engineering topics","Choose a question to find a field or modelling consideration, a worked lesson and the underlying research.",
                     catalogue([(s+".html",t.title,t.summary) for s,t in TOPICS.items()],"engineering topics"),"CollectionPage"))
    body = part("2026–present · Principal Power System Engineer, IESO","Leads technical work on large-load integration, including performance requirements, modelling, assessment and operational considerations. Mentors engineers and coordinates technical contributions to the connection process.")
    body += part("August 2013–2026 · Power-system engineering roles, IESO","Progressive responsibilities included connection assessments, reliability studies and operating limits for generation, storage, transmission and large loads. Served eight months as Acting Manager of the Connection Assessment North team.")
    body += part("2016–present · Assistant Professor, Ain Shams University","Academic appointment in Electrical Power and Machines, on approved leave while based in Canada. IESO is the primary employer.")
    body += part("2008–2013 · Lecturer and Research and Teaching Assistant, University of Waterloo","Taught Power Electronics and Motor Drives Analysis (MTE 420), supported engineering courses and laboratories, and advised a four-student capstone project in 2012. Doctoral research covered photovoltaic array design.")
    body += part("2003–2008 · Research and Teaching Assistant, Ain Shams University","Supported tutorials and laboratories and studied wind-generator response during faults.")
    body += block("Professional records",links([(CV,"Public academic CV"),(RESUME,"Public industry résumé"),("../professional/speaking.html","Teaching, speaking and service"),("../research/","Research programs")]))
    urls.append(page("professional/experience.html","Professional experience","Engineering practice, academic appointments and teaching in electric power systems.",body))
    body = part("Invited workshop · IEEE SmartGridComm, 2025","Invited speaker and panel participant at the workshop on AI for Energy and Energy for AI.")
    body += block("CIGRE Energy Forum · Calgary, 2026","<p>Presented work on large-load integration into the Ontario power system.</p>"+link("../publications/cigre-2026-large-loads.html","Conference paper and public author copy"))
    body += block("Research awards",links([("https://www.newswire.ca/news-releases/energy-storage-canada-recognizes-leadership-and-innovation-at-2026-awards-891861589.html","Energy Storage Canada · 2026 Foundational Research in Energy Storage Award"),("https://www.esig.energy/2026-excellence-award-winners/","ESIG · shared 2026 Excellence Award")]))
    body += part("Professional service","A lead author on the ESIG report Reliability Impacts of Large Loads, an IESO representative on NERC Project 2023-05 and an acknowledged contributor to emerging large-load guidance.")
    body += part("Teaching and mentoring","Teaching includes Waterloo’s power electronics course and capstone advising. Public resources extend this work through measured cases, engineering calculations and self-paced studies.")
    body += block("Sources and invitations",links([(CV,"Teaching, appointments and professional service · academic CV"),(RESUME,"Speaking and panel participation · industry résumé"),("../learn/","Engineering Knowledge Centre"),("../#contact","Contact Mohamed about a technical talk")]))
    urls.append(page("professional/speaking.html","Speaking, teaching and recognition","Selected presentations, professional service and recognition in power-system engineering.",body))
    return urls
