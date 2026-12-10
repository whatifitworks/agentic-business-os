---
name: park-thread
description: "Park this thread to continue later, here or on another machine: push the work, write a named handoff note. /park-thread <name>"
argument-hint: "[name]"
---

# Park thread

Parking makes this thread's work independent of this machine and of this conversation. After it, anyone can continue with `/continue-parked-thread <name>`: a new thread on another machine, a new thread here, or this same thread.

A machine that is asleep or off cannot be reached. So everything the next thread needs must be on the remote when you finish.

## Procedure

1. **Name.** Use the name the owner gave, as a short slug (`billing-export`, `issue-450`). No name given: propose one from the thread's subject and use it. If `state/parked-threads/<name>.md` already exists and is this same work, you are updating it; if it is different work, pick another name.

2. **Push the work.** For every repo this thread changed:
   - This workspace repo: commit on its default branch and never switch its branch. Other threads may share this folder. Unfinished workspace files are committed with a `WIP:` message.
   - On a feature branch: commit and push to that branch.
   - On the default branch with finished work: commit and push as usual for that repo.
   - In a product repo, on the default branch with unfinished work: do not push half-done work to it. Create `park/<name>` from where you are (`git switch -c park/<name>`), commit there and push it. Say so in the note.
   - Commit messages for unfinished work start with `WIP:`.
   - Never commit secrets, local config or build output to make something travel. Name it in the note instead.

3. **Check nothing is left behind.** Run `python3 system/tools/parked_threads.py unpushed`. It lists every checkout and worktree under the projects folder (by default the folder that holds this workspace; pass `--projects-root` for another) with uncommitted files or unpushed commits. Deal with the ones that belong to this thread. Ignore the ones that do not.

4. **Write the note** to `state/parked-threads/<name>.md`, in the format below. Write it for a thread that has seen none of this conversation. Facts only: what you checked, not what you assume.

5. **Record and publish.**
   ```bash
   python3 system/tools/parked_threads.py mark <name> parked
   git add state/parked-threads/<name>.md
   git commit -m "Park <name>"
   git pull --rebase
   git push
   ```
   If the push fails, fix it or tell the owner. The thread is not parked until the note is on the remote.

6. **Tell the owner**, in a few lines: the name, what was pushed and where, anything that could not travel, and that `/continue-parked-thread <name>` picks it up. Then stop working on this task until it is continued.

## Note format

```markdown
---
name: <name>
summary: <one line: what this thread is working on>
status: parked
machine: <set by the tool>
updated_at: <set by the tool>
---

# <Title>

## What this thread is for

Goal, and the working rules that matter for it.

## Where it stands

What is done, what is half done, with repo, branch and commit for each.

## Pushed

- <repo>: branch <branch> at <short commit>

## Only on the machine it was parked on

Files, simulator or emulator state, local config. "Nothing" if nothing.

## Waiting on the owner

Open questions and decisions, in the owner's words where they gave them.

## Next steps

In order. The first one is what the next thread does first.

## How to build and check

Commands, device or emulator names, test accounts by name only.
```

## Rules

- No secrets, passwords or tokens in the note.
- One note per piece of work. Parking again updates the same note; the tool keeps the history at the bottom.
- If the next steps need something only one machine has (a device, a drive, a network tunnel), say which machine in "Next steps". Set `AGENTIC_OS_MACHINE` on each machine to give it a stable name; otherwise the host name is used.
