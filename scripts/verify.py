#!/usr/bin/env python3
"""Check the theme and exercise installation against an isolated temporary home."""
from pathlib import Path
import os
import re
import shutil
import subprocess
import tempfile
import tomllib

root=Path(__file__).resolve().parents[1]
colors=tomllib.loads((root/"colors.toml").read_text())
tomllib.loads((root/"shell.toml").read_text())
for key,value in colors.items():
    if key not in {"mode","hyprland_active_border","hyprland_inactive_border"}:
        assert re.fullmatch(r"#[0-9a-fA-F]{6}",value),key

def luminance(hexcode):
    values=[int(hexcode[i:i+2],16)/255 for i in (1,3,5)]
    linear=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in values]
    return sum(a*b for a,b in zip(linear,[.2126,.7152,.0722]))

def contrast(a,b):
    hi,lo=sorted([luminance(a),luminance(b)],reverse=True)
    return (hi+.05)/(lo+.05)

for key in ["foreground","accent","dark_foreground","red","green","yellow"]:
    ratio=contrast(colors[key],colors["background"])
    assert ratio>=4.5,(key,ratio)
    print(f"{key}: {ratio:.2f}:1 contrast")
rgb=tuple(map(int,(root/"chromium.theme").read_text().strip().split(",")))
assert len(rgb)==3 and all(0<=value<=255 for value in rgb)
assert "#%02x%02x%02x" % rgb == colors["background"]
for name in ["hyprland.lua","integration/severance.lua"]:
    subprocess.run(["luac","-p",str(root/name)],check=True)
subprocess.run(["bash","-n",str(root/"install.sh"),str(root/"uninstall.sh"),str(root/"scripts/severance-memory")],check=True)
linter=Path("/usr/lib/qt6/bin/qmllint")
if linter.exists():
    subprocess.run([str(linter),"-I","/usr/lib/qt6/qml",str(root/"easter-egg/shell.qml")],check=True)
with tempfile.TemporaryDirectory(prefix="severance-verify-") as temporary:
    home=Path(temporary)
    config=home/".config"
    state=home/".local/state"
    hypr=config/"hypr/hyprland.lua"
    hypr.parent.mkdir(parents=True)
    original='-- Keep this personal configuration.\nhl.config({general={layout="scrolling"}})\n'
    hypr.write_text(original)
    current=state/"omarchy/current/theme.name"
    current.parent.mkdir(parents=True)
    current.write_text("issue-zero\n")
    old=config/"omarchy/themes/severance-the-other-side"
    old.mkdir(parents=True)
    (old/"personal-note.txt").write_text("preserve me")
    bins=home/"bin"
    bins.mkdir()
    stub=bins/"hyprctl"
    stub.write_text('#!/bin/sh\nexit 0\n')
    stub.chmod(0o755)
    env={**os.environ,"HOME":str(home),"XDG_CONFIG_HOME":str(config),"XDG_STATE_HOME":str(state),"PATH":str(bins)+os.pathsep+os.environ["PATH"]}
    for _ in range(2):
        subprocess.run(["python3",str(root/"scripts/install.py")],env=env,check=True,stdout=subprocess.DEVNULL)
    assert hypr.read_text().count("-- BEGIN severance-the-other-side")==1
    assert original in hypr.read_text()
    backups=list((state/"omarchy/severance/backups").iterdir())
    assert len(backups)==2
    assert any((p/"theme/personal-note.txt").read_text()=="preserve me" for p in backups)
    subprocess.run(["python3",str(root/"scripts/uninstall.py")],env=env,check=True,stdout=subprocess.DEVNULL)
    assert hypr.read_text()==original
    assert not (config/"hypr/severance.lua").exists()
    assert not old.exists()
    assert len(list((state/"omarchy/severance/removed").iterdir()))==1
print("PASS: palette contrast, syntax, backup, reinstall idempotency, and uninstall preservation")
