#!/usr/bin/env python3
"""Kino-Look v2 for Parkschloss: exposure, filmic S-curve, split toning per world, halation, bloom, fine grain.
Usage: kino.py still <clip> <sec> <world> <out.png>   (prints nothing, writes a before|after png)
Import LOOKCHAIN(world) for the render."""
import sys, os, subprocess
FF = os.path.expanduser("~/.local/bin/ffmpeg")

# per world: exposure lift (gamma-like curve), shadow tint, highlight tint, saturation
W = {
 #            lift  shadow rgb          highlight rgb        sat
 "aussen": (0.00, (-0.02, 0.00, 0.05), (0.02, 0.01, -0.02), 0.75),
 "haus":   (0.10, (-0.02, 0.01, 0.04), (0.06, 0.02, -0.05), 1.05),
 "warm":   (0.15, (0.03, -0.01, -0.02), (0.07, 0.02, -0.07), 1.12),
 "nacht":  (0.17, (0.00, -0.02, 0.06), (0.05, 0.00, -0.03), 1.00),
 "treppe": (0.10, (0.01, -0.01, 0.03), (0.07, 0.02, -0.06), 1.10),
}
def LOOKCHAIN(world, label, w=1920, h=1080, grain=True):
    lift, sh, hi, sat = W[world]
    a = 0.06 + lift * 0.6; b = 0.30 + lift; c = 0.62 + lift * 0.6
    # filmic: soft toe (blacks sit at ~2.5 %, faded film base), punchy mids, long shoulder
    tone = f"curves=all='0/0.025 0.05/{0.05+lift*0.4:.3f} 0.18/{b:.3f} 0.45/{c:.3f} 0.75/0.86 1/0.97'"
    split = (f"colorbalance=rs={sh[0]}:gs={sh[1]}:bs={sh[2]}:rm={(sh[0]+hi[0])/3:.3f}:gm={(sh[1]+hi[1])/3:.3f}:bm={(sh[2]+hi[2])/3:.3f}"
             f":rh={hi[0]}:gh={hi[1]}:bh={hi[2]}")
    # halation: the brightest parts glow red-orange like on film; bloom: a soft wide glow
    return (f"format=gbrp16le,{tone},{split},hue=s={sat},format=gbrp,split=3[{label}a][{label}b][{label}c];"
            f"[{label}b]curves=all='0/0 0.72/0 1/1',scale={w//4}:{h//4},gblur=sigma=6,scale={w}:{h},colorchannelmixer=rr=1:gg=0.38:bb=0.16[{label}h];"
            f"[{label}c]curves=all='0/0 0.55/0 1/0.8',scale={w//8}:{h//8},gblur=sigma=10,scale={w}:{h}[{label}g];"
            f"[{label}a][{label}h]blend=all_mode=screen:all_opacity=0.55[{label}x];[{label}x][{label}g]blend=all_mode=screen:all_opacity=0.25,"
            f"vignette=PI/4.2" + (",noise=c0s=5:c1s=3:c2s=3:allf=t" if grain else ""))

if __name__ == "__main__" and sys.argv[1] == "still":
    clip, sec, world, out = sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]
    fc = (f"[0:v]scale=1600:900:flags=lanczos,split[v][n];[n]hqdn3d=4:3:5:5,{LOOKCHAIN(world,'k',1600,900)}[g];"
          f"[v]format=gbrp[vv];[vv][g]hstack,scale=2400:-2")
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-ss", sec, "-i", clip, "-frames:v", "1",
                    "-filter_complex", fc, out], check=True)
