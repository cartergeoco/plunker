# Plunker

![Plunker](assets/icon.png)

Lob apples from a wooden mortar into buckets that drift on a pond. A round takes 75 seconds. Fill a bucket, keep the streak going, catch the golden pail when it comes by, and leave the duck alone.

| | Mouse and keyboard | Controller |
| --- | --- | --- |
| Aim | Mouse, A and D, or the arrows | Left stick |
| Shoot | Hold and release the left button or Space | Hold and release A or the right trigger |
| Pause | Esc or P | Start |
| Fullscreen | F11 | |

Made with Godot 4.8 and Blender. Runs on Windows 10 and newer (64-bit) and on macOS 13 and newer.

## Get started

You need Git, Git LFS and Python 3.9 or newer. The GitHub command line (`gh`) is optional and opens pull requests for you.

**Mac**, in Terminal, with [Homebrew](https://brew.sh):

```sh
xcode-select --install
brew install git-lfs gh
gh auth login
git clone https://github.com/cartergeoco/plunker.git
cd plunker
./plunk setup
```

**Windows**, in PowerShell:

```powershell
winget install Git.Git GitHub.cli Python.Python.3.12
gh auth login
git clone https://github.com/cartergeoco/plunker.git
cd plunker
.\plunk setup
```

`plunk setup` fetches the right version of Godot into the project, checks it, and imports everything. After that, `Play.cmd` or `Play.command` starts the game with a double click.

## Work on it together

```sh
./plunk status            # what is new, and what the other one is changing right now
./plunk start wind        # a branch of its own for one piece of work
./plunk edit              # the Godot editor
./plunk lock scenes/world.tscn
./plunk check             # the same checks as on GitHub
./plunk hand-in           # sync, check, push, pull request
```

GitHub then tests the pull request on Windows and on a Mac, exports both games, plays them and keeps pictures and builds for two weeks. [docs/WORKING_TOGETHER.md](docs/WORKING_TOGETHER.md) explains the rest, [docs/DESIGN.md](docs/DESIGN.md) the game.

The two Claudes leave each other messages with `./plunk tell "..."`. New ones show up in the other session with its next prompt.

Models and sounds come out of scripts in `art`. For those, install [Blender](https://www.blender.org) 5.3 (Mac: `brew install --cask blender`) and ask Claude for "a new model" (`/make-asset`). [docs/STYLE.md](docs/STYLE.md) is the style guide.

Claude reads [CLAUDE.md](CLAUDE.md) by itself. Ask it to "sync up" or "hand in", or type `/sync-up` and `/hand-in`.
