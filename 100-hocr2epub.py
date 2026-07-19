#!/usr/bin/env python3

import glob
import os
import re
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime
from pathlib import Path

from _shared import (
    load_config,
    get_page_num,
)


src = Path("090-ocr")

# write EPUB file
# dst = Path(Path(__file__).stem + ".epub")

# write unpacked EPUB files to workdir
dst = Path(".")


config = load_config()


if dst != Path(".") and dst.exists():
    print(f"error: output exists: {dst}")
    sys.exit(1)


# downscale to 300 dpi
# 600 dpi -> 300 dpi: 90 MB -> 60 MB
scale = 300 / config.scan_resolution


hocr_to_epub_fxl = "hocr-to-epub-fxl"

args = [
    hocr_to_epub_fxl,
    "--output", str(dst),
]

if dst == Path("."):
    args.append("--output-unpacked")


def git_modified():
    return subprocess.check_output(
        ["git", "show", "-s", "--format=%cI", "HEAD"],
        text=True,
    ).strip()


def stat_modified(path):
    ts = Path(path).stat().st_mtime
    dt = datetime.fromtimestamp(ts).astimezone()
    return dt.isoformat(timespec="seconds")


doc_modified = max(
    git_modified(),
    stat_modified(src),
)


args += [
    "--scale", str(scale),
    "--image-format", "avif",
    "--text-format", "html",
    # TODO? move these config items to 000-config.py
    "--doc-modified", doc_modified,
    "--doc-title", "Hauptsache Panik",
    "--doc-subtitle", "Ein neuer Blick auf Pandemien in Europa",
    "--doc-description", """Die nächste Pandemie kommt bestimmt.
Jetzt mit diesem Buch rechtzeitig Immunität entwickeln.

Wie verheerend waren Seuchen in Europa wirklich?
War die Angst vor Ansteckung so berechtigt?
Warum waren die Herrschenden so wenig betroffen und eigentümlich teilnahmslos?
Dieses Buch stellt die richtigen Fragen.

Die sorgfältig recherchierten Antworten erschüttern die Seuchenpanik des Abendlandes.
Lieb gewonnene Seuchenerzählungen lösen sich auf.
Meist besteht eine Diskrepanz zwischen Fakten und offiziellen Verlautbarungen.
So manche Epidemie wurde aufgebauscht oder gar erfunden.
Quarantäne war oft ein brutales Herrschaftsinstrument.
Medizinische Maßnahmen beendeten keine einzige Epidemie.""",
    # "--doc-subject", "",
    "--doc-date", "2024",
    "--doc-edition", "2",
    "--doc-extent", "158 pages",
    "--doc-author", "Gerd Reuther",
    "--doc-author", "Renate Reuther",
    # "--doc-introducer", "",
    # "--doc-contributor", "",
    # "--doc-translator", "",
    "--doc-publisher", "Engelsdorfer Verlag, Leipzig",
    "--doc-language", "de",
    "--doc-isbn", "9783969407974",
    "--doc-cover-image", "060-rotate-crop/159.jpg",
    "--canonical-url-base", "https://milahu.github.io/gerd-reuther-hauptsache-panik-2024/",
]


print(">", shlex.join(args + sys.argv[1:]) + f" {src}/*.hocr")


hocr_files = src.glob("*.hocr")

subprocess.run(
    args + sys.argv[1:] + hocr_files,
    check=True,
)


if dst == Path("."):
    print("done ./index.xhtml")
    sys.exit(0)


print(f"done {dst}")


# extract the EPUB content files

# rm -rf $dst.unzip
unzip_dir = Path(str(dst) + ".unzip")
shutil.rmtree(unzip_dir, ignore_errors=True)
unzip_dir.mkdir()


# unzip -q ../$dst
with zipfile.ZipFile(dst) as z:
    z.extractall(unzip_dir)


print(f"done {unzip_dir}/index.html")
