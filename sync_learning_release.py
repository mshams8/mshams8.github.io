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
    if book["status"] not in ("published","published provisional") or book["status"] != course["status"]:
        raise ValueError("Expected matching public release statuses")
    if book.get("public_archive") != course.get("public_archive"):
        raise ValueError("Archive provenance differs")
    if course.get("archive_doi") != book.get("edition_doi"):
        raise ValueError("Book and course must reference the same deposited archive")
    from pypdf import PdfReader
    pages = len(PdfReader(io.BytesIO(read(book["reader_pdf"]))).pages)
    with ZipFile(io.BytesIO(read("assets/Python-experiments.zip"))) as archive:
        scripts = {Path(p).name: archive.read(p) for p in archive.namelist() if p.endswith(".py")}
    editions = {
        "book": book["edition"], "course": course["edition"], "doi": book["edition_doi"],
        "archive": book["public_archive"], "status": book["status"], "date": book["datePublished"], "course_date": course["datePublished"], "pages": pages,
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
        number, _, suffix = path.stem.partition("-")
        if not number.isdigit():
            suffix = path.stem
        # Preserve established chapter-based public filenames when lab numbers differ.
        folder = downloads / "python"
        if name.endswith("-explorer.py"):
            (folder / name).write_bytes(data)
            continue
        choices = [folder / (suffix + ".py"), *folder.glob("[0-9][0-9]-" + suffix + ".py")]
        targets = [item for item in choices if item.is_file()]
        if len(targets) != 1:
            raise ValueError(f"Check download mapping for {name}: {targets}")
        dest = targets[0]
        if dest.stem == "cooling-shift":
            data = data.replace("°C".encode(), b"deg C")
        if dest.read_bytes().replace(b"\r\n",b"\n") != data.replace(b"\r\n",b"\n"):
            dest.write_bytes(data)
    SNAPSHOT.write_text(json.dumps(editions, indent=2) + "\n", encoding="utf8")
    print(editions)


if __name__ == "__main__":
    main()

