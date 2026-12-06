# The project queue: how a team of bots finishes a multi-part job without waiting around

**Problem we hit:** a finished piece of work sat unread because the next bot was told to "do it later".
The inputs were ready hours earlier and nothing woke the bot until hours after its deadline. The fix is a
queue where deadlines never delay work and a missed deadline can never go quiet.

Code: [`patterns/project_queue`](../patterns/project_queue). It is a reference implementation with unit tests.

## The pieces of the idea
- **Owner.** Every project has one owner bot, who is responsible for it and is woken when a piece blocks.
- **Pieces.** A project is split into pieces. Each piece has a bot, a size (S, M or L) and a deadline.
- **Waits-for.** A piece lists the pieces it needs. It enters its bot's queue only when all of them are done,
  and the moment the last one is done, it is released. Nothing waits for a clock.
- **Deadline = the latest wake.** A deadline is the latest time a bot may be woken, never the earliest time it
  may work. Deadlines exist so small jobs can stack up and be done in one wake, which saves tokens.
- **Clear the whole queue on wake.** When a bot wakes and the usage guard is fine, it does everything in its
  queue in deadline order, due or not. A bot never skips a waiting job because it is "not due yet".
- **A timed item needs a way to wake its bot.** The queue refuses a deadline for a bot with no working wake path.
  Important, immediate and priority items only need the path to exist.

## Priority mode: the cascade
When the human marks a project a priority, every open piece becomes due now. The queue then:
1. **Fires pieces in parallel.** Every piece whose inputs are done is pushed to its bot and that bot is woken
   at once, with no batching and no holding window.
2. **Fires the next piece instantly.** When a piece is finished, the queue releases whatever was waiting for it
   in the same step and wakes that bot, down the chain until the project is done.
3. **Sends blocks to the owner.** If a piece fails or is blocked, the owner is woken now. Only if the reason is
   that the human alone can fix it does the human get a push.
4. **Says "ready for review" immediately.** When the last piece lands, the human review message goes out right
   away, not on the next scheduled digest.
5. **Ends cleanly.** When the project is complete, priority switches off and normal pacing returns, because each
   cascade costs extra wakes.

```mermaid
flowchart TD
  H((Human)) -->|marks project priority + reason| P[Every open piece: deadline = now]
  P --> R{Inputs done?}
  R -->|yes| W[Push to bot's queue and wake it now]
  R -->|no| WAIT[Wait for its inputs]
  W --> DO[Bot works its queue]
  DO -->|piece done| NEXT[Release everything that was waiting on it]
  NEXT --> R
  DO -->|piece fails or blocks| OWN[Wake the project owner now]
  OWN -->|only the human can fix| H
  NEXT -->|all pieces done| REV[Send ready for review immediately]
  REV --> H
  H -->|approves| END[Priority off, normal pacing]
```

## What the usage guard does
The guard has three states: ok, caution (slowdown) and cease (full stop).
- **ok:** everything runs, and a woken bot clears its whole queue.
- **caution (slowdown):** only priority work runs, plus small items that are already past their deadline.
  Everything else is held in the queue.
- **cease (full stop):** only priority work that the human explicitly overrode the stop for runs.
  Everything else is held, and being marked important or urgent does not bypass the stop.
- **After the reset:** held items go first, in deadline order. Held work is never lost.

Why so strict: one big queue cleared during a slowdown can burn the rest of the week's budget on work that was
not urgent. Waking costs little; the work itself costs the same now or later, so held work simply waits.
A wake tells the bot exactly which items it may do under the current state, so the bot does not have to decide.

## The missed-deadline alarm (dead-man)
_Why it exists: a missed deadline on an important job went unnoticed, so we added an alarm that cannot stay quiet._

A separate check looks at every open item that the guard is allowing to run:
- **10 minutes after its deadline:** a watcher bot is woken so it can wake or fix the late bot.
- **30 minutes after its deadline:** the human gets one high-priority push naming the bot and the item.
- Each step fires once. Work that our own guard is holding is not counted as missed.

## Per-item cost log
When a bot finishes an item it reads the usage meter before and after and records both. Each row in the CSV has
the bot, size, whether it was priority, the guard state and the difference. After a few weeks the averages per size
replace guesses. With no data yet the queue reports "unmeasured", never an invented number.

## What is deliberately not here
Bot names, the wake transport, the notification service, the real item text and the production config. The
reference uses made-up bots and hooks that only record what they would have done.
