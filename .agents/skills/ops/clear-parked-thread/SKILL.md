---
name: clear-parked-thread
description: "Take a finished or dropped parked thread off the list; the work stays. /clear-parked-thread [name]"
argument-hint: "[name]"
---

# Clear parked thread

Takes a finished piece of work off the parked list by removing its note from `state/parked-threads/`. The note stays in git history. It does not touch the work itself.

## Procedure

1. **Get the latest.** Run `git pull --rebase` in this workspace.

2. **Which one.**
   - Name given: use it.
   - No name: run `python3 system/tools/parked_threads.py list`, show the owner the names with their summaries and who holds each, and ask which one. Then stop until they answer.

3. **Read the note** `state/parked-threads/<name>.md` and check two things before clearing:
   - **Someone is working on it.** Status `continued` on another machine, or on this machine by a different thread: tell the owner and ask before going on.
   - **Work that would be left hanging.** For each repo under "Pushed", look for a `park/<name>` branch (`git ls-remote --heads origin park/<name>`). If it exists and is not merged into the default branch, the unfinished work lives only there. Say so and ask: merge it first, keep the branch, or drop it. Never delete an unmerged branch without the owner's yes.

4. **Tidy the branches.** A `park/<name>` branch that is fully merged can be deleted, locally and on the remote.

5. **Clear and publish.**
   ```bash
   python3 system/tools/parked_threads.py clear <name>
   git add -A state/parked-threads
   git commit -m "Clear parked thread <name>"
   git pull --rebase
   git push
   ```

6. **Tell the owner** in one or two lines: what was cleared, and anything that stays (an unmerged branch they chose to keep, an open PR).

## Rules

- Clearing removes the note, never the work. Files, commits and PRs stay as they are.
- Clear only on the owner's word. A thread does not clear its own note just because it thinks the work is done.
