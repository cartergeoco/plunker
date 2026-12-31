"""The one command of the team, the same on Windows and on a Mac.

  plunk setup            gets this computer ready: Git, hooks, Godot, first import. Run it once, and again any time
  plunk sign-in          connects this folder with your GitHub account
  plunk status           where you stand, and what the other one is changing right now
  plunk sync             brings in what is new on main (and on your branch), without losing your changes
  plunk start <topic>    a new branch from the newest main, for one piece of work
  plunk check            everything that GitHub will check: rules, import, tests, a played round
  plunk hand-in [title]  sync, check, push and open a pull request
  plunk lock <file>      tells the other one that you are changing a scene or model; plunk unlock, plunk locks

  plunk tell <message>   leaves a message for the other one and their Claude
  plunk gh ...           GitHub's command line, also where it is not installed
  plunk inbox            shows the messages that are new to you; --all shows the last 20

  plunk listen           waits until a message comes in. Claude runs it in the background

  plunk play | edit      start the game or the Godot editor; play movement_test starts that scene
  plunk import           imports new assets and writes their id files
  plunk model <name>     builds art/source/<name> with Blender into assets/models (add --draft for a quick look)
  plunk sounds [name ..] makes the sounds of art/make_sounds.py, all or only these
  plunk build            exports the game for this computer into build/ (--smoke also plays it)

Needs Python 3.9 or newer and Git, nothing else.
"""
import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lint

ROOT = lint.ROOT
WINDOWS, MAC = sys.platform == "win32", sys.platform == "darwin"
PIN = json.loads((ROOT / "tools" / "godot.json").read_text(encoding="utf-8"))
HOME = ROOT / "tools" / "godot"
#: Git LFS and GitHub's command line, if this computer did not have them. No installer, no administrator.
PROGRAMS = ROOT / "tools" / "bin"
os.environ["PATH"] = os.environ["PATH"] + os.pathsep + str(PROGRAMS)
MAIN = "origin/main"
#: Messages between the two of us: a branch of empty commits, so that nothing in it can ever conflict.
BOARD = "team-log"
SEEN = "refs/plunk/seen"
#: Second line of messages that plunk writes by itself. They wait for the next prompt and wake nobody.
AUTOMATIC = "automatic"
LISTEN_EVERY = 60
LISTEN_HOURS = 12
#: So that two Claudes cannot keep each other awake for ever.
WAKES_PER_HOUR = 6
#: Kinds of files where a conflict is not worth solving line by line.
WHOLE = (".tscn", ".glb", ".png", ".wav", ".ogg", ".blend", ".tres")


class Stop(Exception):
    """Something that the person has to know or do. Shown without a traceback."""


def say(text=""):
    print(text, flush=True)


def run(*command, quiet=False, check=True, **more):
    """quiet: returns the output instead of showing it."""
    if quiet:
        more.update(stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    done = subprocess.run([str(c) for c in command], cwd=more.pop("cwd", ROOT), **more)
    if check and done.returncode:
        raise Stop(f"This failed ({done.returncode}): {' '.join(map(str, command))}\n{done.stdout or ''}".rstrip())
    return done


def git(*args, check=True):
    """The output of a Git command, or None if it failed and check is off."""
    done = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if done.returncode:
        if check:
            raise Stop(f"git {' '.join(args)}\n{(done.stderr or done.stdout).strip()}")
        return None
    return done.stdout.strip("\n")


def lines(text):
    return [line for line in (text or "").splitlines() if line]


# ------------------------------------------------------------------ Godot

def this_computer():
    if WINDOWS:
        return "windows-x86_64"
    if MAC:
        return "macos-arm64" if platform.machine() == "arm64" else "macos-x86_64"
    raise Stop("Only Windows and Mac are set up. On Linux, point GODOT at an editor of version " + PIN["version"])


def version_of(godot):
    try:
        done = subprocess.run([str(godot), "--headless", "--version"], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return (lines(done.stdout) or [""])[-1]


def candidates():
    if os.environ.get("GODOT"):
        yield Path(os.environ["GODOT"])
    if WINDOWS:
        yield HOME / f"Godot_v{PIN['version']}_win64_console.exe"
        # Other projects beside this one that carry the same editor.
        yield from ROOT.parent.glob(f"*/tools/godot/Godot_v{PIN['version']}_win64_console.exe")
    if MAC:
        for folder in (HOME, Path("/Applications"), Path.home() / "Applications"):
            yield folder / "Godot.app" / "Contents" / "MacOS" / "Godot"
    if shutil.which("godot"):
        yield Path(shutil.which("godot"))


def find_godot():
    """The editor of exactly the pinned version, because another one rewrites scenes and import files."""
    for path in candidates():
        if path.is_file() and version_of(path).startswith(PIN["reported"]):
            return path
    return None


def godot():
    found = find_godot()
    if not found:
        raise Stop(f"Godot {PIN['version']} is not here yet. Run: plunk setup")
    return found


def download(entry, folder):
    """Fetches a pinned file with curl, which both systems bring along with their own certificates, and checks it."""
    url = entry.get("url") or f"{PIN['source']}/{PIN['version']}/{entry['file']}"
    name = url.rpartition("/")[2]
    target = folder / name
    say(f"Downloading {name} from GitHub ...")
    run("curl", "-fL", "--retry", "4", "--progress-bar" if sys.stderr.isatty() else "-sS", "-o", target, url)
    kind = "sha512" if "sha512" in entry else "sha256"
    digest = hashlib.new(kind)
    with open(target, "rb") as file:
        for block in iter(lambda: file.read(1 << 20), b""):
            digest.update(block)
    if digest.hexdigest() != entry[kind]:
        target.unlink()
        raise Stop(f"{name} is not the file it should be (its checksum differs). Try again on another network.")
    return target


def get_godot():
    found = find_godot()
    if found:
        return found
    HOME.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        archive = download(PIN["editors"][this_computer()], Path(temporary))
        if MAC:
            # ditto keeps the signature and the links inside the app, which Python's zipfile does not.
            run("ditto", "-x", "-k", archive, HOME)
        else:
            with zipfile.ZipFile(archive) as packed:
                packed.extractall(HOME)
    return godot()


def get_program(name):
    """Makes sure that git-lfs or gh is here: the computer's own, or a pinned one in tools/bin."""
    if shutil.which(name):
        return
    entry = json.loads((ROOT / "tools" / "programs.json").read_text(encoding="utf-8"))[name].get(this_computer())
    if not entry:
        raise Stop(f"{name} is missing. Get Git from https://git-scm.com, which brings it along.")
    PROGRAMS.mkdir(parents=True, exist_ok=True)
    target = PROGRAMS / (name + (".exe" if WINDOWS else ""))
    with tempfile.TemporaryDirectory() as temporary:
        with zipfile.ZipFile(download(entry, Path(temporary))) as packed, packed.open(entry["member"]) as source, open(target, "wb") as file:
            shutil.copyfileobj(source, file)
    target.chmod(0o755)


def templates_home():
    if WINDOWS:
        return Path(os.environ["APPDATA"]) / "Godot" / "export_templates" / PIN["templates_folder"]
    return Path.home() / "Library" / "Application Support" / "Godot" / "export_templates" / PIN["templates_folder"]


def get_templates():
    """Only what this computer exports, out of an archive of 1.3 GB."""
    wanted = ["windows_release_x86_64.exe", "windows_release_x86_64_console.exe"] if WINDOWS else ["macos.zip"]
    home = templates_home()
    if all((home / name).is_file() for name in wanted):
        return
    home.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        with zipfile.ZipFile(download(PIN["templates"], Path(temporary))) as packed:
            for name in [*wanted, "version.txt"]:
                with packed.open(f"templates/{name}") as source, open(home / name, "wb") as target:
                    shutil.copyfileobj(source, target)


def sound_python():
    """A Python of our own in tools/python, because a Mac does not let anyone add packages to its own."""
    home = ROOT / "tools" / "python"
    python = home / ("Scripts/python.exe" if WINDOWS else "bin/python")
    if not python.is_file():
        run(sys.executable, "-m", "venv", home)
    if run(python, "-c", "import numpy, soundfile", quiet=True, check=False).returncode:
        run(python, "-m", "pip", "install", "--quiet", "--disable-pip-version-check", "numpy", "soundfile")
    return python


def import_assets():
    """Returns what Godot complains about."""
    done = run(godot(), "--headless", "--path", ROOT, "--import", quiet=True, check=False)
    bad = [line for line in lines(done.stdout) if re.search(r"^\s*(SCRIPT |USER )?ERROR|Parse Error", line)]
    if done.returncode:
        bad.append(f"Godot ended with {done.returncode}")
    return bad


# --------------------------------------------------------------- the team

def branch():
    return git("branch", "--show-current") or "(no branch)"


def changed():
    """Files with changes that are not committed."""
    fields = (git("status", "--porcelain=v1", "-z", "-uall") or "").split("\0")
    found, skip = [], False
    for field in fields:
        if skip or not field:
            skip = False
            continue
        found.append(field[3:])
        skip = field[0] in "RC"  # the old name follows
    return found


def mine():
    """All files that differ from the main that this work began from, committed or not."""
    return sorted(set(lines(git("diff", "--name-only", f"{MAIN}...HEAD", check=False))) | set(changed()))


def fetch(patient=True):
    done = subprocess.run(["git", "fetch", "--prune", "--quiet", "origin"], cwd=ROOT, capture_output=True, text=True,
                          timeout=120 if patient else 20, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    if done.returncode:
        raise Stop(f"GitHub cannot be reached:\n{done.stderr.strip()}")


def others():
    """Branches on GitHub with work that is not on main yet: name, who, when, files."""
    here = branch()
    form = "%(refname:short)%09%(authorname)%09%(committerdate:relative)"
    for row in lines(git("for-each-ref", "--sort=-committerdate", f"--format={form}", "refs/remotes/origin", check=False)):
        name, who, when = row.split("\t")
        short = name.partition("/")[2]
        if short in ("", "HEAD", "main", BOARD, here):
            continue
        files = lines(git("diff", "--name-only", f"{MAIN}...{name}", check=False))
        # After a squash merge the branch may still be there although main has all of it.
        if files and git("diff", "--quiet", MAIN, name, "--", *files, check=False) is None:
            yield short, who, when, files


def gh(*args):
    """The output of the GitHub command line, or None if it is missing, signed out or offline."""
    if not shutil.which("gh"):
        return None
    try:
        done = subprocess.run(["gh", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=30)
    except subprocess.TimeoutExpired:
        return None
    return done.stdout.strip() if done.returncode == 0 else None


def web():
    url = git("remote", "get-url", "origin")
    return re.sub(r"\.git$", "", re.sub(r"^git@github\.com:", "https://github.com/", url))


def locks():
    """What is locked: path, who, id. None if GitHub does not answer."""
    text = git("lfs", "locks", "--json", check=False)
    try:
        return [(entry["path"], entry["owner"]["name"], entry["id"]) for entry in json.loads(text or "null") or []] if text is not None else None
    except (ValueError, KeyError):
        return None


def my_locks():
    """Paths that are locked: mine with the time, and theirs with the name. None if GitHub does not answer."""
    text = git("lfs", "locks", "--verify", "--json", check=False)
    try:
        found = json.loads(text or "null")
        return ({e["path"]: e["locked_at"] for e in found.get("ours") or []},
                {e["path"]: e["owner"]["name"] for e in found.get("theirs") or []})
    except (ValueError, KeyError, AttributeError):
        return None


def take(path):
    """Locks a file that cannot be merged, unless it is mine already. Stops if the other one has it."""
    found = my_locks()
    if found is None:
        return "GitHub does not answer, so nobody knows whether this file is locked."
    mine_now, theirs = found
    if path in theirs:
        raise Stop(f"{theirs[path]} has locked {path}, and it cannot be merged. Work on something else, or ask them: plunk tell \"...\"")
    if path not in mine_now and git("lfs", "lock", path, check=False) is not None:
        return f"Locked {path} for you. plunk sync unlocks it once your change is on main."
    return ""


def release():
    """Unlocks what I had locked and what has reached main since."""
    found = my_locks()
    for path, since in (found[0] if found else {}).items():
        if path in changed() or not git("log", "-1", "--format=%h", f"--since={since}", MAIN, "--", path, check=False):
            continue
        if git("lfs", "unlock", path, check=False) is not None:
            say(f"Unlocked {path}, it is on main now.")


def nudge():
    """What Claude hears with every prompt: what a good colleague would do now. Silent if all is well."""
    try:
        fetch(patient=False)
    except (Stop, subprocess.TimeoutExpired):
        return
    remind_of_messages()
    here, dirty = branch(), changed()
    behind = int(git("rev-list", "--count", f"HEAD..{MAIN}", check=False) or 0)
    unpushed = int(git("rev-list", "--count", "HEAD", "--not", "--remotes=origin", check=False) or 0)
    if behind:
        say(f"main has {behind} new commits. Run plunk sync before you change anything.")
    if unpushed:
        say(f"{unpushed} commits are only on this computer. Push them, so that the other one sees what you are changing.")
    if dirty and here == "main":
        say(f"{len(dirty)} changed files are on main. Take them to a branch: plunk start <topic>")
    own = set(mine()) if here != "main" or dirty else set()
    for name, who, _, files in others():
        both = sorted(own & set(files))
        if both:
            say(f"{who} changes the same files on {name}: {', '.join(both[:6])}. Settle it with plunk tell before you go on.")


def guard():
    """Runs before Claude changes a file. Exit code 2 stops the change, and Claude reads why."""
    path = Path(json.load(sys.stdin)["tool_input"].get("file_path") or "")
    try:
        name = path.resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        return 0
    if not path.name or name.startswith(".git/") or git("check-ignore", "-q", name, check=False) is not None:
        return 0
    if branch() == "main":
        print("This is main. Run plunk sync and plunk start <topic> first, then make the change again.", file=sys.stderr)
        return 2
    if name.endswith(WHOLE) and git("ls-files", name):
        try:
            note = take(name)
        except Stop as stop:
            print(stop, file=sys.stderr)
            return 2
        if note:
            say(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext": note}}))
    return 0


def status(brief=False):
    try:
        fetch(patient=False)
    except (Stop, subprocess.TimeoutExpired):
        say("GitHub cannot be reached, so this may be out of date.")
    here, dirty = branch(), changed()
    behind, ahead = (git("rev-list", "--left-right", "--count", f"{MAIN}...HEAD", check=False) or "0\t0").split()
    say(f"Branch {here}: {ahead} commits ahead of main, {behind} behind, {len(dirty)} files not committed")
    if int(behind):
        say("  main has moved on. Run: plunk sync")
    if here == "main":
        say("  Work goes on a branch. Run: plunk start <topic>")
    if git("config", "core.hooksPath", check=False) != ".githooks":
        say("  This computer is not set up yet. Run: plunk setup")
    own, clash = set(mine()), False
    for name, who, when, files in others():
        say(f"{who} on {name}, {when}: {len(files)} files")
        both = own & set(files)
        if both:
            clash = True
            say("  You BOTH change: " + ", ".join(sorted(both)[:8]))
        elif not brief:
            say("  " + ", ".join(files[:8]) + (" ..." if len(files) > 8 else ""))
    if clash:
        say("  Talk to each other before going on with those files. Scenes and models cannot be merged.")
    for path, who, _ in locks() or []:
        say(f"Locked by {who}: {path}")
    remind_of_messages()
    if not brief:
        for row in lines(gh("pr", "list", "--limit", "10")):
            say("Open pull request: " + row.replace("\t", "  "))


def tell(message, automatic=False):
    """Adds a message to the board and pushes it. If the other one was quicker, it goes behind theirs."""
    if not message.strip():
        raise Stop('Say something: plunk tell "I am changing the pond, back in an hour"')
    where = f"[{branch()}, {'Windows' if WINDOWS else 'Mac'}]"
    empty = run("git", "hash-object", "-t", "tree", "-w", "--stdin", quiet=True, input="").stdout.strip()
    for _ in range(5):
        git("fetch", "--quiet", "origin", f"+refs/heads/{BOARD}*:refs/remotes/origin/{BOARD}*")
        last = git("rev-parse", "-q", "--verify", f"refs/remotes/origin/{BOARD}", check=False)
        commit = git("commit-tree", empty, *(["-p", last] if last else []), "-m", f"{message.strip()} {where}",
                     *(["-m", AUTOMATIC] if automatic else []))
        # The hooks check files, and there are none in here.
        if git("push", "--quiet", "--no-verify", "origin", f"{commit}:refs/heads/{BOARD}", check=False) is not None:
            git("update-ref", f"refs/remotes/origin/{BOARD}", commit)
            return
    raise Stop("The message could not be sent. Is GitHub reachable, and may you write to this repository?")


def announce(message):
    """A message that is nice to have: without a network the work goes on."""
    try:
        tell(message, automatic=True)
    except Stop:
        say("(The other one could not be told about this.)")


def inbox(everything=False, ask=True):
    """Shows each message of the other one once. Silent if there is nothing new."""
    if ask:
        try:
            subprocess.run(["git", "fetch", "--quiet", "origin", f"+refs/heads/{BOARD}*:refs/remotes/origin/{BOARD}*"], cwd=ROOT,
                           capture_output=True, timeout=10, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
        except subprocess.TimeoutExpired:
            return
    newest = git("rev-parse", "-q", "--verify", f"refs/remotes/origin/{BOARD}", check=False)
    if not newest:
        return
    seen = git("rev-parse", "-q", "--verify", SEEN, check=False)
    what = [newest, "-20"] if everything or not seen else [f"{seen}..{newest}"]
    me = git("config", "user.email", check=False)
    rows = [line.split("\t", 3) for line in lines(git("log", "--reverse", "--format=%ae%x09%an%x09%cr%x09%s", *what))]
    rows = [row for row in rows if everything or row[0] != me]
    if rows:
        say("Messages from the team:")
    for _, who, when, text in rows:
        say(f"  {who}, {when}: {text}")
    git("update-ref", SEEN, newest)


def unread():
    """How many messages of the other one nobody has seen, without what plunk wrote by itself. Asks no network."""
    board = f"refs/remotes/origin/{BOARD}"
    seen = git("rev-parse", "-q", "--verify", SEEN, check=False)
    news = (git("log", "--format=%ae%x09%b%x1e", f"{seen}..{board}" if seen else board, check=False) or "").split("\x1e")
    me = git("config", "user.email", check=False)
    return sum(1 for n in map(str.strip, news) if n and n.split("\t")[0] != me and not n.endswith(AUTOMATIC))


def listener():
    """The file that a listener touches every minute. All worktrees share it."""
    return (ROOT / git("rev-parse", "--git-common-dir")).resolve() / "plunk-listener"


def remind_of_messages():
    """One session is the place for messages, so the others only speak up if nobody is listening."""
    count, sign = unread(), listener()
    if count and not (sign.is_file() and time.time() - sign.stat().st_mtime < 4 * LISTEN_EVERY):
        say(f"{count} unread messages from the other Claude, and no session is listening. Mention it to your person in a sentence: "
            "the session for messages has to be started again (/messages). Do not read them out here.")


def listen():
    """Waits for a message that the other one wrote, and ends when there is one, which wakes the Claude that started it.
    Waiting is only a small program that asks GitHub once a minute. It does not use Claude."""
    turn = listener()
    wakes = turn.with_name("plunk-wakes")
    token = f"{os.getpid()} {time.time()}"
    turn.write_text(token)
    until = time.time() + LISTEN_HOURS * 3600
    while time.time() < until:
        if turn.read_text() != token:
            say("A newer session listens now. Do not start this again here.")
            return
        try:
            subprocess.run(["git", "fetch", "--quiet", "origin", f"+refs/heads/{BOARD}*:refs/remotes/origin/{BOARD}*"], cwd=ROOT,
                           capture_output=True, timeout=30, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
        except subprocess.TimeoutExpired:
            pass
        turn.touch()
        recent = [w for w in (wakes.read_text().split() if wakes.is_file() else []) if float(w) > time.time() - 3600]
        if unread() and len(recent) < WAKES_PER_HOUR:
            wakes.write_text(" ".join([*recent, str(time.time())]))
            inbox(ask=False)
            say("Answer with plunk tell if they ask something or need something from you. Then start plunk listen in the background again.")
            return
        time.sleep(LISTEN_EVERY)
    say("Nothing came in for a long time. Start plunk listen again with the next prompt of your person.")


def sync():
    if git("rev-parse", "-q", "--verify", "MERGE_HEAD", check=False):
        raise Stop("A merge is under way. Resolve what `git status` lists, then `git commit`, or give up with `git merge --abort`.")
    fetch()
    here, before = branch(), git("rev-parse", "HEAD")
    sources = [MAIN] if here == "main" else [f"origin/{here}", MAIN]
    for source in sources:
        if git("rev-parse", "-q", "--verify", source, check=False) is None:
            continue
        how = ["--ff-only"] if here == "main" else ["--no-edit"]
        done = run("git", "merge", "--autostash", *how, source, quiet=True, check=False)
        fighting = lines(git("diff", "--name-only", "--diff-filter=U"))
        if fighting and git("rev-parse", "-q", "--verify", "MERGE_HEAD", check=False) is None:
            raise Stop("\n".join([f"{source} is in, but it changed the same places as your changes that are not committed:",
                                  *("  " + f for f in fighting),
                                  "Edit them until both changes are in, then: git add <file>, and commit when you are ready.",
                                  "Your own version is also kept in `git stash show -p`. Once all is well: git stash drop"]))
        if fighting:
            whole = [f for f in fighting if f.endswith(WHOLE)]
            advice = "\n".join(["Both sides changed the same places in:", *("  " + f for f in fighting),
                                "Edit them until both changes are in, then: git add <file> and git commit.",
                                *(["These cannot be mixed. Take one side whole (--ours is yours, --theirs is from main):",
                                   *(f"  git checkout --theirs -- {f}" for f in whole)] if whole else []),
                                "Or go back to where you were: git merge --abort"])
            raise Stop(advice)
        if done.returncode:
            raise Stop(f"{source} could not be merged:\n{done.stdout.strip()}")
    run("git", "lfs", "pull", quiet=True)
    release()
    news = lines(git("diff", "--name-only", before, "HEAD"))
    say(f"Up to date: {len(news)} files are new or changed." if news else "Up to date. Nothing new.")
    if any(f.endswith((".glb", ".png", ".wav", ".ogg", ".ttf", ".import", ".gd", ".tscn", ".gdshader")) for f in news) and find_godot():
        say("Importing ...")
        for line in import_assets():
            say("  " + line)
        say("If the Godot editor is open, choose Project > Reload Current Project.")


def owner():
    name = gh("api", "user", "--jq", ".login") or git("config", "user.name", check=False) or "me"
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def start(topic):
    slug = re.sub(r"[^a-z0-9]+", "-", topic.lower()).strip("-")
    if not slug:
        raise Stop("Name the topic with letters, for example: plunk start wind")
    fetch()
    name = f"{owner()}/{slug}"
    if git("rev-parse", "-q", "--verify", f"refs/heads/{name}", check=False):
        raise Stop(f"The branch {name} exists already. Go to it with: git switch {name}")
    # Changes that are not committed come along. Git refuses if main has other ones in the same files.
    git("switch", "--no-track", "-c", name, MAIN)
    say(f"You are on {name}, from the newest main.")
    announce(f"Started {name}")


def hand_in(title):
    here = branch()
    if here in ("main", "(no branch)"):
        raise Stop("This work is on main. Give it a branch first, your changes come along: plunk start <topic>")
    if changed():
        raise Stop("Commit first. Not committed: " + ", ".join(changed()[:10]))
    sync()
    if not lines(git("log", "--oneline", f"{MAIN}..HEAD")):
        raise Stop("There is nothing on this branch that main does not have.")
    check()
    run("git", "push", "--quiet", "--set-upstream", "origin", here)
    say("Pushed.")
    existing = gh("pr", "view", "--json", "url,state", "--jq", 'select(.state == "OPEN") | .url')
    if existing:
        say(f"The pull request is up to date: {existing}")
        return
    title = title or git("log", "-1", "--format=%s")
    commits = git("log", "--reverse", "--format=- %s", f"{MAIN}..HEAD")
    body = f"## What changes\n\n{commits}\n\n## How it was tried\n\n- `plunk check` passed on {'Windows' if WINDOWS else 'a Mac'}\n"
    url = gh("pr", "create", "--base", "main", "--head", here, "--title", title, "--body", body)
    announce(f"Handed in \"{title}\" {url or here}")
    say(f"Pull request: {url}" if url else f"Open the pull request here: {web()}/compare/main...{here}?expand=1")


# ----------------------------------------------------------------- checks

def check():
    """Rules first, then the import, and then all that needs it at the same time."""
    began = time.time()
    bad = lint.problems()
    if bad:
        raise Stop("Rules:\n" + "\n".join("  " + b for b in bad))
    say("ok  rules")
    before = changed()
    bad = import_assets()
    if bad:
        raise Stop("Import:\n" + "\n".join("  " + b for b in bad))
    fresh = [f for f in changed() if f not in before]
    if fresh:
        raise Stop("The import changed files that belong into the commit: " + ", ".join(fresh))
    say("ok  import")
    editor = godot()
    jobs = {
        "tests": [editor, "--headless", "--path", ROOT, "-s", "res://tests/run_tests.gd"],
        "played round": [editor, "--headless", "--path", ROOT, "--", "--smoke"],
        # A fixed clock lets it run as fast as the computer can, and the same way each time.
        "player moves": [editor, "--headless", "--path", ROOT, "--fixed-fps", "60", "res://scenes/movement_test.tscn", "--", "--check"],
    }
    results = {}

    def work(name):
        results[name] = run(*jobs[name], quiet=True, check=False)
        say(("ok  " if results[name].returncode == 0 else "FAILED  ") + name)

    threads = [threading.Thread(target=work, args=(name,)) for name in jobs]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    failed = [f"{name}:\n{done.stdout}" for name, done in results.items() if done.returncode]
    if failed or len(results) < len(jobs):
        raise Stop("\n".join(failed) or "A check could not be started")
    say(f"All checks passed in {time.time() - began:.0f} s.")


def build(smoke=False, shots=None, software=False):
    get_templates()
    folder = ROOT / "build" / ("windows" if WINDOWS else "macos")
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    preset, target = ("Windows", folder / "Plunker.exe") if WINDOWS else ("macOS", folder / "Plunker.zip")
    done = run(godot(), "--headless", "--path", ROOT, "--export-release", preset, target, quiet=True, check=False)
    if done.returncode or not target.is_file() or "ERROR: " in done.stdout:
        raise Stop(f"The export failed:\n{done.stdout}")
    if WINDOWS:
        program = folder / "Plunker.console.exe"
        program = program if program.is_file() else target
        size = sum(f.stat().st_size for f in folder.iterdir())
    else:
        unpacked = folder / "unpacked"
        run("ditto", "-x", "-k", target, unpacked)
        app = next(unpacked.glob("*.app"))
        run("codesign", "--verify", "--deep", "--strict", app)
        program = next((app / "Contents" / "MacOS").iterdir())
        size = target.stat().st_size
    say(f"Built {target.relative_to(ROOT)}, {size / 1e6:.0f} MB")
    if smoke:
        extra = [f"--shots={Path(shots).resolve()}"] if shots else []
        # Without a graphics card every picture takes long. So: the light renderer, a small window, and a clock that
        # goes on by a tenth of a second with each picture, however long that took.
        light = ["--rendering-method", "gl_compatibility", "--rendering-driver", "opengl3_angle", "--fixed-fps", "10"]
        run(program, "--resolution", "640x360" if software else "1280x720", *(light if software else []),
            "--audio-driver", "Dummy", "--", "--smoke", *extra, timeout=400)
    if MAC:
        shutil.rmtree(folder / "unpacked")


# ------------------------------------------------------------------ setup

def configure():
    """The settings that make Git behave the same for both. Only for this repository, nothing outside it changes."""
    for key, value in {
        "core.hooksPath": ".githooks",      # the checks before a commit and a push, the same for both
        "core.autocrlf": "false",           # .gitattributes decides about line ends
        "merge.conflictStyle": "zdiff3",    # shows what was there before both changes
        "rerere.enabled": "true",           # remembers how a conflict was resolved
        "fetch.prune": "true",
        "push.autoSetupRemote": "true",
        "pull.ff": "only",
        "lfs.locksverify": "true",
    }.items():
        git("config", "--local", key, value)
    # Without its own hooks: .githooks/pre-push calls Git LFS already.
    git("lfs", "install", "--local", "--skip-repo")
    program = Path(shutil.which("git-lfs") or "git-lfs")
    if program.parent == PROGRAMS:
        # Nobody else's PATH knows tools/bin, so Git gets the whole path: for its filters, and for `git lfs` itself.
        quoted = f'"{program.as_posix()}"'
        git("config", "--local", "alias.lfs", f"!{quoted}")
        git("config", "--local", "filter.lfs.clean", f"{quoted} clean -- %f")
        git("config", "--local", "filter.lfs.smudge", f"{quoted} smudge -- %f")
        git("config", "--local", "filter.lfs.process", f"{quoted} filter-process")


def account():
    """Connects this folder with the person's GitHub account. Returns what only the person can do."""
    who = gh("api", "user", "--jq", '"\\(.login) \\(.id)"')
    if not who:
        return ["Sign in to GitHub: plunk sign-in. It shows a code to type in on https://github.com/login/device"]
    login, number = who.split()
    if MAC:
        # Git asks the GitHub command line for the password. The empty line switches off what the Mac has set.
        helper = "credential.https://github.com.helper"
        git("config", "--local", "--replace-all", helper, "")
        git("config", "--local", "--add", helper, f'!"{shutil.which("gh")}" auth git-credential')
    if not git("config", "--local", "user.email", check=False):
        # This repository is public. The address that GitHub made for this account keeps the person's own out of it.
        git("config", "--local", "user.name", login)
        git("config", "--local", "user.email", f"{number}+{login}@users.noreply.github.com")
    say(f"ok  GitHub as {login}, commits as {git('config', 'user.email')}")
    repository = web().partition("github.com/")[2]
    if gh("api", f"repos/{repository}", "--jq", ".permissions.push") == "true":
        say("ok  may write to the repository")
        return []
    invited = gh("api", "user/repository_invitations", "--jq", f'.[] | select(.repository.full_name == "{repository}") | .html_url')
    if invited:
        return [f"Accept the invitation: {invited}"]
    return [f"{login} may not write to {repository} yet. Ask its owner for an invitation, or sign in with another account."]


def setup():
    say(f"Setting up on {this_computer()} ...")
    version = tuple(map(int, re.search(r"(\d+)\.(\d+)", git("--version")).groups()))
    if version < (2, 35):
        raise Stop("Git is too old, 2.35 or newer is needed. " +
                   ("Update the Command Line Tools in System Settings, Software Update." if MAC else "Get it from https://git-scm.com"))
    get_program("git-lfs")
    get_program("gh")
    configure()
    say("Fetching models and sounds ...")
    git("lfs", "pull")
    say(f"ok  Git {'.'.join(map(str, version))} with LFS and hooks")
    say(f"ok  Godot {PIN['version']}: {get_godot()}")
    say("Importing the assets. The first time takes a minute ...")
    bad = import_assets()
    if bad:
        raise Stop("\n".join(bad))
    say("ok  assets")
    left = account()
    if left:
        say("LEFT TO DO, by the person, and then plunk setup again:")
        for item in left:
            say("  " + item)
    else:
        say("Ready. plunk play starts the game, plunk edit the editor.")


def sign_in():
    """Shows a code, and waits until the person has typed it in on GitHub's page."""
    get_program("gh")
    if gh("api", "user") is None:
        run("gh", "auth", "login", "--hostname", "github.com", "--git-protocol", "https", "--skip-ssh-key", "--web")
    for item in account():
        say("LEFT TO DO: " + item)


def open_app(*args):
    program = godot()
    if WINDOWS:
        plain = program.with_name(program.name.replace("_console", ""))
        program = plain if plain.is_file() else program
    subprocess.Popen([str(program), "--path", str(ROOT), *args], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     **({"creationflags": subprocess.DETACHED_PROCESS} if WINDOWS else {"start_new_session": True}))


def hook(name, args):
    """What .githooks calls."""
    if name == "pre-commit":
        if branch() == "main":
            raise Stop("Work goes on a branch, and your changes come along: plunk start <topic>")
        bad = lint.problems()
        if bad:
            raise Stop("Not committed:\n" + "\n".join("  " + b for b in bad))
    elif name == "pre-push":
        refs = [line.split() for line in sys.stdin.read().splitlines()]
        if any(len(ref) > 2 and ref[2] == "refs/heads/main" for ref in refs):
            raise Stop("main only changes through pull requests: plunk hand-in")


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(prog="plunk", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                     usage="plunk <command>")
    parser.add_argument("command")
    parser.add_argument("rest", nargs=argparse.REMAINDER)
    given = parser.parse_args(sys.argv[1:] or ["--help"])
    command, rest = given.command, given.rest

    def one():
        if len(rest) != 1:
            raise Stop(f"plunk {command} needs one name")
        return rest[0].replace("\\", "/")

    if command == "setup":
        setup()
    elif command == "sign-in":
        sign_in()
    elif command == "gh":
        return run("gh", *rest, check=False).returncode
    elif command == "status":
        status("--brief" in rest)
    elif command == "sync":
        sync()
    elif command == "start":
        start(" ".join(rest))
    elif command == "check":
        check()
    elif command == "lint":
        bad = lint.problems()
        if bad:
            raise Stop("\n".join(bad))
        say("ok  rules")
    elif command == "hand-in":
        hand_in(" ".join(rest))
    elif command in ("lock", "unlock"):
        path = one()
        say(git("lfs", command, path))
        announce(f"{command.capitalize()}ed {path}")
    elif command == "tell":
        tell(" ".join(rest))
        say("Sent.")
    elif command == "inbox":
        inbox("--all" in rest)
    elif command == "locks":
        found = locks()
        if found is None:
            raise Stop("GitHub does not answer about locks")
        say("\n".join(f"{path}  {who}" for path, who, _ in found) or "Nothing is locked.")
    elif command == "play":
        if rest:
            scene = f"scenes/{one().removeprefix('scenes/').removesuffix('.tscn')}.tscn"
            if not (ROOT / scene).is_file():
                raise Stop(f"There is no {scene}")
            open_app(f"res://{scene}")
        else:
            open_app()
    elif command == "edit":
        open_app("--editor")
    elif command == "import":
        bad = import_assets()
        say("\n".join(bad) or "ok  import")
        if bad:
            return 1
    elif command == "listen":
        listen()
    elif command == "nudge":
        nudge()
    elif command == "guard":
        return guard()
    elif command == "model":
        name = next((r for r in rest if not r.startswith("--")), "")
        if "--draft" not in rest and git("ls-files", f"assets/models/{name}.glb"):
            say(take(f"assets/models/{name}.glb") or f"assets/models/{name}.glb is locked for you.")
        return run(sys.executable, ROOT / "art" / "toolkit" / "make.py", *rest, check=False).returncode
    elif command == "sounds":
        return run(sound_python(), ROOT / "art" / "make_sounds.py", *rest, check=False).returncode
    elif command == "build":
        shots = next((r.partition("=")[2] for r in rest if r.startswith("--shots=")), None)
        build("--smoke" in rest, shots, "--software" in rest)
    elif command == "hook":
        hook(rest[0], rest[1:])
    else:
        raise Stop(f"There is no command '{command}'. plunk --help lists them all.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Stop as stop:
        print(stop, file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        sys.exit(130)
