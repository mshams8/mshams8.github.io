"""Check browser/Python parity, default worksheets and optional book/course links."""
import itertools
import json
import runpy
import subprocess
import sys
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
model = runpy.run_path(str(ROOT/'dist/downloads/python/connection-40mw.py'))
cases = list(itertools.product([1, 20, 40, 500, 10000], [0, 5, 35, 450, 10000],
                              [0, 1, 10, 20, 10000], [0, 1, 25, 40, 110, 10000], [1, 2, 4, 5, 10]))
cases = [c for c in cases if c[0] >= c[3]] + [(40,35,10,r,4) for r in range(41)]
test_js = """
const f=require('./dist/assets/connection-lab.js').assess;
const data=JSON.parse(require("fs").readFileSync(0,"utf8"));
console.log(JSON.stringify(data.map(([demand,capacity,growth,relief,year])=>{
 const r=f({demand,capacity,growth,relief,year});
 return [r.first?.y ?? -1, r.rows.map(v=>[v.y,v.space,v.need,v.gap])];
})));
"""
data = json.loads(subprocess.run(['node','-e',test_js], input=json.dumps(cases), text=True,
                                  cwd=ROOT,capture_output=True,check=True).stdout)
assert len(data)==len(cases)
for values,(first,rows) in zip(cases,data):
    d,h,g,c,n = values
    ref = [[i,h-g*i,max(0,d+g*i-h),max(0,d-c+g*i-h)] for i in range(n)]
    assert rows==ref==[list(v) for v in model['plan'](*values)], values
    assert first==next((v[0] for v in ref if v[3]),-1)
for invalid in [(0,0,0,0,1),(40,35,10,41,4),(40,35,10,20,0),(10,5,0,0,11),(1,-2,0,0,1),(5,0,.5,1,1)]:
    try:
        model['plan'](*invalid)
        raise AssertionError(invalid)
    except ValueError:
        pass
print('JS and Python agree for',len(cases),'scenarios and',sum(c[-1] for c in cases),'periods.')
if len(sys.argv)>1:
    book=Path(sys.argv[1]).resolve()
    for folder in [book,book/'course']:
        doc=BeautifulSoup((folder/'index.html').read_text('utf8'),'html.parser')
        assert len(doc.select('#connection-lab input[type="number"]'))==5
        assert len(doc.select('#connection-lab'))==1 and doc.select_one('#case-40mw')
        for name in ['connection-lab.js','connection-lab.css']:
            assert (folder/'assets'/name).read_text('utf8')==(ROOT/'dist/assets'/name).read_text('utf8')
        assert (folder/'assets/research/connection-planner.py').read_text('utf8')==(ROOT/'dist/downloads/python/connection-40mw.py').read_text('utf8')
        cases_checked=0
        for p in folder.glob('*.html'):
            s=p.read_text('utf8')
            assert 'Can you offer the full 40 MW?' not in s and 'Can you connect 40 MW?' not in s
            if 'id="project"' not in s: continue
            cases_checked+=1
            part=BeautifulSoup(s,'html.parser').select_one('#project')
            assert part.select_one('h2').get_text(strip=True)=='Can you offer a firm connection?'
            assert part.select_one('a[href="index.html#connection-lab"]')
            assert len(part.select('nav a[data-stage]'))==4
            for a in part.select('nav a[data-stage]'):
                assert (folder/a['href'].split('#')[0]).is_file()
        assert cases_checked==4
        json.loads((folder/'agent-index.json').read_text('utf8'))
    print('Both offline copies, 8 teaching steps and their navigation links passed.')
