---
name: continue-parked-thread
description: "Pick up work parked with park-thread, on any machine. Without a name, list what is parked. /continue-parked-thread [name]"
argument-hint: "[name]"
---

# Continue parked thread

Picks up work from its handoff note in `state/parked-threads/`. It works in a new thread, on any machine, and in the same thread that parked the work.

## Procedure

1. **Get the latest.** Run `git pull --rebase` in this workspace. The note may have been written on another machine.

2. **Which one.**
   - Name given: use it.
   - No name: run `python3 system/tools/parked_threads.py list`, show the owner the names with their one-line summaries, where and when each was parked, and ask which one. Then stop until they answer.
   - This is the thread that parked the work, and the note was not changed since: you already have the context. Go to step 5.

3. **Read the note** `state/parked-threads/<name>.md` in full, and open the files it points to.

4. **Check it can run here.**
   - The note's status is `continued` on another machine, and it was not parked again: someone else may be working on it. Tell the owner and ask before going on.
   - The next steps need something this machine does not have (a device, a drive, a network tunnel, files listed under "Only on the machine it was parked on"): say so in one line. Do the steps that can be done here, or stop.

5. **Get the work.** For each repo under "Pushed": fetch, switch to the branch named there, and check the commit is present. A `park/<name>` branch holds unfinished work; keep working on it, and merge it the normal way for that repo when the work is finished.

6. **Take it over.**
   ```bash
   python3 system/tools/parked_threads.py mark <name> continued
   git add state/parked-threads/<name>.md
   git commit -m "Continue <name>"
   git pull --rebase
   git push
   ```

7. **Report and go on.** Tell the owner in a few lines where things stand and what you do first. If the note has open questions for them, ask those before building. Otherwise start with the first next step.

## When the work stops again

Park it again with `/park-thread <name>`, the same name. That updates the note and hands the work back.

## Rules

- The note is the handover. Only one thread works on a parked piece of work at a time: the one that marked it `continued` last.
- Do not delete notes yourself. When the work is finished, tell the owner; `/clear-parked-thread <name>` takes it off the list on their word.
