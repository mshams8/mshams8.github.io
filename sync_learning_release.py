"""Refresh the portfolio's edition data and downloads from a published book checkout."""
import argparse
import io
import json
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
SNAPSHOT = ROOT / "learning-release.json"


def release_data(read):
    book = json.loads(read("agent-index.json"))
    course = json.loads(read("course/agent-index.json"))
    if book["status"] != "published" or course["status"] != "published":
        raise ValueError("Both editions must be published")
    if book["edition_doi"] != course["archive_doi"]:
        raise ValueError("The book and course refer to different archives")
    from pypdf import PdfReader
    pages = len(PdfReader(io.BytesIO(read("Data-Center-Grid-Integration.pdf"))).pages)
    with ZipFile(io.BytesIO(read("assets/Python-experiments.zip"))) as archive:
        scripts = {Path(p).name: archive.read(p) for p in archive.namelist() if p.endswith(".py")}
    editions = {
        "book": book["edition"], "course": course["edition"], "doi": book["edition_doi"],
        "date": book["datePublished"], "course_date": course["datePublished"], "pages": pages,
        "chapters": sum(e["label"].startswith("Chapter ") for e in book["entries"]),
        "lessons": sum(e["label"].startswith("Lesson ") for e in course["entries"]),
        "experiments": len(scripts),
    }
    return editions, scripts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    args = parser.parse_args()

    def read(rel):
        return (args.checkout / rel).read_bytes()

    editions, scripts = release_data(read)
    downloads = ROOT / "dist" / "downloads"
    for kind, prefix in [("book", ""), ("course", "course/")]:
        stem = kind + "-" + editions[kind].replace(".", "-")
        for suffix in ["bib", "ris", "json"]:
            filename = f"{stem}.{suffix}"
            (downloads / filename).write_bytes(read(f"{prefix}assets/citations/{filename}"))
    course = json.loads(read("course/agent-index.json"))
    advanced = {Path(e["python"]).stem for e in course["engineering_experiments"]}
    for name, data in scripts.items():
        path = Path(name)
        _, _, suffix = path.stem.partition("-")
        local = suffix + ".py" if suffix in advanced else name
        (downloads / "python" / local).write_bytes(data)
    # Local candidate metadata has no public edition identifier and never enters citation exports.
    snapshot = dict(editions)
    if SNAPSHOT.exists():
        candidate = json.loads(SNAPSHOT.read_text(encoding="utf8")).get("candidate")
        if candidate is not None:
            snapshot["candidate"] = candidate
    SNAPSHOT.write_text(json.dumps(snapshot, indent=2) + "\n", encoding="utf8")
    print(editions)


if __name__ == "__main__":
    main()
