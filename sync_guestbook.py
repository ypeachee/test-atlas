#!/usr/bin/env python3
"""把 ntfy 中转的留言落盘到 guestbook.json，并推送。由 Hermes 定时任务调用。"""
import json, subprocess, sys, time, urllib.request
from pathlib import Path

TOPIC = "atlas-gb-7c675dae1a4b65bc9ff802a5"
ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / "guestbook.json"


def fetch():
    url = f"https://ntfy.sh/{TOPIC}/json?poll=1&since=all"
    req = urllib.request.Request(url, headers={"User-Agent": "atlas-guestbook-sync"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read().decode("utf-8", "replace")


def main():
    try:
        raw = fetch()
    except Exception as e:
        print(f"fetch failed: {e}")
        return 1

    try:
        items = json.loads(ARCHIVE.read_text(encoding="utf-8"))
    except Exception:
        items = []
    known = {x.get("id") for x in items}

    added = 0
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            o = json.loads(line)
        except Exception:
            continue
        msg = o.get("message") or ""
        if o.get("event") != "message" or not msg.startswith("GB2|"):
            continue
        try:
            p = json.loads(msg[4:])
        except Exception:
            continue
        mid = o.get("id")
        if not mid or mid in known:
            continue
        items.append({
            "id": mid,
            "n": str(p.get("n") or "匿名")[:16],
            "m": str(p.get("m") or "")[:220],
            "t": int(o.get("time") or time.time()),
        })
        known.add(mid)
        added += 1

    if not added:
        print("no new messages")
        return 0

    items.sort(key=lambda x: x.get("t", 0))
    ARCHIVE.write_text(json.dumps(items, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(ROOT), "add", "guestbook.json"], check=True)
    subprocess.run([
        "git", "-C", str(ROOT), "-c", "user.name=atlas-bot",
        "-c", "user.email=atlas-bot@users.noreply.github.com",
        "commit", "-q", "-m", f"chore(guestbook): 归档 {added} 条留言",
    ], check=True)
    subprocess.run(["git", "-C", str(ROOT), "push", "-q", "origin", "main"], check=True)
    print(f"archived {added}, total {len(items)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
