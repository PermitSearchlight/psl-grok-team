#!/usr/bin/env python3
"""Watcher: send one webhook POST per released job, then move the job to inflight/.

The destination is a Grok automation (a Grok scheduled task / routine that has a webhook trigger). The
URL and any bearer token come from the environment, never from the repo:

    GROK_AUTOMATION_WEBHOOK_URL   required
    GROK_AUTOMATION_TOKEN         optional bearer token
    GC_BASE                       job folders (default ./jobs); reads requests/, writes inflight/

A timer runs this every ~30 s. With nothing in requests/ it exits without any network call
("POST only when there is real work"). A failed POST leaves the file in requests/ for the next run.
"""
import json
import os
import shutil
import sys
import urllib.error
import urllib.request
from pathlib import Path

BASE = Path(os.environ.get("GC_BASE", "jobs"))


def post(url: str, payload: dict, token: str | None) -> int:
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), method="POST",
                                 headers={"Content-Type": "application/json"})
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status


def main() -> int:
    files = sorted((BASE / "requests").glob("*.json")) if (BASE / "requests").is_dir() else []
    if not files:
        return 0                                           # real work only: no files, no POST
    url = os.environ.get("GROK_AUTOMATION_WEBHOOK_URL")
    if not url:
        print("GROK_AUTOMATION_WEBHOOK_URL is not set", file=sys.stderr)
        return 2
    token = os.environ.get("GROK_AUTOMATION_TOKEN")
    (BASE / "inflight").mkdir(exist_ok=True)
    for f in files:
        payload = {"job_id": f.stem, "task": json.loads(f.read_text())}
        try:
            status = post(url, payload, token)
        except (urllib.error.URLError, TimeoutError) as e:
            print(f"{f.name}: POST failed ({type(e).__name__}); will retry", file=sys.stderr)
            continue
        if 200 <= status < 300:
            shutil.move(str(f), str(BASE / "inflight" / f.name))
            print(f"{f.name}: sent")
    return 0


if __name__ == "__main__":
    sys.exit(main())
