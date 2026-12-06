# Grok controller

A zero-token script that paces research jobs sent to Grok automations. **No direct model-API calls**: the controller only
moves a job file from `held/` to `requests/`; `../webhook_gate/webhook_post.py` then sends one webhook per job.

Pacing: estimate the usage meter from the last real reading plus a learned percent-per-job; spread jobs on an even curve
to (target - reserve)% by the burn start; then release at a short fixed gap up to the burn target just before the weekly
reset. A `PAUSE` file, too many jobs outstanding, or a full disk always win.

```
GC_BASE=./jobs python3 grok_controller.py tick        # from a 5-minute timer
GC_BASE=./jobs python3 grok_controller.py meter 41.5  # record a real reading
GC_BASE=./jobs python3 grok_controller.py status
```
