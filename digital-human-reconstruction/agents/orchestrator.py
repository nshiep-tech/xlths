"""Master agent: runs stages in order, gates each on the previous report, guards the references, logs everything.

Usage:
  orchestrator.py status
  orchestrator.py lock                      # record SHA-256 of assets/reference (once, when references change on purpose)
  orchestrator.py run --from 4 --to 7 --models DIR [--hy3d DIR --weights DIR]
"""
import argparse, hashlib, json, subprocess, sys, time
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCK, STATE = ROOT/"configs/reference.lock.json", ROOT/"outputs/state.json"
CFG = json.loads((ROOT/"configs/pipeline.json").read_text())
STAGES = [next(s for s in CFG["stages"] if s["id"] == i) for i in CFG["order"]]


def hashes():
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT/"assets/reference").glob("*")) if p.is_file()}

def guard():
    if not LOCK.exists(): sys.exit("No reference lock. Run: orchestrator.py lock")
    if hashes() != json.loads(LOCK.read_text()): sys.exit("STOP: a file in assets/reference changed. No module may modify the references.")

def state(): return json.loads(STATE.read_text()) if STATE.exists() else {}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("action", choices=["status", "lock", "run"])
    ap.add_argument("--from", dest="a", type=int, default=2); ap.add_argument("--to", dest="b", type=int, default=7)
    for k in ("models", "hy3d", "weights"): ap.add_argument("--"+k, default="")
    a = ap.parse_args()
    if a.action == "lock": LOCK.write_text(json.dumps(hashes(), indent=1)); return print(LOCK.read_text())
    guard(); st = state()
    if a.action == "status":
        for s in STAGES: print(f"{s['id']} {s['name']:<26} report={'yes' if (ROOT/s['report']).exists() else 'MISSING'}  last={st.get(str(s['id']), {}).get('end', '-')}")
        if "face_identity_original.png" not in hashes(): print("WARNING: face_identity_original.png is missing; identity against the original cannot be measured.")
        return
    ids = CFG["order"]; todo = STAGES[ids.index(a.a):ids.index(a.b)+1]
    for s in todo:
        i = ids.index(s["id"])
        if i and not (ROOT/STAGES[i-1]["report"]).exists(): sys.exit(f"GATE: stage {STAGES[i-1]['id']} has no report; stage {s['id']} refused.")
        cmd = s["cmd"].format(py=sys.executable, models=a.models, hy3d=a.hy3d, weights=a.weights); t = time.time(); print("==", s["id"], s["name"], flush=True)
        log = ROOT/f"outputs/logs/stage{s['id']}.log"; log.parent.mkdir(exist_ok=True)
        with open(log, "w") as fh: rc = subprocess.run(cmd, shell=True, cwd=ROOT, stdout=fh, stderr=subprocess.STDOUT).returncode
        rep = ROOT/s["report"]; fresh = rep.exists() and rep.stat().st_mtime >= t-1
        st[str(s["id"])] = dict(ok=rc == 0 and fresh, exit=rc, seconds=round(time.time()-t, 1), end=datetime.now(timezone(timedelta(hours=7))).isoformat(timespec="seconds"))
        STATE.write_text(json.dumps(st, indent=1)); guard()
        if not st[str(s["id"])]["ok"]: sys.exit(f"Stage {s['id']} failed (exit {rc}, fresh report: {fresh}). See {log}")
        print("   ok", st[str(s["id"])]["seconds"], "s")


if __name__ == "__main__": main()
