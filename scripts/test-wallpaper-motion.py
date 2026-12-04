#!/usr/bin/env python3
from pathlib import Path
import sys
sys.dont_write_bytecode=True
from wallpaper_motion import patch_text,unpatch_text,install_motion,remove_motion,MARKER
import json
import tempfile
sources=[Path("/usr/share/omarchy/shell/plugins/background/Background.qml"),Path.home()/".config/omarchy/plugins/cd.background/Background.qml"]
for path in sources:
    if not path.exists(): continue
    original=path.read_text()
    if MARKER in original: continue
    patched,changes=patch_text(original)
    assert unpatch_text(patched,changes)==original
    frame=patched.split("id: incomingFrame",1)[1].split("readonly property string framePath",1)[0]
    assert frame.count("scale:")==1,(path,frame)
    try: patch_text(patched)
    except ValueError: pass
    else: raise AssertionError("Repeated patch must be rejected")
    try: unpatch_text(patched.replace("Style.duration(280)","Style.duration(999)"),changes)
    except ValueError: pass
    else: raise AssertionError("Later user changes must not be overwritten")
    print(f"PASS: {path.name}, {len(changes)} reversible edits, unique image properties, preservation of later edits")
try: patch_text("Item {}")
except ValueError: pass
else: raise AssertionError("Unknown renderer must not be changed")

# Exercise actual file installation and removal with activation disabled.
with tempfile.TemporaryDirectory(prefix="severance-motion-") as temporary:
    config=Path(temporary)/"config"
    state=Path(temporary)/"state"
    plugin=config/"omarchy/plugins/test.background"
    plugin.mkdir(parents=True)
    (config/"omarchy/shell.json").write_text(json.dumps({"plugins":[{"id":"test.background"}]}))
    (plugin/"manifest.json").write_text(json.dumps({"id":"test.background","omarchy":{"clonedFrom":"omarchy.background"}}))
    original=Path("/usr/share/omarchy/shell/plugins/background/Background.qml").read_text()
    target=plugin/"Background.qml"
    target.write_text(original)
    root=Path(__file__).resolve().parents[1]
    install_motion(root,config,state,activate=False)
    install_motion(root,config,state,activate=False)
    assert target.read_text().count(MARKER)==1
    target.write_text(target.read_text()+"\n// Later personal setting.\n")
    remove_motion(config,state,activate=False)
    assert target.read_text()==original+"\n// Later personal setting.\n"
    assert not (state/"omarchy/severance/wallpaper-motion.json").exists()
print("PASS: real patch installation, idempotent update, backups, removal, and preservation of later personal edits")
