#!/usr/bin/env python3
"""Generate an exact-color editorial palette poster from the theme tokens."""
from pathlib import Path
from html import escape
import tomllib
r=Path(__file__).resolve().parents[1]
c=tomllib.loads((r/"colors.toml").read_text())
parts=['<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="800" viewBox="0 0 1440 800">',
'<defs><pattern id="dots" width="9" height="9" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="0.7" fill="#101719" opacity="0.2"/></pattern></defs>',
'<rect width="1440" height="800" fill="'+c['background']+'"/>']
def text(x,y,s,size=15,color=None,spacing=0):
    parts.append(f'<text x="{x}" y="{y}" fill="{color or c["foreground"]}" font-family="DejaVu Sans, sans-serif" font-size="{size}" letter-spacing="{spacing}">{escape(s)}</text>')
def tile(x,y,w,h,key,label,dark=False,texture=False):
    value=c[key]
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{value}"/>')
    if texture: parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#dots)"/>')
    ink=c['foreground'] if dark else c['background']
    text(x+24,y+36,label,12,ink,2)
    text(x+24,y+h-24,value.upper(),20,ink,1)
text(48,48,'S / 02     •     SEVERANCE: THE OTHER SIDE',12,c['accent'],2)
text(46,116,'A palette in two minds.',48)
text(49,151,'INK  /  PAPER  /  MEMORY  /  RUPTURE',12,c['dark_foreground'],2)
tile(48,193,344,310,'dark_background','01 / INK',True)
tile(404,193,494,310,'foreground','02 / PAPER',texture=True)
tile(910,193,282,310,'accent','03 / MEMORY',texture=True)
tile(1204,193,188,310,'red','04 / RUPTURE')
# Split registration plates connect the poster to the wallpaper motion.
parts.append(f'<path d="M48 420H392V431H48Z M404 420H898V429H404Z" fill="{c["selection"]}"/>')
text(48,545,'THE SUPPORTING CAST',11,c['dark_foreground'],2)
keys=[('lighter_background','SURFACE',True),('selection','SELECTION',True),('muted','MUTED',False),('green','GREEN',False),('yellow','YELLOW',False),('orange','ORANGE',False),('magenta','MAGENTA',False),('cyan','CYAN',False)]
for i,(key,label,dark) in enumerate(keys):
    x=48+i*170
    parts.append(f'<rect x="{x}" y="568" width="154" height="118" fill="{c[key]}"/>')
    ink=c['foreground'] if dark else c['background']
    text(x+13,598,label,10,ink,1)
    text(x+13,661,c[key].upper(),15,ink)
parts.append(f'<path d="M48 731H1392" stroke="{c["muted"]}" stroke-opacity=".4"/>')
text(48,765,'EXACT TOKENS FROM COLORS.TOML',10,c['dark_foreground'],1.5)
text(1000,765,'TWO SELVES. ONE COLOR STORY.',10,c['accent'],1.5)
parts.append('</svg>')
(r/'docs').mkdir(exist_ok=True)
(r/'docs/theme-palette.svg').write_text('\n'.join(parts)+'\n')
print('Generated docs/theme-palette.svg from colors.toml')
