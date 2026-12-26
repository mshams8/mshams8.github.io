"""Local release checks. Optional --network verifies public teaching URLs. --live checks deployment."""
import concurrent.futures as futures, subprocess, json, sys, runpy
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote
from xml.etree import ElementTree as ET
from bs4 import BeautifulSoup as Soup
import requests
from build_learning import BASE,B,C,LABS,LINKS,VIDEOS,lab,source,D,ARCHIVE,watch,BOOK_STEM,COURSE_STEM,RELEASE
from build_publications import RECORDS
import publication_links
publication_links.sync()
dist=Path(__file__).parent/'dist'
siteurls={x.text for x in ET.parse(dist/'sitemap.xml').iter() if x.tag.endswith('}loc')}
assert {x.text for x in ET.parse(dist/'sitemap-index.xml').iter() if x.tag.endswith('}loc')}=={BASE+'sitemap.xml',B+'sitemap.xml'}
html=list(dist.rglob('*.html'));targets=[];ids={};resources=set();schemas=[];events=set()
def canonical(f):return BASE+f.relative_to(dist).as_posix().removesuffix('index.html')
assert siteurls=={canonical(f) for f in html}|{BASE+'publications/'+r['pdf'] for r in RECORDS if 'pdf' in r}
for f in html:
 doc=Soup(f.read_text('utf8'),'html.parser');path=canonical(f)
 assert doc.select_one('link[rel=canonical]')['href']==path and len(doc.select('h1'))==1,f
 assert doc.select_one('script[src*="statistics.js"]')
 assert not doc.select_one('meta[name=robots][content*=noindex]')
 for cutaway in doc.select('img[src$="campus-cutaway.webp"]'):
  assert 'cutaway' in cutaway.get('alt', '').casefold(), (f, 'Describe the campus cutaway in the image alternative')
  caption = cutaway.find_parent('figure').select_one('figcaption, a[href*=Figure_1_1] > span')
  assert caption and 'power-path diagram' not in caption.get_text(' ', strip=True).casefold(), (f, 'Caption describes the previous schematic')
 names=[t['id'] for t in doc.select('[id]')]
 assert len(names)==len(set(names)),f;ids[path]=set(names)
 for tag in doc.select('script[type="application/ld+json"]'):
  item=json.loads(tag.string);schemas.extend(item.get('@graph',[item]))
 for x in doc.select('a[href],link[href],img[src],script[src]'):
  target=urljoin(path,x.get('href',x.get('src')));u=urlsplit(target)
  assert u.scheme in ('https','mailto'),(f,u)
  if target.startswith(B):resources.add(target)
  elif target.startswith(BASE):targets.append((f,unquote(u.path[1:]),u.fragment))
  if x.has_attr('data-goatcounter-click'):events.add(x['data-goatcounter-click'])
for page,p,anchor in targets:
 f=dist/p
 if f.is_dir():f=f/'index.html'
 assert f.is_file(),(page,p)
 if anchor:assert anchor in ids[canonical(f)],(page,p,anchor)
assert len([v for v in schemas if v['@type']=='VideoObject'])==len(VIDEOS)
assert all(any(v['@type']==t for v in schemas) for t in ['Book','Person','Course','ScholarlyArticle','VideoObject'])
assert all(any(r['slug']==k for r in RECORDS) for k in LINKS)
for n in LABS:
 assert lab(n) in resources
 assert 'lab-%02d'%n in events and 'python-%02d'%n in events
for i in VIDEOS:assert 'video-'+i in events
programs=list((dist/'downloads/python').glob('*.py'))
assert len(programs)==len(LABS)+1
screen=runpy.run_path(str(dist/'downloads/python/connection-40mw.py'))['screen']
for guarantee in range(41):
 rows=screen(105,40,guarantee,[70,80,90,100])
 assert rows==[(i,40-need,need,max(need-guarantee,0)) for i,need in enumerate([5,15,25,35])]
for f in programs:
 x=subprocess.run([sys.executable,'-I','-X','utf8',str(f)],capture_output=True,text=True,encoding='utf8',timeout=8)
 assert x.returncode==0 and x.stdout.strip(),(f,x.stderr)
 if f.stem=='connection-40mw':assert '3 | 5 | 35 | 10' in x.stdout
for x in ['bib','ris','json']:
 book_text=(dist/f'downloads/{BOOK_STEM}.{x}').read_text('utf8')
 course_text=(dist/f'downloads/{COURSE_STEM}.{x}').read_text('utf8')
 assert B in book_text and (ARCHIVE["doi"] == D or ARCHIVE["doi"] not in book_text) and RELEASE['book'] in book_text
 assert C in course_text and RELEASE['course'] in course_text
 if D: assert D in book_text and D in course_text
assert len(LABS)==RELEASE['experiments']
assert all(item['bookEdition']==RELEASE['book'] and item['numberOfPages']==RELEASE['pages']
           and item.get('identifier') == ('https://doi.org/'+D if D else None) and item['creativeWorkStatus'].lower() == RELEASE['status'].lower() for item in schemas if item['@type']=='Book')
assert all(item['version']==RELEASE['course'] for item in schemas if item['@type']=='Course')
if '--network' in sys.argv:
 from sync_learning_release import release_data
 def public_file(path):
  response=requests.get(urljoin(B,path),timeout=30)
  response.raise_for_status()
  return response.content
 live,_=release_data(public_file)
 assert live==RELEASE,('Refresh learning-release.json from the published edition',live,RELEASE)
print('Passed:',len(html),'pages,',len(targets),'local references,',len(events),'event labels,',len(schemas),'structured records,',len(LINKS),'research pathways,',len(VIDEOS),'videos and',len(programs),'Python programs.',flush=True)
def verify(url):
 try:
  dest=urlsplit(url)
  req=requests.get(url,timeout=17)
  if req.status_code!=200:return (url,req.status_code)
  if dest.fragment:
   if not Soup(req.content,'html.parser').find(id=dest.fragment):return(url,'anchor missing')
  if '--live' in sys.argv and url.startswith(BASE) and not url.startswith(B):
   f=dist/dest.path.lstrip('/')
   if f.is_dir():f=f/'index.html'
   local=f.read_bytes()
   if req.content!=local:
    if f.suffix not in ('.css','.js','.xml','.svg','.html','.txt','.bib','.ris','.json','.py'):return(url,'different file')
    if req.content.replace(b'\r\n',b'\n')!=local.replace(b'\r\n',b'\n'):return(url,'different file')
 except Exception as e:return (url,str(e)[:95])
if '--network' in sys.argv or '--live' in sys.argv:
 urls=sorted(resources|{'https://doi.org/'+s for s in (D,ARCHIVE['doi']) if s}) if '--network' in sys.argv else [canonical(f) for f in dist.rglob('*') if f.is_file() and f.name!='.nojekyll']
 with futures.ThreadPoolExecutor(6) as pool:errors=[a for a in pool.map(verify,urls) if a]
 print('Remote checks',len(urls),'problems',len(errors),errors[:12]);sys.exit(int(bool(errors)))
