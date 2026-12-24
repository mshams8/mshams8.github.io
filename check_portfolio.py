"""Exercise the teaching resources and dossier pages in an isolated headless browser."""
import argparse
from urllib.parse import urljoin
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import threading

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from build_portfolio import PROGRAMS, TOPICS, public_targets
from build_learning import DIST

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

def audit_html(next_learning):
    targets = public_targets(next_learning)
    for path in DIST.rglob("*.html"):
        soup = BeautifulSoup(path.read_text(encoding="utf8"),"html.parser")
        assert soup.html.get("lang") == "en", path
        assert soup.title and soup.title.string.strip(), path
        for attr in ("og:title","og:description","og:type","og:url","og:image"):
            assert soup.find("meta",property=attr).get("content"), (path,attr)
        assert all(img.has_attr("alt") for img in soup.select("img")), path
        for item in soup.select("a[href],img[src],script[src]"):
            value = item.get("href",item.get("src","")).strip().lower()
            assert not value.startswith(("file:", "localhost", "http://", "c:\\", "d:\\")),(path,value)
    hub=BeautifulSoup((DIST/"learn/index.html").read_text(encoding="utf8"),"html.parser")
    base="https://mshams8.github.io/learn/"
    actual={urljoin(base,x["href"]) for x in hub.select("main .paths a[href],main .route-list a[href],main #resources a[href]")}
    expected={urljoin(base,url) for url in targets.values()}
    assert expected<=actual,expected-actual
    opposite=set(public_targets(not next_learning).values())-set(targets.values())
    assert not {urljoin(base,u) for u in opposite}.intersection(actual)
    assert len(TOPICS)==9 and len(PROGRAMS)==4

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--next-learning",action="store_true")
    parser.add_argument("--chrome",help="Path to a local Chromium browser.")
    args=parser.parse_args()
    audit_html(args.next_learning)
    pages=["","learn/","publications/","professional/experience.html","professional/speaking.html","research/","topics/"]
    pages += ["research/"+key+".html" for key in PROGRAMS]
    pages += ["topics/"+key+".html" for key in TOPICS]
    server=ThreadingHTTPServer(("127.0.0.1",0),partial(QuietHandler,directory=str(DIST)))
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=args.chrome,headless=True)
            for width,height in ((390,844),(820,1180),(1440,900)):
                tab=browser.new_page(viewport={"width":width,"height":height},reduced_motion="reduce")
                errors=[]
                tab.on("pageerror",lambda e:errors.append(str(e)))
                for route in pages:
                    assert tab.goto(f"http://127.0.0.1:{server.server_port}/"+route,wait_until="domcontentloaded").ok
                    overflow=tab.evaluate("document.documentElement.scrollWidth>innerWidth+1")
                    assert not overflow,(width,route,"horizontal overflow")
                    assert tab.locator("h1").count()==1 and tab.locator("h1").is_visible()
                    if route in ("topics/","research/"):
                        query=tab.get_by_role("searchbox")
                        query.fill("zzzzzzz")
                        assert tab.locator('[data-resource]:visible').count()==0
                        assert tab.get_by_role("status").inner_text()=="0 results"
                        query.fill("voltage" if route=="topics/" else "hydrogen")
                        assert tab.locator('[data-resource]:visible').count() > 0
                        query.fill("")
                    if route=="topics/voltage-ride-through.html":
                        tab.keyboard.press("Tab");tab.keyboard.press("Enter")
                        assert tab.evaluate("document.activeElement.id")=="main"
                assert not errors,(width,errors)
                tab.close()
            # The complete directory remains navigable when client scripts are disabled.
            tab=browser.new_page(java_script_enabled=False)
            tab.goto(f"http://127.0.0.1:{server.server_port}/topics/")
            assert tab.locator('[data-resource]:visible').count()==9
            browser.close()
    finally:
        server.shutdown();server.server_close()
    print(f"Verified metadata, production routing and {len(pages)*3} browser layouts, keyboard access and no-JavaScript discovery.")

if __name__=="__main__":
    main()
