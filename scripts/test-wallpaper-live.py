#!/usr/bin/env python3
"""Exercise real wallpaper changes and decode barriers across every live output."""
from pathlib import Path
import json
import subprocess
import time
root=Path(__file__).resolve().parents[1]

def status():
    return json.loads(subprocess.check_output(["omarchy-shell","background","severanceStatus"],text=True))
def wait_settled(expected=None):
    for _ in range(150):
        item=status()
        if not item["running"] and not item["incoming"] and all(row["ready"] for row in item["monitors"]) and (expected is None or item["current"]==expected):return item
        time.sleep(.04)
    raise AssertionError("Wallpaper did not settle: "+json.dumps(item))
initial=wait_settled()
assert initial["enabled"] and initial["durationMs"] in (0,280)
original=initial["current"]
trace=[]
try:
    process=subprocess.Popen(["omarchy","theme","bg","next"],stdout=subprocess.DEVNULL)
    for _ in range(120):
        item=status();trace.append(item)
        if item["running"]:
            assert all(row["incomingReady"] and row["participating"] for row in item["monitors"] if row["visible"]),item
        if item["count"]>initial["count"] and not item["running"] and not item["incoming"]:break
        time.sleep(.012)
    process.wait(timeout=5)
    assert process.returncode==0
    final=wait_settled()
    assert final["count"]>initial["count"]
    assert final["displayed"]==final["current"]
    if initial["durationMs"]:
        moving=[item["progress"] for item in trace if item["running"]]
        assert moving and moving==sorted(moving),("Expected monotonic motion frames",moving)
    # Fast selections must converge on the last requested still without hanging.
    paths=sorted((Path(original).parent).glob("*.png"))
    assert len(paths)>=2
    for path in paths[:3]:
        subprocess.run(["omarchy","theme","bg","set",str(path)],check=True,stdout=subprocess.DEVNULL)
    last=wait_settled(str(paths[min(2,len(paths)-1)]))
    assert last["displayed"]==last["current"]
finally:
    subprocess.run(["omarchy","theme","bg","set",original],check=True,stdout=subprocess.DEVNULL)
    wait_settled(original)
(root/"output").mkdir(exist_ok=True)
(root/"output/wallpaper-motion-trace.json").write_text(json.dumps(trace,indent=2)+"\n")
print(f"PASS: {len(initial['monitors'])} outputs, shared decode barrier, monotonic transition, rapid selections, final handoff, original wallpaper restored")
