"""The programs that go with the paper (paper/anc/): what Appendix B calls "Python programs with this article".

    .venv/bin/python paper/ancillary.py            write the site's download, app/static/gravitational-camera-checks.zip
    .venv/bin/python paper/ancillary.py --run      run every program first and compare what it prints with paper/anc/expected/

paper/make_submission.py puts the same files into anc/ of the arXiv package. README.in names sections and figures by
their labels, and their numbers are read here from paper/main.aux, so that they are always those of the paper as built.
"""
from __future__ import annotations

import difflib
import importlib.metadata
import os
import pathlib
import platform
import re
import subprocess
import sys
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor

PAPER = pathlib.Path(__file__).resolve().parent
ANC = PAPER / "anc"
EXPECTED = ANC / "expected"
SITE_ZIP = PAPER.parent / "app" / "static" / "gravitational-camera-checks.zip"


def programs() -> list[str]:
    return sorted(f.name for f in ANC.glob("*.py"))


def guide() -> str:
    """README.in with every {label} set to its number in the paper."""
    aux = PAPER / "main.aux"
    if not aux.exists():
        sys.exit("paper/main.aux is missing: run `make paper` first")
    numbers = dict(re.findall(r"\\newlabel\{([^}]+)\}\{\{([^{}]*)\}", aux.read_text(encoding="utf-8")))
    numbers["versions"] = (f"Python {platform.python_version()}, NumPy {importlib.metadata.version('numpy')}, "
                           f"SciPy {importlib.metadata.version('scipy')} and mpmath {importlib.metadata.version('mpmath')}")

    def number(m):
        if m.group(1) not in numbers:
            sys.exit(f"paper/anc/README.in names {m.group(1)}, which the paper does not have")
        return numbers[m.group(1)]

    text = re.sub(r"\{([^{}\s]+)\}", number, (ANC / "README.in").read_text(encoding="utf-8"))
    for name in programs():
        if f"    {name} " not in text:
            sys.exit(f"paper/anc/README.in does not describe {name}")
    # and every program that the paper names must be there
    named = {n.replace("\\_", "_") for f in (PAPER / "sections").glob("*.tex")
             for n in re.findall(r"\\texttt\{([a-z\\_]+\.py)\}", f.read_text(encoding="utf-8"))}
    if named - set(programs()):
        sys.exit(f"the paper names programs that paper/anc/ does not have: {', '.join(sorted(named - set(programs())))}")
    return text


def files() -> dict[str, bytes]:
    """README.txt and the programs, as they are given out."""
    out = {"README.txt": guide().encode()}
    out.update({name: (ANC / name).read_bytes() for name in programs()})
    for name, data in out.items():
        if re.search(rb"/Users/|/private/|API_KEY|-14-dec", data):
            sys.exit(f"{name} holds a private path or name")
    return out


def run_all(folder: pathlib.Path) -> None:
    """Run every program in `folder`, by itself, and compare what it prints with paper/anc/expected/."""
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    env.update(dict.fromkeys(("VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"), "1"))

    def one(name):
        done = subprocess.run([sys.executable, "-B", "-W", "error", name], cwd=folder, env=env,
                              capture_output=True, text=True, timeout=600)
        if done.returncode or done.stderr:
            return f"{name} failed:\n{done.stderr[-1500:]}"
        want = (EXPECTED / f"{name[:-3]}.txt").read_text(encoding="utf-8")
        if done.stdout.strip() != want.strip():
            return f"{name} prints something else:\n" + "".join(
                difflib.unified_diff(want.splitlines(True), done.stdout.splitlines(True), "expected", "now", n=0))[:1500]
        return None

    with ThreadPoolExecutor(max_workers=min(6, os.cpu_count() or 1)) as pool:
        wrong = [w for w in pool.map(one, programs()) if w]
    if wrong:
        sys.exit("\n\n".join(wrong))
    print(f"ran {len(programs())} programs: each prints what paper/anc/expected/ holds")


def main() -> int:
    given = files()
    if "--run" in sys.argv:
        with tempfile.TemporaryDirectory() as tmp:
            for name, data in given.items():
                (pathlib.Path(tmp) / name).write_bytes(data)
            run_all(pathlib.Path(tmp))
    with zipfile.ZipFile(SITE_ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in given.items():
            # a fixed date, so that the same files make the same archive
            info = zipfile.ZipInfo(f"gravitational-camera-checks/{name}", date_time=(2026, 12, 31, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, data)
    print(f"wrote {SITE_ZIP.relative_to(PAPER.parent)}: README.txt and {len(given) - 1} programs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
