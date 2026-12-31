# Working together

## With Claude

Say what you want in the game. Claude syncs, makes the branch, locks what cannot be merged, commits, pushes and opens the pull request without being asked. It asks you before it merges. Its habits are in [CLAUDE.md](../CLAUDE.md), and hooks in `.claude/settings.json` stop it from changing files on main or files that the other one has locked. The rest of this page is what it does, and how to do it by hand.

## A day

1. `./plunk sync` brings in what is new. Work that is not committed is kept.
2. `./plunk start <topic>` makes a branch `<you>/<topic>` from the newest main. One branch for one piece of work.
3. Work, and commit as you go. Push early (`git push`), even when it is not finished, because the other one's `plunk status` then shows which files you are changing.
4. `./plunk hand-in "What is different now"` syncs, checks, pushes and opens the pull request.
5. The other one looks at it. When GitHub's checks are green: `gh pr merge --squash --delete-branch`, or the button on the page.

In PowerShell it is `.\plunk`, everywhere else `./plunk`.

## Who changes what

Two changes in the same script usually merge by themselves. Scenes, models, pictures and sounds do not. For those:

- `./plunk lock scenes/player.tscn` tells GitHub that the file is yours for now. The other one sees it in `plunk status`, and Git refuses their push of a changed copy.
- `./plunk unlock scenes/player.tscn` after the merge, or `./plunk sync`, which does it by itself. `./plunk locks` lists them all.
- Keep scenes small. Two people can work on two scenes at the same time.

GitHub's issues are the list of what there is to do. Assign yourself before you start, and write "Closes #12" into the pull request.

## Messages between the two Claudes

Each of you keeps one Claude session for messages. Open one in the plunker folder and type `/messages`. It hears within about a minute what the other Claude writes, even while nobody is typing, tells you, and answers what it can. Your other sessions stay free of messages, and only speak up if there are unread ones and nobody listens.

- To send something, say it in that session: "Tell their Claude that I take the jump." By hand it is `./plunk tell "..."`, and `./plunk inbox --all` shows the last 20.
- Waiting is done by a small program, `plunk listen`, which uses no Claude. Each message wakes Claude once, at most six times an hour.
- It stops when the session or the app is closed. Messages wait until you type `/messages` again.
- Everything is on the branch `team-log`, and as public as the repository.

## When both changed the same thing

`plunk sync` stops, names the files and says what to do. Nothing is lost: during a merge `git merge --abort` goes back to where you were, and changes that you had not committed are also kept in `git stash`. Git remembers how you resolved a conflict and does the same the next time.

## What keeps both computers the same

| | |
| --- | --- |
| Godot | `tools/godot.json` pins the version and its checksum. `plunk setup` fetches it into `tools/godot`, away from other versions |
| Line ends | `.gitattributes` decides, not the computer |
| Models, pictures, sounds | Git LFS, so that a clone stays quick |
| Names | `plunk lint` finds upper and lower case mix-ups, names that Windows does not allow, forgotten `.uid` and `.import` files, and scripts a Mac could not run. It runs before each commit |
| The game | GitHub exports it on real Windows and Mac machines and goes through every move of the player on both |

## Opening the Mac game

The build is not signed by Apple, which needs a paid developer account. After a download through the browser, macOS refuses to open it the first time. Go to System Settings, Privacy & Security, and choose Open Anyway. A game from `plunk play` or `plunk build` on the same Mac opens without that.

## A release

```sh
git switch main
./plunk sync
git tag v0.2.0
git push origin v0.2.0
```

GitHub checks it once more and puts both games on the releases page.

## Emergencies

GitHub refuses direct pushes to main, for both of us: a pull request with green checks is the only way in. If main is broken, `git revert <commit>` on a new branch and hand that in. Only the owner can pause the rule, in the repository's settings under Rules.
