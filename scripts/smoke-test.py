#!/usr/bin/env python3
"""Live Quickshell integration check; never targets the main desktop shell."""
from pathlib import Path
import json
import os
import subprocess
import time

root=Path(__file__).resolve().parents[1]
config=root/"easter-egg"
base=["qs","ipc","-p",str(config),"call","memory"]
def call(method,*arguments,check=True):
    result=subprocess.run(base+[method]+list(map(str,arguments)),capture_output=True,text=True,check=check)
    return result.stdout.strip()
def state(): return json.loads(call("status"))
existing=subprocess.run(base+["status"],capture_output=True)
if existing.returncode==0: raise SystemExit("Close the project preview before running this test.")
out=root/"output"
out.mkdir(exist_ok=True)
with (out/"quickshell-smoke.log").open("w") as log:
    process=subprocess.Popen(["qs","-n","-p",str(config)],env={**os.environ,"SEVERANCE_REDUCED_MOTION":"1"},stdout=log,stderr=subprocess.STDOUT)
    try:
        ready=False
        for _ in range(60):
            if process.poll() is not None: break
            result=subprocess.run(base+["status"],capture_output=True,text=True)
            if result.returncode==0:
                ready=True
                break
            time.sleep(.1)
        assert ready,(out/"quickshell-smoke.log").read_text()
        assert state()["count"]==0 and state()["reducedMotion"]
        call("collect",0); call("collect",1); call("collect",-1); call("collect",5)
        call("integrate")
        assert state()["count"]==0 and not state()["integrated"],"Collection and ending must be gated"
        call("chapter",7)
        assert state()["chapter"]==0
        for chapter in range(3):
            call("chapter",chapter)
            assert state()["chapter"]==chapter and state()["seam"]==.5
            call("seam",-2)
            assert state()["seam"]==.04
            call("collect",1)
            assert state()["count"]==chapter*2
            call("collect",0); call("collect",0)
            assert state()["count"]==chapter*2+1,"Collecting twice must be idempotent"
            call("seam",2)
            assert state()["seam"]==.96
            call("collect",1)
            assert state()["count"]==chapter*2+2
        assert state()["fragments"]==63
        call("integrate")
        assert state()["integrated"]
        call("chapter",0)
        assert state()["chapter"]==2,"Ending must retain its completed state"
        call("reset")
        assert state()["count"]==0 and not state()["integrated"] and state()["chapter"]==0
        call("close")
        process.wait(timeout=5)
        assert process.returncode==0
    finally:
        if process.poll() is None:
            subprocess.run(base+["close"],capture_output=True)
            try: process.wait(timeout=3)
            except subprocess.TimeoutExpired: process.terminate(); process.wait(timeout=3)
    text=(out/"quickshell-smoke.log").read_text()
    problems=[line for line in text.splitlines() if ("ERROR:" in line or "WARN" in line) and "qt.qpa.services: Failed to register with host portal" not in line]
    assert not problems,"\n".join(problems)
print("PASS: live launch, reduced motion, collection gating, six echoes, ending, reset and clean exit")
