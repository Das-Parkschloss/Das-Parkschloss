#!/usr/bin/env python3
"""Beta 9: renders the 4 chapter masters from Marko's Osmo clips (graded, 1920x1080, 24 fps).
Runs on Marko's Mac. Only reads the originals, writes to OUT."""
import subprocess, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kino import LOOKCHAIN
SRC = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else "~/PROGRAMS/parkschloss/footage/2026-12-22_rundgang/originals")
OUT = os.path.expanduser(sys.argv[2] if len(sys.argv) > 2 else "~/PROGRAMS/parkschloss/footage/2026-12-22_rundgang/masters")
FF = os.path.expanduser("~/.local/bin/ffmpeg")
CLIP = {"65": "DJI_20261222115050_0565_D.MP4", "66": None, "67": "DJI_20261222115547_0567_D.MP4", "68": None}
for k in ("66", "68"):
    for f in os.listdir(SRC):
        if f.endswith(f"_05{k}_D.MP4"): CLIP[k] = f

C = lambda r, g, b: f"curves=r='{r}':g='{g}':b='{b}'"
LOOK = {
 "aussen": C("0/0.01 0.1/0.09 0.3/0.3 0.6/0.6 1/0.93", "0/0.015 0.1/0.1 0.3/0.31 0.6/0.61 1/0.94", "0/0.03 0.1/0.14 0.3/0.37 0.6/0.67 1/0.96") + ",hue=s=0.8",
 "haus":   C("0/0.005 0.06/0.1 0.25/0.42 0.55/0.74 1/0.97", "0/0.005 0.06/0.095 0.25/0.4 0.55/0.72 1/0.96", "0/0.012 0.06/0.105 0.25/0.38 0.55/0.67 1/0.92") + ",hue=s=1.05",
 "warm":   C("0/0.01 0.06/0.11 0.25/0.44 0.55/0.76 1/0.97", "0/0.005 0.06/0.085 0.25/0.38 0.55/0.69 1/0.94", "0/0.0 0.06/0.07 0.25/0.31 0.55/0.6 1/0.88") + ",hue=s=1.1",
 "nacht":  C("0/0 0.06/0.075 0.25/0.36 0.55/0.69 1/0.96", "0/0 0.06/0.065 0.25/0.33 0.55/0.66 1/0.95", "0/0.01 0.06/0.09 0.25/0.39 0.55/0.72 1/0.97") + ",hue=s=0.92",
 "treppe": C("0/0.005 0.06/0.1 0.25/0.43 0.55/0.75 1/0.97", "0/0.003 0.06/0.085 0.25/0.38 0.55/0.7 1/0.95", "0/0.008 0.06/0.085 0.25/0.35 0.55/0.64 1/0.9") + ",hue=s=1.08",
}
# (clip, start s, duration s, look). XF = crossfade length between shots.
EDL = {
 "haus":   [("65", 3.0, 11.0, "aussen"), ("65", 22.0, 8.0, "aussen"), ("65", 72.5, 6.5, "haus")],
 "waerme": [("65", 167.5, 4.5, "warm"), ("65", 186.0, 4.5, "warm"), ("65", 209.5, 6.0, "warm"), ("66", 1.0, 4.5, "warm")],
 "nacht":  [("67", 3.5, 10.0, "nacht"), ("65", 45.0, 6.5, "nacht"), ("67", 55.5, 7.0, "nacht")],
 "treppe": [("68", 2.0, 7.0, "treppe"), ("68", 22.5, 7.5, "treppe"), ("68", 144.0, 8.0, "treppe")],
}
XF = 0.6
os.makedirs(OUT, exist_ok=True)
only = sys.argv[3].split(",") if len(sys.argv) > 3 else list(EDL)
for name in only:
    shots = EDL[name]
    cmd = [FF, "-hide_banner", "-loglevel", "error", "-y"]
    for c, ss, d, _ in shots:
        cmd += ["-hwaccel", "videotoolbox", "-ss", str(ss), "-t", str(d), "-i", os.path.join(SRC, CLIP[c])]
    fc, t = [], 0.0
    for i, (_, _, d, look) in enumerate(shots):
        fc.append(f"[{i}:v]fps=24,scale=1920:1080:flags=lanczos,hqdn3d=4:3:5:5,{LOOKCHAIN(look, f'k{i}', grain=False)},format=yuv420p,setpts=PTS-STARTPTS,fps=24,settb=1/24,setsar=1[v{i}]")
    last = "v0"; t = shots[0][2]
    for i in range(1, len(shots)):
        off = t - XF
        fc.append(f"[{last}][v{i}]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{i}]")
        last = f"x{i}"; t = off + shots[i][2]
    cmd += ["-filter_complex", ";".join(fc), "-map", f"[{last}]", "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", os.path.join(OUT, f"{name}_master.mp4")]
    print("render", name, f"{t:.1f}s", flush=True)
    subprocess.run(cmd, check=True)
print("FERTIG", flush=True)
