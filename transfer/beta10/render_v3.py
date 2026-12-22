#!/usr/bin/env python3
"""Beta 10: renders the 4 chapter masters from Marko's Osmo clips with the kino v3 look (1600x900, 24 fps).
Runs on Marko's Mac. Only reads the originals, writes to OUT."""
import subprocess, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kino2 import LOOK
SRC = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else "~/PROGRAMS/parkschloss/footage/2026-12-22_rundgang/originals")
OUT = os.path.expanduser(sys.argv[2] if len(sys.argv) > 2 else "~/PROGRAMS/parkschloss/footage/2026-12-22_rundgang/masters_v3")
FF = os.path.expanduser("~/.local/bin/ffmpeg")
CLIP = {}
for f in os.listdir(SRC):
    for k in ("65", "66", "67", "68"):
        if f.endswith(f"_05{k}_D.MP4"): CLIP[k] = f
W, H = 1600, 900
# (clip, start s, duration s, look). No people: 0565 ~1:50 garden window and 0567 0:14-0:28 bar are left out.
EDL = {
 "haus":   [("65", 2.0, 12.0, "aussen"), ("65", 30.0, 9.0, "haus"), ("65", 72.0, 8.0, "haus")],
 "waerme": [("65", 140.0, 7.0, "warm"), ("65", 167.0, 8.0, "warm"), ("65", 176.0, 7.0, "warm"), ("65", 186.0, 6.5, "warm"),
            ("65", 200.0, 6.5, "warm"), ("65", 209.0, 8.0, "warm"), ("66", 0.5, 8.0, "warm")],
 "nacht":  [("67", 0.5, 6.5, "nacht"), ("65", 42.0, 13.0, "nacht"), ("67", 50.0, 5.0, "nacht"), ("67", 56.0, 7.0, "nacht")],
 "treppe": [("68", 2.0, 8.0, "treppe"), ("68", 18.0, 14.0, "treppe"), ("68", 46.0, 9.0, "treppe"), ("68", 142.0, 13.0, "treppe"),
            ("68", 164.0, 9.0, "treppe"), ("68", 196.0, 8.0, "treppe")],
}
XF = 0.8
os.makedirs(OUT, exist_ok=True)
only = sys.argv[3].split(",") if len(sys.argv) > 3 else list(EDL)
for name in only:
    shots = EDL[name]
    cmd = [FF, "-hide_banner", "-loglevel", "error", "-y"]
    for c, ss, d, _ in shots:
        cmd += ["-hwaccel", "videotoolbox", "-ss", str(ss), "-t", str(d), "-i", os.path.join(SRC, CLIP[c])]
    fc = []
    for i, (_, _, d, look) in enumerate(shots):
        fc.append(f"[{i}:v]fps=24,scale={W}:{H}:flags=lanczos,hqdn3d=4:3:5:5,{LOOK(look, f'k{i}', W, H)},format=yuv420p,setpts=PTS-STARTPTS,fps=24,settb=1/24,setsar=1[v{i}]")
    last = "v0"; t = shots[0][2]
    for i in range(1, len(shots)):
        off = t - XF
        fc.append(f"[{last}][v{i}]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{i}]")
        last = f"x{i}"; t = off + shots[i][2]
    cmd += ["-filter_complex", ";".join(fc), "-map", f"[{last}]", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p", "-movflags", "+faststart", os.path.join(OUT, f"{name}_master.mp4")]
    print("render", name, f"{t:.1f}s", flush=True)
    subprocess.run(cmd, check=True)
print("FERTIG", flush=True)
