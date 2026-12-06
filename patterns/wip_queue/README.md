# Deferred / end-of-week queue

When the usage guard says slow down, a bot does not drop its work; it queues it with a size, a priority and a
**resume checkpoint** (a path or a note). The queue is an append-only JSON-lines file.

```
python3 wip_queue.py add --bot desk-a --item "refresh the load report" --size M --priority normal \
    --resume "notes/refresh.md" --kind deferred
python3 wip_queue.py rank --kind deferred     # blockers and human decisions first, then time-sensitive, then the rest
python3 wip_queue.py done Q-001
```
Deferred items carry over until done; end-of-week items are closed by `clear-week` after the reset.
