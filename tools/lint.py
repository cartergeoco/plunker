"""Finds what breaks on the other computer: names that Windows or a Mac cannot hold, paths that only work where upper
and lower case are the same, binaries outside Git LFS, scripts and assets without their Godot id files, and leftovers
of a merge. It reads the files that Git tracks or is about to track, and needs nothing but Python and Git.
"""
import re
import subprocess
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
TEXT = {".gd", ".gdshader", ".tscn", ".tres", ".godot", ".cfg", ".import", ".uid", ".py", ".md", ".json", ".yml", ".yaml", ".sh", ".txt", ""}
IMPORTED = {".glb", ".png", ".wav", ".ogg", ".ttf", ".svg", ".jpg"}
HAS_UID = {".gd", ".gdshader"}
LARGEST_TEXT = 1_000_000
LONGEST_PATH = 150
BAD_CHARACTERS = re.compile(r'[<>:"|?*\\\x00-\x1f]')
RESERVED = re.compile(r"^(con|prn|aux|nul|com\d|lpt\d)(\.|$)", re.I)
MARKER = re.compile(rb"^(<{7} |={7}\r?$|>{7} |\|{7} )", re.M)
RES_PATH = re.compile(r"res://([^\"'\s)\]:*]+)")


def git(*args, data=None):
    return subprocess.run(["git", *args], cwd=ROOT, input=data, capture_output=True, check=True).stdout


def tracked():
    """Everything in the next commit if it were made of all that is here: tracked, or new and not ignored."""
    names = git("ls-files", "-z", "--cached", "--others", "--exclude-standard").decode("utf-8").split("\0")
    return sorted({n for n in names if n and (ROOT / n).is_file()})


def in_godot(name, ignored):
    return not any(PurePosixPath(name).is_relative_to(folder) for folder in ignored) and not name.startswith(".")


def filters(files):
    fields = git("check-attr", "-z", "--stdin", "filter", data="\0".join(files).encode()).decode().split("\0")
    return {fields[i]: fields[i + 2] for i in range(0, len(fields) - 2, 3)}


def names(files):
    seen = {}
    for name in files:
        for part in [PurePosixPath(name), *PurePosixPath(name).parents]:
            other = seen.setdefault(str(part).lower(), str(part))
            if other != str(part):
                yield f"{name}: differs from {other} only in upper and lower case, which Windows and Macs take for the same"
        for part in PurePosixPath(name).parts:
            if BAD_CHARACTERS.search(part) or RESERVED.match(part) or part.endswith((" ", ".")):
                yield f"{name}: Windows cannot hold a file of this name"
        if len(name) > LONGEST_PATH:
            yield f"{name}: the path is longer than {LONGEST_PATH} letters, which Windows may refuse"


def runnable():
    """Windows does not keep the mark that makes a script run on a Mac, so Git has to have it."""
    for row in git("ls-files", "-s", "-z").decode("utf-8").split("\0"):
        about, _, name = row.partition("\t")
        if about.startswith("100644") and (ROOT / name).is_file():
            with open(ROOT / name, "rb") as file:
                if file.read(2) == b"#!":
                    yield f"{name}: a Mac cannot run it. Run: git update-index --chmod=+x {name}"


def companions(files, ignored):
    have = set(files)
    for name in files:
        if not in_godot(name, ignored):
            continue
        kind = PurePosixPath(name).suffix.lower()
        if kind in IMPORTED and name + ".import" not in have:
            yield f"{name}: its .import file is missing. Run: plunk import"
        if kind in HAS_UID and name + ".uid" not in have:
            yield f"{name}: its .uid file is missing. Run: plunk import"
        if kind in (".import", ".uid") and name[:-len(kind)] not in have:
            yield f"{name}: what it belongs to is gone. Delete it too"


def contents(files, ignored):
    have = set(files)
    folders = {str(p) for n in files for p in PurePosixPath(n).parents}
    kept_by = filters(files)
    for name in files:
        path = ROOT / name
        kind = PurePosixPath(name).suffix.lower()
        if kept_by.get(name) == "lfs":
            continue
        if path.stat().st_size > LARGEST_TEXT:
            yield f"{name}: {path.stat().st_size / 1e6:.1f} MB outside Git LFS. Add its kind to .gitattributes"
            continue
        data = path.read_bytes()
        if kind not in TEXT and b"\0" in data:
            yield f"{name}: a binary file outside Git LFS. Add its kind to .gitattributes"
            continue
        if kind not in (".md",) and MARKER.search(data):
            yield f"{name}: a conflict is not resolved yet (<<<<<<< or >>>>>>>)"
        if not in_godot(name, ignored) or kind not in (".gd", ".tscn", ".tres", ".godot", ".cfg"):
            continue
        for found in RES_PATH.findall(data.decode("utf-8", "replace")):
            target = found.rstrip("/.,;")
            if target.startswith(".godot/") or "%" in target or not target:
                continue
            if target not in have and target not in folders:
                near = next((n for n in [*have, *folders] if n.lower() == target.lower()), None)
                if near:
                    yield f"{name}: res://{target} is really {near}. The exported game tells upper from lower case"
                elif kind in (".tscn", ".tres", ".godot"):
                    yield f"{name}: res://{target} does not exist"


def problems():
    files = tracked()
    ignored = [str(PurePosixPath(n).parent) for n in files if PurePosixPath(n).name == ".gdignore"]
    return [*names(files), *runnable(), *companions(files, ignored), *contents(files, ignored)]


if __name__ == "__main__":
    found = problems()
    print("\n".join(found) or "lint: nothing found")
    raise SystemExit(bool(found))
