"""Theme-scoped extension of a user-owned Omarchy background clone.

The host retains its image/video loading, IPC, lifecycle and other theme effects.
Every edit is recorded so uninstall can reverse it without replacing the plugin.
"""
from pathlib import Path
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess

MARKER = "// BEGIN severance-memory-cut"

def patch_text(source):
    if MARKER in source:
        raise ValueError("Severance motion is already installed")
    changes=[]
    text=source
    def replace(old,new):
        nonlocal text
        if text.count(old)!=1:
            raise ValueError("Unsupported background renderer; expected one anchor: "+old[:90])
        text=text.replace(old,new,1)
        changes.append({"old":old,"new":new})
    replace('  property bool suspended: false', """  property bool suspended: false
  // BEGIN severance-memory-cut
  property bool severanceThemeActive: false
  property bool severanceTransition: false
  property int severanceCount: 0
  FileView {
    path: root.stateHome + "/omarchy/current/theme.name"
    blockLoading: true
    watchChanges: true
    printErrors: false
    onLoaded: root.severanceThemeActive = String(text() || "").trim() === "severance-the-other-side"
    onFileChanged: reload()
    onLoadFailed: root.severanceThemeActive = false
  }
  // END severance-memory-cut""")
    replace('    revealAnimation.stop()', '    revealAnimation.stop()\n    severanceTransition = severanceThemeActive')
    replace('    oldBackground = fromPath || displayedBackground','    if (severanceTransition) severanceCount += 1\n    oldBackground = fromPath || displayedBackground')
    replace('  function startReveal(panel) {\n    if (!incomingBackground) return', """  function startReveal(panel) {
    if (!incomingBackground) return
    if (root.severanceTransition) {
      // One reveal clock; no screen begins before all decoded frames are ready.
      for (var output of backgrounds.instances)
        if (!output.severanceIncomingReady) return
      for (var output of backgrounds.instances) output.maskReady = true
    }""")
    match=re.search(r'(  NumberAnimation \{\n    id: revealAnimation.*?\n    duration: )([^\n]+)',text,re.S)
    if not match: raise ValueError("Reveal animation duration was not found")
    replace(match.group(1)+match.group(2),match.group(1)+'root.severanceTransition ? Style.duration(280) : ('+match.group(2)+')')
    replace('      property bool maskReady: false','      property bool maskReady: false\n      readonly property bool severanceIncomingReady: incomingFrame.status === Image.Ready')
    replace('        id: oldFrame\n        anchors.fill: parent', """        id: oldFrame
        anchors.fill: parent
        // Brief plate misregistration, then the old self falls away.
        scale: root.severanceTransition ? 1 + 0.012*root.revealProgress : 1
        opacity: root.severanceTransition ? 1 - 0.85*root.revealProgress : 1""")
    frame_start=text.index('id: incomingFrame')
    frame_end=text.index('readonly property string framePath',frame_start)
    frame=text[frame_start:frame_end]
    match=re.search(r'(?m)^([ ]*)scale: ([^\n]+)$',frame)
    if match:
        replace(match.group(0),match.group(1)+'scale: root.severanceTransition ? 1 + 0.018*(1-root.revealProgress) : ('+match.group(2)+')')
    else:
        match=re.search(r'(?m)^([ ]*)anchors.fill: parent$',frame)
        if not match: raise ValueError('Incoming image anchors were not found')
        prefix=text[:frame_start]
        # Include the incomingFrame id so this anchor cannot match another image.
        old=frame[:match.end()]
        replace(old,old+'\n'+match.group(1)+'scale: root.severanceTransition ? 1 + 0.018*(1-root.revealProgress) : 1')
    replace('        readonly property real slant: -0.18', """        SeverancePanels {
          anchors.fill: parent
          progress: root.revealProgress
          maskOnly: true
          visible: root.severanceTransition
        }
        readonly property real slant: -0.18""")
    replace('        Shape {\n          anchors.fill: parent','        Shape {\n          anchors.fill: parent\n          visible: !root.severanceTransition')
    replace('      Connections {\n        target: root\n        function onIncomingBackgroundChanged()', """      SeverancePanels {
        anchors.fill: parent
        progress: root.revealProgress
        maskOnly: false
        visible: root.severanceTransition && incomingLayer.visible && root.revealProgress > 0 && root.revealProgress < 1
      }
      Connections {
        target: root
        function onIncomingBackgroundChanged()""")
    replace('    target: "background"', """    target: "background"
    function severanceStatus(): string {
      var outputs = []
      for (var output of backgrounds.instances)
        outputs.push({name: output.modelData.name, ready: output.backgroundReady,
          incomingReady: output.severanceIncomingReady, participating: output.maskReady,
          visible: output.visible})
      return JSON.stringify({enabled: root.severanceThemeActive, style: "severance-memory-cut",
        durationMs: Style.duration(280), progress: root.revealProgress,
        running: revealAnimation.running, count: root.severanceCount,
        current: root.currentBackground, displayed: root.displayedBackground,
        incoming: root.incomingBackground, monitors: outputs})
    }""")
    return text,changes

def unpatch_text(text,changes):
    for change in reversed(changes):
        if text.count(change["new"])!=1:
            raise ValueError("Background code changed after installation; preserving it rather than overwriting edits")
        text=text.replace(change["new"],change["old"],1)
    return text

def find_clone(config):
    shell=config/"omarchy/shell.json"
    if not shell.exists(): return None
    settings=json.loads(shell.read_text())
    active={item["id"] for item in settings.get("plugins",[]) if isinstance(item,dict) and "id" in item}
    active-=set(settings.get("disabledPlugins",[]))
    candidates=[]
    for manifest in (config/"omarchy/plugins").glob("*/manifest.json"):
        data=json.loads(manifest.read_text())
        if data.get("omarchy",{}).get("clonedFrom")=="omarchy.background":
            if data.get("id") in active: return manifest.parent
            candidates.append((manifest.parent,data.get("id")))
    if len(candidates)==1:
        subprocess.run(["omarchy","plugin","enable",candidates[0][1]],check=True)
        return candidates[0][0]
    if candidates: raise ValueError("Multiple background clones exist; enable the intended clone first")
    subprocess.run(["omarchy","plugin","clone","omarchy.background"],check=True)
    return find_clone(config)

def refresh_shell(activate):
    if not activate: return
    try:
        ping=subprocess.run(["omarchy-shell","shell","ping"],capture_output=True,timeout=3)
    except (FileNotFoundError,subprocess.TimeoutExpired): return
    if ping.returncode!=0:
        print("Wallpaper code will load on the next shell start")
        return
    # Hot reload can retain compiled components. A restart loads the new code.
    env=dict(os.environ)
    runtime=Path(env.get("XDG_RUNTIME_DIR",f"/run/user/{os.getuid()}"))
    display=Path(env.get("WAYLAND_DISPLAY","")).name
    for lock in (runtime/"hypr").glob("*/hyprland.lock"):
        try: lines=lock.read_text().splitlines()
        except OSError: continue
        if len(lines)>1 and lines[1]==display:
            env["HYPRLAND_INSTANCE_SIGNATURE"]=lock.parent.name
            break
    subprocess.run(["omarchy","restart","shell"],check=True,env=env)

def install_motion(root,config,state,activate=True):
    shell=config/"omarchy/shell.json"
    if not shell.exists():
        print("No shell.json; wallpaper extension was not installed")
        return
    stamp=datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    backup=state/"omarchy/severance/wallpaper-backups"/stamp
    backup.mkdir(parents=True)
    shutil.copy2(shell,backup/"shell.json")
    clone=find_clone(config)
    target=clone/"Background.qml"
    component=clone/"SeverancePanels.qml"
    record=state/"omarchy/severance/wallpaper-motion.json"
    source=target.read_text()
    changed=False
    if MARKER not in source:
        text,changes=patch_text(source)
        if component.exists() and component.read_bytes() != (root/"wallpaper/SeverancePanels.qml").read_bytes():
            raise ValueError("An unrelated SeverancePanels.qml already exists")
        shutil.copy2(target,backup/"Background.qml")
        payload={"target":str(target),"component":str(component),"changes":changes,"originalSha256":hashlib.sha256(source.encode()).hexdigest(),"backup":str(backup)}
        # Component goes first so a hot reload never sees an undefined QML type.
        shutil.copy2(root/"wallpaper/SeverancePanels.qml",component)
        record.write_text(json.dumps(payload,indent=2)+"\n")
        temporary=target.with_suffix(".qml.severance-stage")
        temporary.write_text(text)
        temporary.replace(target)
        changed=True
    else:
        if not record.exists() or json.loads(record.read_text())["target"]!=str(target):
            raise ValueError("Existing motion patch has no matching removal record")
        unpatch_text(source,json.loads(record.read_text())["changes"])
        if component.read_bytes() != (root/"wallpaper/SeverancePanels.qml").read_bytes():
            shutil.copy2(root/"wallpaper/SeverancePanels.qml",component)
            changed=True
    if changed: refresh_shell(activate)
    print(f"Wallpaper motion installed in {clone}; backup: {backup}")

def remove_motion(config,state,activate=True):
    record=state/"omarchy/severance/wallpaper-motion.json"
    if not record.exists(): return
    payload=json.loads(record.read_text())
    target=Path(payload["target"])
    if not target.resolve().is_relative_to((config/"omarchy/plugins").resolve()):
        raise ValueError("Motion record does not refer to a user plugin")
    text=unpatch_text(target.read_text(),payload["changes"])
    backup=state/"omarchy/severance/wallpaper-backups"/datetime.datetime.now().strftime("removed-%Y%m%d-%H%M%S-%f")
    backup.mkdir(parents=True)
    shutil.copy2(target,backup/"Background.qml")
    target.write_text(text)
    # Keep the now-unused component until the host has reloaded the restored code.
    shutil.move(str(record),str(backup/"wallpaper-motion.json"))
    refresh_shell(activate)
    print(f"Removed Severance motion; original background clone restored, backup: {backup}")

if __name__=="__main__":
    root=Path(__file__).resolve().parents[1]
    config=Path(os.environ.get("XDG_CONFIG_HOME",Path.home()/".config"))
    state=Path(os.environ.get("XDG_STATE_HOME",Path.home()/".local/state"))
    install_motion(root,config,state)
