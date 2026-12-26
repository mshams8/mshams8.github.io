"""Refresh the portfolio's Python directory from local, published lab metadata."""
from pathlib import Path
from html import escape
import re,json,sys
from build_learning import LABS,lab,source
root=Path(__file__).resolve().parent/'dist'
def render(index):
    items=json.loads(index.read_text('utf8'))
    legacy={lab(i):i for i in LABS}
    assert len(items)==len(legacy)==45
    result=['<details class="container" style="margin:1.25rem auto"><summary style="cursor:pointer;font-weight:650">Experiment directory and Python files · 45 labs</summary><p>Choose a worked guide, run a model in your browser or download its Python calculation. The numbers follow the course catalogue.</p><ol style="list-style:none;padding:0">']
    for j,item in enumerate(items,1):
        assert j==item['number']
        i=legacy[item['experiment']]
        code=(root/'learn'/source(i)).read_text('utf8').replace('deg C','°C')
        assert code==(index.parent.parent/'labs/python'/item['python'].split('/')[-1]).read_text('utf8')
        result.append(f"""<li style="border-top:1px solid #99acab;padding:.75rem 0;overflow-wrap:anywhere"><a href="{item['url']}">Lab {j:02d} · {escape(item['title'])}</a>
        <div style="display:flex;flex-wrap:wrap;gap:1.5rem"><a data-goatcounter-click="lab-{i:02d}" aria-label="Run Lab {j:02d}" href="{escape(item['experiment'])}">Run experiment</a>
        <a data-goatcounter-click="python-{i:02d}" href="{escape(source(i))}" download="{item['python'].split('/')[-1]}" aria-label="Python for Lab {j:02d}">Python</a></div></li>""")
    result.append('</ol></details>')
    p=root/'learn/index.html'
    t=re.sub('<!--directory-->.*?<!--/directory-->','',p.read_text('utf8'),flags=re.S)
    marker='</main>'
    assert t.count(marker)==1
    p.write_text(t.replace(marker,'<!--directory-->'+'\n'.join(result)+'<!--/directory-->'+marker),encoding='utf8',newline='\n')
if __name__=='__main__':render(Path(sys.argv[1]))
