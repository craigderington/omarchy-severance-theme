"""Install only project-owned files; preserve an existing theme and config first."""
from pathlib import Path
import datetime
import os
import shutil
import subprocess
import sys
from wallpaper_motion import install_motion

root = Path(__file__).resolve().parents[1]
config = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
state = Path(os.environ.get("XDG_STATE_HOME", Path.home() / ".local/state"))
slug = "severance-the-other-side"
destination = config / "omarchy/themes" / slug
hyprland = config / "hypr/hyprland.lua"
module = config / "hypr/severance.lua"
launcher = Path.home() / ".local/bin/severance-memory"
backup = state / "omarchy/severance/backups" / datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
if not hyprland.is_file():
    sys.exit("This build requires an Omarchy installation using hyprland.lua.")
content = hyprland.read_text()
start = "-- BEGIN severance-the-other-side"
end = "-- END severance-the-other-side"
if (start in content) != (end in content):
    sys.exit("Incomplete Severance integration block; inspect hyprland.lua before installing.")
backup.mkdir(parents=True)
for path, name in [(destination,"theme"),(hyprland,"hyprland.lua"),(module,"severance.lua"),(launcher,"severance-memory")]:
    if path.exists():
        if path.is_dir(): shutil.copytree(path, backup / name)
        else: shutil.copy2(path, backup / name)
previous = state / "omarchy/current/theme.name"
if previous.exists(): shutil.copy2(previous, backup / "previous-theme")
# Copy release inputs only. No tools, tests, .git or backup directories in theme staging.
destination.mkdir(parents=True, exist_ok=True)
for name in ["colors.toml","hyprland.lua","shell.toml","icons.theme","chromium.theme","keyboard.rgb"]:
    shutil.copy2(root / name, destination / name)
for name in ["backgrounds","easter-egg"]:
    shutil.copytree(root / name, destination / name, dirs_exist_ok=True)
shutil.copy2(root / "integration/severance.lua", module)
launcher.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(root / "scripts/severance-memory", launcher)
launcher.chmod(0o755)
if start not in content:
    with hyprland.open("a") as output:
        output.write('\n'+start+'\nrequire("hypr.severance")\n'+end+'\n')
print(f"Installed: {destination}\nBackup: {backup}", flush=True)
install_motion(root,config,state)
if "--activate" in sys.argv:
    subprocess.run(["omarchy","theme","set",slug], check=True)
subprocess.run(["hyprctl","reload"], check=True)
subprocess.run(["hyprctl","configerrors"], check=True)
print("Open the memory seam: Super + Ctrl + Alt + S, or severance-memory")
