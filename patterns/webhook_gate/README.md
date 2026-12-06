# Webhook gate

"POST only when there is real work."

* `webhook_post.py`: sends one POST per released research job to a Grok automation's webhook, then moves the file to
  `inflight/`. With an empty `requests/` folder it makes no network call at all.
* `dispatch_gate.sh`: wakes a bot's routine by webhook only when the count of actionable items is above zero and has
  changed since the last wake.

URLs and tokens come from the environment (see `../../SECURITY.md`).
