#!/usr/bin/env python3
"""Confronta il data.js pubblicato su GitHub Pages con quello locale e mostra la freschezza."""
import json, sys, datetime, urllib.request, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = "https://sverz1.github.io/osservatorio-security/data.js"

def load(text):
    i = text.index("window.OBS_DATA = ")
    return json.loads(text[i + len("window.OBS_DATA = "):].rstrip(";\n"))

def show(label, d):
    newest = datetime.datetime.fromtimestamp(d.get("newest", 0), datetime.timezone.utc)
    print(f"{label}: items={len(d.get('items', []))} generatedAt={d.get('generatedAt')} "
          f"label={d.get('generatedLabel')} newest={newest.isoformat()}")

def main():
    local = load(open(os.path.join(ROOT, "data.js"), encoding="utf-8").read())
    show("locale ", local)
    try:
        req = urllib.request.Request(LIVE + "?t=" + str(int(datetime.datetime.now().timestamp())),
                                     headers={"User-Agent": "osservatorio-check"})
        live = load(urllib.request.urlopen(req, timeout=20).read().decode("utf-8"))
    except Exception as e:
        print("live: ERRORE", e)
        return 1
    show("live   ", live)
    same = (len(live.get("items", [])) == len(local.get("items", []))
            and live.get("newest") == local.get("newest"))
    print("live allineato al locale:", "SI" if same else "NO")
    if not same:
        return 2
    try:
        gen = datetime.datetime.fromisoformat(live["generatedAt"].replace("Z", "+00:00"))
        age = (datetime.datetime.now(datetime.timezone.utc) - gen).total_seconds() / 60
        print(f"età ultimo build: {age:.1f} minuti")
    except Exception:
        pass
    return 0

if __name__ == "__main__":
    sys.exit(main())
