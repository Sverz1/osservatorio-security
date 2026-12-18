#!/usr/bin/env python3
"""Aggiorna data.js e lo pubblica su GitHub ogni INTERVAL secondi.

Serve come rete di sicurezza quando il cron di GitHub Actions non parte.
Uso: nohup python3 scripts/autopilot.py >> autopilot.log 2>&1 &
"""
import os, subprocess, time, datetime, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INTERVAL = int(os.environ.get("OBS_INTERVAL", "600"))
BRANCH = os.environ.get("OBS_BRANCH", "main")
GIT_NAME = "Sverz1"
GIT_EMAIL = "fabio.campitelli@live.it"

def log(msg):
    print(datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"), msg, flush=True)

def run(cmd, timeout=300):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout)

def pull_rebase():
    for cmd in (["git", "fetch", "origin"], ["git", "rebase", "origin/" + BRANCH]):
        r = run(cmd)
        if r.returncode != 0:
            log("git error: " + (r.stderr or r.stdout).strip()[:300])
            # in case of conflict on data.js, keep local generated file
            if "data.js" in (r.stderr or r.stdout):
                run(["git", "checkout", "--ours", "data.js"])
                run(["git", "add", "data.js"])
                run(["git", "-c", f"user.name={GIT_NAME}", "-c", f"user.email={GIT_EMAIL}", "rebase", "--continue"])
            else:
                run(["git", "rebase", "--abort"])
                return False
    return True

def cycle():
    log("start update")
    pull_rebase()
    r = run(["python3", os.path.join(ROOT, "scripts", "build_data.py")], timeout=900)
    if r.returncode != 0:
        log("build failed: " + (r.stderr or r.stdout).strip()[:500])
        return
    d = run(["git", "diff", "--quiet", "--", "data.js"])
    if d.returncode == 0:
        log("nessuna modifica")
        return
    run(["git", "add", "data.js"])
    c = run(["git", "-c", f"user.name={GIT_NAME}", "-c", f"user.email={GIT_EMAIL}",
             "commit", "-q", "-m", "Aggiorna data.js automaticamente"])
    if c.returncode != 0:
        log("commit failed: " + (c.stderr or c.stdout).strip()[:400])
        return
    p = run(["git", "push", "origin", "HEAD:" + BRANCH], timeout=120)
    if p.returncode != 0:
        log("push failed, retry after rebase: " + (p.stderr or p.stdout).strip()[:300])
        if pull_rebase():
            p = run(["git", "push", "origin", "HEAD:" + BRANCH], timeout=120)
    if p.returncode == 0:
        log("pushed " + (run(["git", "rev-parse", "--short", "HEAD"]).stdout.strip()))
    else:
        log("push FAILED: " + (p.stderr or p.stdout).strip()[:400])

def main():
    log(f"autopilot avviato, intervallo {INTERVAL}s")
    while True:
        try:
            cycle()
        except Exception as e:
            log("errore ciclo: " + repr(e))
        time.sleep(INTERVAL)

if __name__ == "__main__":
    main()
