"""The paper's source as a journal or arXiv wants it: one .tex file, its figures beside it, and the programs it promises.

    .venv/bin/python paper/make_submission.py        (from the repository root, after `make paper`)

Writes paper/submission/ (not kept in git) and paper/submission.tar.gz:

    main.tex            every \\input expanded, the bibliography set in from main.bbl, the typesetting details of
                        gcpaper.sty set into the preamble, and the plain-language summaries (the quote environments,
                        which only the website shows) taken out
    fig01.pdf, ...      the figures, named in the order in which they appear, which is the order of their numbers
    anc/                the programs of Appendix B with their README (paper/anc/, paper/ancillary.py). A replacement on
                        arXiv replaces every file, so a package without them takes them off arXiv

It then unpacks the archive afresh, builds main.tex there and checks that the result has the pages of paper/main.pdf
and no undefined reference or citation, runs every program there, and checks that the abstract fits arXiv's form, so
that what is sent is what was read.
"""
from __future__ import annotations

import pathlib
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile

import ancillary

PAPER = pathlib.Path(__file__).resolve().parent
OUT = PAPER / "submission"


def run(cmd, cwd):
    done = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if done.returncode:
        sys.exit(f"{' '.join(cmd)} failed:\n{done.stdout[-3000:]}\n{done.stderr[-3000:]}")
    return done.stdout


def pages(pdf: pathlib.Path) -> int:
    return int(re.search(r"Pages:\s+(\d+)", run(["pdfinfo", str(pdf)], PAPER)).group(1))


def main() -> int:
    for needed in ("main.bbl", "main.pdf"):
        if not (PAPER / needed).exists():
            sys.exit(f"paper/{needed} is missing: run `make paper` first")
    text = run(["latexpand", "--expand-bbl", "main.bbl", "main.tex"], PAPER)

    # the comment that opens main.tex is about the website
    text = text[text.index("\\documentclass"):]
    # the plain-language summaries, and the package that hid them
    text, boxes = re.subn(r"\\begin\{quote\}.*?\\end\{quote\}\n?", "", text, flags=re.S)
    assert boxes and "\\begin{quote}" not in text, "the quote environments"
    text = re.sub(r"% The summaries in plain words.*?\n% this same source\. The PDF leaves them out \(gcpaper\.sty\)\.\n", "", text, flags=re.S)
    # gcpaper.sty, set into the preamble
    sty = (PAPER / "gcpaper.sty").read_text(encoding="utf-8")
    # without its own name, and without the part that drops the summaries, which are already gone
    drops = sty.index("%\n% The summaries in plain words")
    assert sty[drops:].rstrip().endswith("\\RenewEnviron{quote}{}")
    sty = "\n".join(line for line in sty[:drops].splitlines()
                    if not line.startswith(("\\NeedsTeXFormat", "\\ProvidesPackage", "% Kept out of main.tex")))
    while sty.startswith("%\n"):
        sty = sty[2:]
    assert text.count("\\usepackage{gcpaper}\n") == 1
    text = text.replace("\\usepackage{gcpaper}\n", "\\makeatletter\n" + sty.strip() + "\n\\makeatother\n")

    # the figures, in order
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    names: dict[str, str] = {}

    def figure(m):
        src = m.group(2)
        if src not in names:
            names[src] = f"fig{len(names) + 1:02d}.pdf"
            shutil.copyfile(PAPER / src, OUT / names[src])
        return f"\\includegraphics{m.group(1)}{{{names[src]}}}"

    text = re.sub(r"\\includegraphics(\[[^\]]*\])\{(figures/[^}]+\.pdf)\}", figure, text)
    assert "figures/" not in text and "\\input{" not in text and "\\bibliography{" not in text
    (OUT / "main.tex").write_text(text, encoding="utf-8")

    # the programs that Appendix B promises
    (OUT / "anc").mkdir()
    for name, data in ancillary.files().items():
        (OUT / "anc" / name).write_bytes(data)

    # arXiv's form takes an abstract of plain characters, 1,920 at most
    abstract = " ".join(text.split("\\begin{abstract}")[1].split("\\end{abstract}")[0].split())
    if len(abstract) > 1920 or not abstract.isascii():
        sys.exit(f"the abstract has {len(abstract)} characters (arXiv takes 1920, ASCII only)")
    sent = sorted(f for f in OUT.rglob("*") if f.is_file())
    for f in sent:
        if re.search(rb"/Users/|/private/|/home/", f.read_bytes()):
            sys.exit(f"{f.relative_to(OUT)} holds a path of this computer")

    def nobody(info):
        info.uid = info.gid = 0
        info.uname = info.gname = ""
        info.mode = 0o755 if info.isdir() else 0o644
        return info

    with tarfile.open(PAPER / "submission.tar.gz", "w:gz") as tar:
        for f in sent:
            tar.add(f, arcname=str(f.relative_to(OUT)), filter=nobody)

    # build and run what the archive holds, with nothing else beside it, and compare
    with tempfile.TemporaryDirectory() as tmp:
        fresh = pathlib.Path(tmp)
        with tarfile.open(PAPER / "submission.tar.gz") as tar:
            tar.extractall(fresh, filter="data")
        ancillary.run_all(fresh / "anc")
        for _ in range(3):
            run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"], fresh)
        log = (fresh / "main.log").read_text(encoding="utf-8", errors="replace")
        problems = [line for line in log.splitlines() if "undefined" in line.lower() or line.startswith("Overfull")]
        there, here = pages(fresh / "main.pdf"), pages(PAPER / "main.pdf")
        if problems or there != here:
            sys.exit(f"the submission builds to {there} pages against {here}, with:\n" + "\n".join(problems[:20]))
        shutil.copyfile(fresh / "main.pdf", PAPER / "submission.pdf")      # to look at; not part of the source
    size = (PAPER / "submission.tar.gz").stat().st_size / 1e6
    print(f"wrote paper/submission/ ({len(names)} figures, {len(ancillary.programs())} programs, {boxes} summaries left "
          f"out), {there} pages as paper/main.pdf, abstract of {len(abstract)} characters, and "
          f"paper/submission.tar.gz ({size:.1f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
