---
name: hand-in
description: Commit, check, push and open a pull request for finished work. Use on your own as soon as a piece of work does what it should, before saying that it is done, and when asked to hand in, ship, push or open a pull request.
---

1. `git status` and `git diff`. Leave out what does not belong to this piece of work.
2. On main? `./plunk start <topic>` first. The changes come along.
3. Commit in steps that each make sense alone. The first line says what is different for the player or the team, in the imperative, under 70 letters.
4. For anything visible, look at it in the running game before handing it in.
5. `./plunk hand-in "<title>"`. It syncs, runs all checks, pushes and opens the pull request, or updates the one that is there.
6. Fill in "How it was tried" with what was really tried, and on which system. GitHub plays the exported game on Windows and on a Mac. Read the result with `./plunk gh pr checks --watch`, and look at its pictures if the change is visible (`./plunk gh run download <run> -n pictures-macos`).
7. If a check fails, fix it and hand in again.
8. When all is green, tell the person what is different in the game and ask once whether to merge. After their yes, merge and run `./plunk sync`, which also unlocks your files.

Do not merge without the person's word. Merge with `./plunk gh pr merge --squash --delete-branch`.
