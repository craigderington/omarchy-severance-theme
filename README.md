# Severance: The Other Side

A complete Omarchy theme about the person on either side of a divided life.
Ink, paper, impossible architecture, a cold blue memory, and a red seam.

## Theme colors

![Theme color collage](docs/theme-palette.svg)

## Wallpapers

| The Other Side | The Crossing |
| --- | --- |
| [![The Other Side](backgrounds/01-the-other-side.png)](backgrounds/01-the-other-side.png) | [![The Crossing](backgrounds/02-the-crossing.png)](backgrounds/02-the-crossing.png) |
| **The Unremembered Room** | **The Threshold** |
| [![The Unremembered Room](backgrounds/03-the-unremembered-room.png)](backgrounds/03-the-unremembered-room.png) | [![The Threshold](backgrounds/04-the-threshold.png)](backgrounds/04-the-threshold.png) |
| **The Handoff** | |
| [![The Handoff](backgrounds/05-the-handoff.png)](backgrounds/05-the-handoff.png) | |

Cycle all five with `omarchy theme bg next`. The Unremembered Room and
The Threshold are ultrawide. The Handoff follows the innie/outtie change in
the elevator: one person, two lives, separated by a red memory seam.

## Share image

[![Five wallpapers and the memory-seam Easter egg](docs/twitter-collage.png)](docs/twitter-collage.png)

Download [the Twitter collage](docs/twitter-collage.png) to share the full set
and a glimpse of the interactive Easter egg.

## The memory seam

![Interactive memory seam](preview.png)

This is an unofficial psychological study of Severance, with original art and
writing. The visual subject is identity, grief, consent, and the feeling that
something human survives the partition. It avoids corporate branding and
specific plot reveals.

## Install

Install the theme directly from GitHub:

```sh
omarchy theme install https://github.com/craigderington/omarchy-severance-theme
```

This installs the palette and wallpapers. For the full transitions and easter
egg, use the local installer below.

Requires current Omarchy with Lua Hyprland config, Quickshell 0.3+, Python 3,
and Qt Quick Controls (included with Omarchy's shell).

```sh
./install.sh --activate
```

Use `./install.sh` to install without switching themes. Existing theme files,
launcher, Hyprland config, integration module, and previous theme name are
backed up under `~/.local/state/omarchy/severance/backups/<timestamp>/` before
changes. Reinstalling updates project files without duplicating the integration.
No system files or packaged shell plugins are modified. The wallpaper extension
patches the active user-owned background clone, or creates one with
`omarchy plugin clone omarchy.background`. Its original code and shell settings
are backed up under `~/.local/state/omarchy/severance/wallpaper-backups/`.
Uninstall reverses only the recorded edits and preserves the background clone.
The installer restarts a running shell when the background code changes, so
cached QML components cannot leave the previous effect active.

The repository is also a conventional Omarchy theme. `colors.toml` supplies the
full app palette; Omarchy generates Alacritty, Foot, Kitty, Ghostty, btop,
Neovim, Helix, VS Code, browser, and other supported app configs. `shell.toml`
themes the bar, menus, notifications, launcher, controls, and lock screen.
The installer adds a theme-scoped Lua module to preserve the intended motion
and comic gutters after personal look-and-feel settings load. It preserves
layout, monitor configuration, fonts, and existing keybindings.

Installing through `omarchy theme install <repo-url>` provides the palette and
wallpaper, but Omarchy strips executable theme Lua from cloned repositories.
Use the local installer for the full transitions and easter egg.

## Find the seam

Press **Super + Ctrl + Alt + S**, or run `severance-memory`.
Pressing the shortcut again closes it. It appears on the focused monitor and
exits fully when dismissed; no idle background process or network access.

Explore three chapters: **The Divide**, **The Bleed**, and **The Choice**.
Drag the red seam or its slider far enough to either side to expose each echo.
Recover both echoes in each chapter to unlock **Reintegrate**. Progress stays
in memory for the current reading only.

| Key | Action |
| --- | --- |
| Left / Right | Move the seam |
| Space (hold) | Look inside; release returns to the seam |
| E | Recover the exposed echo |
| 1 / 2 / 3 | Change chapter |
| I | Reintegrate after six echoes |
| M | Toggle reduced motion |
| Tab / Shift+Tab | Navigate buttons |
| Enter | Activate focused button |
| Escape | Close immediately |

The easter egg uses original Canvas architecture, paired narrative fragments,
static halftone, and a movable wipe. It does not use actual memories, read user
files, play audio, contact a service, or persist game progress. Original text
is thematic fiction, not extracted dialogue.

## Motion

Windows arrive and leave like elevator doors. Workspaces cut vertically.
Short fades create an afterimage; focused windows wear a paper-to-blue edge.
Wallpaper changes open in three staggered graphic-novel strips, with a faint
afterimage and red/blue registration edges. All outputs wait for decoded images
before the shared 280ms reveal begins. The effect runs only for this theme.
No looping border animation, wobble, or continuous wallpaper redraw.
Omarchy's animation toggle remains authoritative. The easter egg reads it on
launch; `M` can reduce motion further. Set `SEVERANCE_REDUCED_MOTION=1` to force
zero-duration transitions in the easter egg.

## Preview and verification

```sh
./scripts/severance-memory --source
python3 scripts/verify.py
./scripts/smoke-test.sh
python3 scripts/keyboard-test.py
python3 scripts/test-wallpaper-motion.py
python3 scripts/test-wallpaper-live.py
```

The smoke test needs the live Wayland session. It opens the project overlay,
checks collection gating, all six echoes, reintegration, reset, and closure
through Quickshell IPC, then exits. It never kills the main Omarchy shell.
The optional keyboard test requires `wtype` and `grim`; it verifies a complete
reading with real key events, including Space with a focused button, and saves
the previews. Pass `--installed` to check the installed launcher.
The wallpaper tests cover reversible integration, synchronized rendering across
all outputs, rapid selections, and the final image handoff. The live check
restores the original wallpaper afterward.

## Remove

Switch to another theme first, then run `./uninstall.sh`. Project-owned files
are moved to `~/.local/state/omarchy/severance/removed/`; only the marked
integration block is removed from `hyprland.lua`. Earlier settings remain in
the installation backups. The original desktop can be recovered by selecting
the theme named in a backup's `previous-theme` file.

## Art and attribution

The wallpapers are original AI-generated art produced with the built-in imagegen
tool. The final prompts and output details are in `art-direction.txt`.
No screenshots or sound assets were extracted from the television series.
Code and original writing: MIT; see LICENSE for the fan-project notice.

