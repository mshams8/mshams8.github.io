"""Refresh only the marked planner sections and their offline assets in a book checkout."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
START, END = '<!-- connection lab -->', '<!-- end connection lab -->'


def sync(book):
    for folder, step in [(book, 'chapter-10.html'), (book / 'course', 'capacity-and-investment.html')]:
        page = folder / 'index.html'
        source = page.read_text(encoding='utf8')
        assert source.count(START) == source.count(END) == 1 and (folder / step).exists()
        links = ('<a href="assets/research/connection-planner.py" download>Python model</a>'
                 f'<a href="{step}#project">Work through the book case →</a>')
        markup = ((ROOT / 'connection_lab.html').read_text(encoding='utf8').strip()
                  .replace('LAB_ID', 'connection-lab')
                  .replace('LAB_TITLE', 'Can the grid accommodate a new data center?')
                  .replace('LAB_LINKS', links))
        updated = source.split(START)[0] + START + '\n' + markup + '\n' + END + source.split(END)[1]
        page.write_text(updated, encoding='utf8', newline='\n')
        for name in ['connection-lab.js', 'connection-lab.css']:
            (folder / 'assets' / name).write_bytes((ROOT / 'dist/assets' / name).read_bytes())
        (folder / 'assets/research/connection-planner.py').write_bytes(
            (ROOT / 'dist/downloads/python/connection-40mw.py').read_bytes())


if __name__ == '__main__':
    sync(Path(sys.argv[1]).resolve())
