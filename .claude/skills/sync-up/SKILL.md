---
name: sync-up
description: Bring in the teammate's newest work and see what they are changing. Use on your own before every new piece of work and when asked to sync, pull, update or catch up, before touching a scene or model, and when `plunk status` says that main has moved on.
---

1. Run `./plunk status`. It lists the branches of the other one, the files that both of you change, locks and open pull requests.
2. Run `./plunk sync`. Changes that are not committed are kept.
3. If it stops with conflicts:
   - Read both sides of every file, and `git log --oneline HEAD...origin/main -- <file>` for the reasons. Both changes have to survive.
   - Never mix `.tscn`, `.tres`, `.import` or binaries by hand. Take one side whole and make the smaller change again on top of it.
   - If the two sides want different things, ask the person. Do not pick a winner.
   - `git add` the files, `git commit`, then `./plunk check`.
4. For new work: `./plunk start <topic>`. For work under way, stay on its branch.
5. Say in two or three sentences what came in and whether anything of it touches the current work.

Never use `git reset --hard`, `git push --force`, `git clean` or `git checkout -- .` to get out of a conflict. `git merge --abort` always leads back.
