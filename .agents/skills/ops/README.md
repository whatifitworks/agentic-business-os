# Ops Skills

Reusable operating-system skills: onboarding, health checks, recurring review, scheduled task execution, adapter workflows, learning review, and skill improvement.

Also includes generic daily and weekly planning skills: `daily-planning` and `weekly-review`.

Parking: `park-thread` pushes a thread's work and writes a handoff note to `state/parked-threads/`, `continue-parked-thread` picks it up later on any machine, and `clear-parked-thread` takes finished work off the list.
