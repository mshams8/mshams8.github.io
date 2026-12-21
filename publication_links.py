"""Keep publication links in sync after a release restores older homepage HTML."""
import argparse
from datetime import date
from pathlib import Path
import re

DIST = Path(__file__).resolve().parent / "dist"
FILENAME = "Mohamed-Shamseldein-Publications.txt"
MONTHS = "January February March April May June July August September October November December".split()


def publication_date():
    text = (DIST / "downloads" / FILENAME).read_text("utf-8-sig")
    match = re.search(r"^Updated (\w+) (\d{1,2}), (\d{4})$", text, re.M)
    if not match:
        raise ValueError(f"Missing update date in {FILENAME}")
    return date(int(match[3]), MONTHS.index(match[1]) + 1, int(match[2]))


def sync(write=False):
    updated = publication_date()
    label = f"{MONTHS[updated.month - 1]} {updated.day}, {updated.year}"
    for rel in ("index.html", "publications/index.html"):
        path = DIST / rel
        original = path.read_bytes().decode("utf-8")
        text, count = re.subn(re.escape(FILENAME) + r'(?:\?v=\d{8})?(?=")',
                              f"{FILENAME}?v={updated:%Y%m%d}", original)
        if count != 1:
            raise ValueError(f"Expected one publication download in {rel}")
        if rel == "index.html":
            text, count = re.subn(r"Download the complete publication list \(updated [^)]+\)",
                                  f"Download the complete publication list (updated {label})", text)
            if count != 1:
                raise ValueError("Missing publication update label")
            # Repair the old abbreviated card only. Preserve future editorial changes.
            text = re.sub(
                r'<p>Global Energy Interconnection</p>(\s*)<p>(<a class="text-link" '
                r'href="https://doi\.org/(10\.1016/j\.gloei\.2026\.08\.002)"[^>]*>View publication</a>)</p>',
                r'<p>M. Shamseldein · Global Energy Interconnection · Advance online publication</p>'
                r'\1<p>\2 · DOI: \3</p>', text)
        if text != original:
            if not write:
                raise SystemExit(f"Stale publication details in {rel}. Run python publication_links.py --write")
            path.write_bytes(text.encode("utf-8"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    sync(parser.parse_args().write)
