#!/usr/bin/env python3
"""Exercise the overlay through real Wayland key events; capture final previews."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import time

root=Path(__file__).resolve().parents[1]
installed="--installed" in sys.argv
config=(Path(os.environ.get("XDG_CONFIG_HOME",Path.home()/".config"))/"omarchy/themes/severance-the-other-side/easter-egg") if installed else root/"easter-egg"
base=["qs","ipc","-p",str(config),"call","memory"]
for tool in ["wtype","grim","hyprctl","qs"]:
    if not shutil.which(tool): raise SystemExit(f"Required command: {tool}")
if subprocess.run(base+["status"],capture_output=True).returncode==0:
    raise SystemExit("Close this preview before running its keyboard test.")
def call(method,*args):
    return subprocess.run(base+[method]+list(map(str,args)),check=True,capture_output=True,text=True).stdout.strip()
def state(): return json.loads(call("status"))
def key(*keys):
    subprocess.run(["wtype"]+sum((["-k",item] for item in keys),[]),check=True)
def wait_for(predicate,label):
    for _ in range(30):
        if predicate(state()): return
        time.sleep(.03)
    raise AssertionError(label)
monitors=json.loads(subprocess.check_output(["hyprctl","-j","monitors"],text=True))
monitor=next(item["name"] for item in monitors if item["focused"])
output=root/"output"
output.mkdir(exist_ok=True)
with (output/"keyboard-qa.log").open("w") as log:
    command=[str(Path.home()/".local/bin/severance-memory")] if installed else ["qs","-n","-p",str(config)]
    process=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT)
    try:
        ready=False
        for _ in range(60):
            if process.poll() is not None: break
            if subprocess.run(base+["status"],capture_output=True).returncode==0:
                ready=True
                break
            time.sleep(.1)
        assert ready,(output/"keyboard-qa.log").read_text()
        time.sleep(.4)
        subprocess.run(["grim","-o",monitor,str(root/"preview.png")],check=True)
        key("Tab")
        key("2")
        wait_for(lambda s:s["chapter"]==1,"Chapter shortcut while a button has focus")
        held=subprocess.Popen(["wtype","-P","space","-s","800","-p","space"])
        time.sleep(.2)
        assert state()["reveal"]==.05,"Space must hold the inside view with a focused button"
        held.wait(timeout=3)
        wait_for(lambda s:s["reveal"]==.5,"Space release must restore the seam without activating a button")
        for chapter in range(3):
            key(str(chapter+1))
            wait_for(lambda s:s["chapter"]==chapter,"Chapter selection")
            key(*(["Left"]*9))
            key("e")
            wait_for(lambda s:s["count"]==chapter*2+1,"Recover inside echo")
            key(*(["Right"]*17))
            key("e")
            wait_for(lambda s:s["count"]==chapter*2+2,"Recover outside echo")
        key("i")
        wait_for(lambda s:s["integrated"],"Keyboard-only reading must reach the ending")
        time.sleep(.3)
        subprocess.run(["grim","-o",monitor,str(root/"preview-ending.png")],check=True)
        key("Escape")
        process.wait(timeout=5)
        assert process.returncode==0
    finally:
        if process.poll() is None:
            subprocess.run(base+["close"],capture_output=True)
            try: process.wait(timeout=3)
            except subprocess.TimeoutExpired: process.terminate(); process.wait(timeout=3)
    problems=[line for line in (output/"keyboard-qa.log").read_text().splitlines() if ("WARN" in line or "ERROR:" in line) and "qt.qpa.services: Failed to register with host portal" not in line]
    assert not problems,"\n".join(problems)
print("PASS: installed launcher, focused-button shortcuts, Space hold/release, keyboard-only reading, ending, Escape and previews")
