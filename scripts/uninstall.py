from pathlib import Path
import datetime
import os
import shutil
import subprocess
import sys
from wallpaper_motion import remove_motion
config=Path(os.environ.get("XDG_CONFIG_HOME",Path.home()/".config"))
state=Path(os.environ.get("XDG_STATE_HOME",Path.home()/".local/state"))
current=state/"omarchy/current/theme.name"
if current.exists() and current.read_text().strip()=="severance-the-other-side":
    sys.exit("Switch to another theme with omarchy theme set <name>, then uninstall.")
remove_motion(config,state)
hypr=config/"hypr/hyprland.lua"
start="-- BEGIN severance-the-other-side"
end="-- END severance-the-other-side"
text=hypr.read_text()
if (start in text)!=(end in text): sys.exit("Incomplete integration block; inspect hyprland.lua first.")
stamp=datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
backup=state/"omarchy/severance/removed"/stamp
backup.mkdir(parents=True)
shutil.copy2(hypr,backup/"hyprland.lua")
if start in text:
    before,rest=text.split(start,1)
    _,after=rest.split(end,1)
    hypr.write_text(before.rstrip()+"\n"+after.lstrip("\n"))
for path in [config/"hypr/severance.lua",Path.home()/".local/bin/severance-memory",config/"omarchy/themes/severance-the-other-side"]:
    if path.exists(): shutil.move(str(path),str(backup/path.name))
subprocess.run(["hyprctl","reload"],check=True)
subprocess.run(["hyprctl","configerrors"],check=True)
print(f"Removed project files into {backup}. Prior installation backups remain in {state/'omarchy/severance/backups'}")
