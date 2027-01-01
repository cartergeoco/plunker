"""Build a model:  python art/toolkit/make.py <name> [--look | --draft] [--large]

Runs art/source/<name>/build.py in headless Blender and prints only the useful lines.
--look   only the clay of a character from art/toolkit/character.py, in seconds.
--draft  small textures and a quick preview; does not touch assets/models.
--large  preview at twice the size, to crop and study details.
"""
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def find_blender():
    candidates = [os.environ.get("BLENDER"),
                  r"C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe",
                  "/Applications/Blender.app/Contents/MacOS/Blender",
                  str(Path.home() / "Applications/Blender.app/Contents/MacOS/Blender"),
                  str(Path.home() / "Library/Application Support/Steam/steamapps/common/Blender/Blender.app"
                                    "/Contents/MacOS/Blender"),
                  shutil.which("blender")]
    candidates += sorted(Path(r"C:\Program Files\Blender Foundation").glob("*/blender.exe"), reverse=True)
    for c in candidates:
        if c and Path(c).is_file():
            return str(c)
    sys.exit("Blender not found. Set the BLENDER environment variable to its executable.")


def main():
    names = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(names) != 1:
        sys.exit(__doc__)
    folder = ROOT / "source" / names[0]
    script = folder / "build.py"
    if not script.is_file():
        sys.exit(f"Missing {script}")
    start = time.time()
    run = subprocess.run(
        [find_blender(), "-b", "--factory-startup", "--python-exit-code", "1", "--python", str(script),
         "--", *[a for a in sys.argv[1:] if a.startswith("--")]],
        capture_output=True, text=True, encoding="utf-8", errors="replace")
    log = run.stdout + run.stderr
    (folder / "build.log").write_text(log, encoding="utf-8")
    print("\n".join(line for line in log.splitlines() if line.startswith("KIT ")))
    if run.returncode:
        at = log.rfind("Traceback")
        print(log[at:][:3000] if at >= 0 else log[-2000:])
    print(f"{'FAILED' if run.returncode else 'done'} in {time.time() - start:.0f}s")
    sys.exit(run.returncode)


if __name__ == "__main__":
    main()
