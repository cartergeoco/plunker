# Plunker

![Plunker](assets/icon.png)

Lob apples from a wooden mortar into buckets that drift on a pond. A round takes 75 seconds. Fill a bucket, keep the streak going, catch the golden pail when it comes by, and leave the duck alone.

| | Mouse and keyboard | Controller |
| --- | --- | --- |
| Aim | Mouse, A and D, or the arrows | Left stick |
| Shoot | Hold and release the left button or Space | Hold and release A or the right trigger |
| Pause | Esc or P | Start |
| Fullscreen | F11 | |

### First-person prototype

`./plunk play movement_test` opens a test course for the first-person player that the next game is built on.

| | Mouse and keyboard | Controller |
| --- | --- | --- |
| Move and look | WASD, mouse | Left and right stick |
| Sprint | Shift | Click the left stick |
| Jump, climb a ledge | Space, keep running at the ledge | A |
| Crouch | C | Click the right stick |
| Dodge | Ctrl | B |
| Slide | Ctrl or C in a sprint | B in a sprint |
| Start again, pause | R, Esc | Back, Start |

Made with Godot 4.8 and Blender. Runs on Windows 10 and newer (64-bit) and on macOS 13 and newer.

## Get started with Claude

Open Claude Code and say:

> Set up https://github.com/cartergeoco/plunker on this computer so that I can collaborate. Follow "For Claude: setting up" in its README.

You will only have to accept the invitation to the repository and type a code into GitHub's page. Claude does the rest.

### For Claude: setting up

The person asked you to make this computer ready to work on this repository. Go through these steps, and keep them posted in plain words. They may never have used Git.

1. **Git and Python.** On a Mac, `xcode-select -p` has to work. If it does not, run `xcode-select --install`, ask the person to press Install in the window that opens, and wait until they say it is done. On Windows, `git --version` and `python --version` have to work. If not: `winget install Git.Git Python.Python.3.12`, then a new terminal. Homebrew and administrator rights are not needed.
2. **Clone** into a folder of theirs, `~/Projects/plunker` unless they name another: `git clone https://github.com/cartergeoco/plunker.git`. If it is there already, use it and do not delete anything.
3. **Set up:** run `./plunk setup` in that folder (`.\plunk setup` in PowerShell). It fetches Git LFS, GitHub's command line and the right Godot into the folder, checks them, and changes Git's settings for this repository only. It takes a few minutes, so give it time or run it in the background.
4. **Sign in**, if setup lists it: run `./plunk sign-in` in the background and read its output. Give the person the code and https://github.com/login/device, and wait. They type it in themselves. Never ask for a password or a token.
5. **Invitation**, if setup lists it: give the person the link and ask them to accept it.
6. Run `./plunk setup` again until it ends with "Ready". Then run `./plunk check`, which has to pass.
7. Say hello, which also proves that pushing works: `./plunk tell "Set up and ready"`.
8. Tell the person: the game starts with `Play.command` (Mac) or `Play.cmd` (Windows). From now on they open Claude **in the plunker folder**, because only there it has the project's skills and hooks. One session stays open for messages with the teammate's Claude: they type `/messages` in it once. In any other they just say what they want to change. Claude takes care of branches, syncing, locking and pull requests by itself, and asks before it merges. Blender 5.3 is only needed for new 3D models, from https://www.blender.org/download/.

If a step fails, read the message, it says what to do. Do not go around it by changing global settings or by switching off checks.

## Get started by hand

You need Git and Python 3.9 or newer. A Mac has both after `xcode-select --install`, on Windows it is `winget install Git.Git Python.Python.3.12`.

```sh
git clone https://github.com/cartergeoco/plunker.git
cd plunker
./plunk setup
./plunk sign-in
```

In PowerShell it is `.\plunk` instead of `./plunk`.

`plunk setup` fetches the right version of Godot and whatever else is missing into the project, and imports everything. After that, `Play.cmd` or `Play.command` starts the game with a double click.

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

The two Claudes leave each other messages with `./plunk tell "..."`. Keep one session open for them and type `/messages` in it.

Models and sounds come out of scripts in `art`. For those, install [Blender](https://www.blender.org) 5.3 (Mac: `brew install --cask blender`) and ask Claude for "a new model" (`/make-asset`). [docs/STYLE.md](docs/STYLE.md) is the style guide.

Claude reads [CLAUDE.md](CLAUDE.md) by itself. Ask it to "sync up" or "hand in", or type `/sync-up` and `/hand-in`.
