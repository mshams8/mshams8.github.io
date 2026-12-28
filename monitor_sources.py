"""Weekly change detection. Output is for editorial review only, outside dist."""
import html
import csv, hashlib, json, os, re, sys
from pathlib import Path
from urllib.parse import urljoin,urlsplit
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from bs4 import BeautifulSoup
import requests

root=Path(__file__).resolve().parent
indices={
    "NERC projects and events":"https://www.nerc.com/sitemap.xml",
    "NERC white papers":"https://www.nerc.com/our-work/white-papers",
    "NERC standards in development":"https://www.nerc.com/standards/reliability-standards-under-development",
    "ESIG reports":"https://www.esig.energy/reports-briefs/",
    "PJM news":"https://insidelines.pjm.com/feed/",
    "ERCOT large load process":"https://www.ercot.com/services/rq/large-load-integration",
    "PNNL publications":"https://www.pnnl.gov/publications",
    "EPRI research":"https://www.epri.com/research"
}
relevant=re.compile(r'large[-_ ]?(?:electric[-_ ]?)?loads?|data[-_ ]?cent(?:er|re)|computational[-_ ]?load|inverter[-_ ]based[-_ ]load|load[-_ ]ride[-_ ]through|project[-_ ]2026[-_ ]03',re.I)

def extract(url,body):
    if body.startswith(b'%PDF'):
        return {"sha256":hashlib.sha256(body).hexdigest(),"links":[]}
    if url.endswith('.pdf'):raise ValueError('PDF unavailable')
    if url.endswith(('.xml','/feed/')):
        from xml.etree import ElementTree as ET
        try:
            tree=ET.fromstring(body)
        except ET.ParseError as exc:
            raise ValueError('unreadable feed') from exc
        links=set()
        for item in tree.iter():
            if item.tag.split('}')[-1] not in {'url','item','entry'}:continue
            for node in item:
                if node.tag.split('}')[-1] not in {'loc','link'}:continue
                url2=(node.get('href') or node.text or '').strip()
                if url2.startswith('https://') and urlsplit(url2).hostname==urlsplit(url).hostname and relevant.search(' '.join(item.itertext())+' '+url2):
                    links.add(url2)
        if not links and url.endswith('.xml'):raise ValueError('missing sitemap records')
        return {"sha256":hashlib.sha256('\n'.join(sorted(links)).encode()).hexdigest(),"links":sorted(links)}
    soup=BeautifulSoup(body,'html.parser')
    if soup.title and re.search(r'just a moment|access denied|one moment|not found|captcha',soup.title.get_text(),re.I):
        raise ValueError('manual access required')
    links=set()
    for node in soup.select('a[href],loc,item link,item guid'):
        href=node.get('href') or node.get_text(strip=True)
        if not href:continue
        dest=urljoin(url,href).split('#')[0]
        if urlsplit(dest).scheme=='https' and urlsplit(dest).hostname==urlsplit(url).hostname and relevant.search(dest+' '+node.get_text(' ',strip=True)):
            links.add(dest)
    # Some NERC publication tables are embedded in the public page before rendering.
    if urlsplit(url).hostname=='www.nerc.com' and not url.endswith('.xml'):
        raw=html.unescape(body.decode('utf8','replace')).replace('\\"','"')
        for href in re.findall(r'"((?:https://www.nerc.com)?/(?:globalassets|standards)/[^"\s<>]+)"',raw):
            if relevant.search(href):
                links.add(urljoin(url,href))
    for tag in soup.select('script,style,header,footer,nav,noscript,svg'):tag.decompose()
    main=soup.find('main') or soup
    content=' '.join(main.stripped_strings)
    if url in indices.values() and links:
        content='\n'.join(sorted(links))
    if len(content)<80 and not links:content=' '.join(soup.stripped_strings)
    if len(content)<80 and not links:raise ValueError('insufficient readable text')
    return {"sha256":hashlib.sha256(content.encode()).hexdigest(),"links":sorted(links)}

def fetch(url):
    try:
        with requests.get(url,headers={'User-Agent':'ShamseldeinResearchMonitor/1.0 (+https://mshams8.github.io/)'},timeout=(6,18),stream=True) as r:
            r.raise_for_status()
            if not r.url.startswith('https://'):raise ValueError('unexpected redirect')
            data=bytearray()
            for chunk in r.iter_content(65536):
                data.extend(chunk)
                if len(data)>16000000:raise ValueError('large response')
            return extract(url,bytes(data))
    except requests.HTTPError as ex:return {'error':'HTTP '+str(ex.response.status_code)}
    except (requests.RequestException,ValueError) as ex:return {'error':type(ex).__name__}

def status(old,new):
    if 'error' in new:return 'Manual check'
    if not old:return 'First observation'
    return 'Unchanged' if old==new else 'Review change'

def main():
    with (root/'resources.psv').open(encoding='utf8') as f:
        urls={r['url']:r['name'] for r in csv.DictReader(f,delimiter='|')}
    urls.update({url:name for name,url in indices.items()})
    path=root/'source_baseline.json'
    baseline=json.loads(path.read_text('utf8')) if path.exists() else {}
    with ThreadPoolExecutor(4) as pool:
        data=dict(zip(urls,pool.map(fetch,urls)))
    report=['## Engineering sources | '+datetime.now(timezone.utc).date().isoformat(),'','Review source changes before editing the catalogue. A failed check leaves the previous baseline in place. See the JSON artifact for new links.','']
    proposal=baseline.copy()
    items=[]
    for url,result in data.items():
        old=baseline.get(url)
        state=status(old,result)
        added=sorted(set(result.get('links',[]))-set((old or {}).get('links',[])))
        items.append(dict(source=url,status=state,added=added,observation=result))
        if 'error' not in result:proposal[url]=result
        if state!='Unchanged':
            report.append(f"- {state} · [{urls[url]}]({url}) · "+result.get('error',str(len(added))+' candidate links'))
    good=sum('error' not in x for x in data.values())
    report+=['',f'{good} of {len(data)} retrieved. The public pages and review dates remain unchanged.']
    summary='\n'.join(report)
    print(summary)
    out=root/'qa'/'review'
    out.mkdir(parents=True,exist_ok=True)
    for name,values in [('observations',items),('proposed-baseline',proposal)]:
        (out/(name+'.json')).write_text(json.dumps(values,indent=2,sort_keys=True)+'\n',encoding='utf8')
    (out/'summary.md').write_text(summary,encoding='utf8')
    if os.getenv('GITHUB_STEP_SUMMARY'):
        if good < len(data):print('::warning::Some sources require a manual check. See the workflow summary.')
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a',encoding='utf8') as f:f.write(summary+'\n')
    if not good:sys.exit(1)

if __name__=='__main__':main()
