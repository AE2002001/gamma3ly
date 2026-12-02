"""
Nightly price update for the PC builder (run by Windows Task Scheduler with pythonw.exe,
so no console window pops up). Scrapes all stores, rebuilds docs/data.js and appends
what happened to data/update.log.

A store that fails keeps its previous prices (scrape.py never overwrites on failure).
"""
import os
import subprocess
import sys
import traceback
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOG = ROOT / "data" / "update.log"
LOG.parent.mkdir(exist_ok=True)

# keep the log small: only the last ~200 KB
if LOG.exists() and LOG.stat().st_size > 400_000:
    LOG.write_text(LOG.read_text(encoding="utf-8")[-200_000:], encoding="utf-8")

log = open(LOG, "a", encoding="utf-8", buffering=1)
sys.stdout = sys.stderr = log  # pythonw has no console
sys.path.insert(0, str(ROOT))

def publish():
    """Commit the new docs/data.js and push it; GitHub Pages republishes the site on push."""
    if not (ROOT / ".git").exists():
        return
    def git(*args):
        # never pop a login window at night: if GitHub needs a new login, the push just fails and is logged
        env = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never"}
        r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, env=env, timeout=300,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        print(f"git {' '.join(args)} -> {r.returncode} {(r.stdout + r.stderr).strip()[:300]}")
        return r.returncode
    git("add", "docs/data.js")
    if git("diff", "--cached", "--quiet") == 0:
        print("no price changes to publish")
        return
    git("commit", "-m", f"Prices {datetime.now():%Y-%m-%d}")
    git("push", "origin", "main")


print(f"\n=== {datetime.now():%Y-%m-%d %H:%M} nightly update start")
try:
    import scrape
    import parts
    scrape.main([])
    parts.build()
    publish()
    print(f"=== {datetime.now():%Y-%m-%d %H:%M} done")
except Exception:  # noqa: BLE001
    traceback.print_exc()
    print(f"=== {datetime.now():%Y-%m-%d %H:%M} FAILED (page keeps the previous prices)")
finally:
    log.close()
