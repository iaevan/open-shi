"""Render the Remotion scenes (episode3/mograph) that timeline_A/B.json asks for into $EP/mog/<id>.mp4.
usage: python3 render_mog.py [--force]        needs node + the mograph project's node_modules (npm install in episode3/mograph).
A scene is re-rendered only when its duration, cues or props changed (signature file next to the video)."""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2common import EP
HERE = os.path.dirname(os.path.abspath(__file__)); MG = os.path.abspath(os.path.join(HERE, "..", "mograph")); force = "--force" in sys.argv
jobs = []
for part in "AB":
    T = json.load(open(f"{EP}/timeline_{part}.json"))
    for s in T["shots"]:
        if s["k"] == "mog": jobs.append(dict(id=s["mog"], comp=s["comp"], props=s.get("props", {}), cues=s["cues"], dur=round(s["t1"] - s["t0"], 2)))
        elif s.get("mogid"): jobs.append(dict(id=s["mogid"], comp="Chapter", props=dict(title=s["title"], bg=f"bg/c{s['mogid'].split('_')[1]}.jpg", kicker="MARLA GIBBS"), cues={}, dur=round(s["t1"] - s["t0"], 2)))
if "--dump" in sys.argv:
    for j in jobs: j["out"] = f"{EP}/mog/{j['id']}.mp4"
    json.dump(jobs, open(sys.argv[sys.argv.index("--dump") + 1], "w"), indent=1); sys.exit(0)
todo = []
for j in jobs:
    j["out"] = f"{EP}/mog/{j['id']}.mp4"; sig = json.dumps({k: j[k] for k in ("comp", "props", "cues", "dur")}, sort_keys=True)
    if not force and os.path.exists(j["out"]) and os.path.exists(j["out"] + ".sig") and open(j["out"] + ".sig").read() == sig: continue
    j["sig"] = sig; todo.append(j)
print(f"{len(jobs)} Remotion scenes, {len(todo)} to render ({sum(j['dur'] for j in todo):.0f} s)", flush=True)
if todo:
    os.makedirs(f"{EP}/mog", exist_ok=True); jf = f"{EP}/mog/jobs.json"; json.dump(todo, open(jf, "w"), indent=1)
    subprocess.run(["node", "render.mjs", "videos", jf, "4"], cwd=MG, check=True)
    for j in todo: open(j["out"] + ".sig", "w").write(j["sig"])
