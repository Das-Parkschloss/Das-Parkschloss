#!/usr/bin/env python3
"""Kino-Look v3 (Beta 10): rich colour, deep blacks, mystical. Two inputs: 'normal' (the clip as recorded) or
'dlog' (the clip read as D-Log M through dlogm_to_709.cube first).
still mode: kino2.py still <clip> <sec> <world> <out.jpg>  -> original | normal+look | dlog+look"""
import sys, os, subprocess
FF = os.path.expanduser("~/.local/bin/ffmpeg")
CUBE = "/tmp/psg/dlogm_to_709.cube"
#            exposure  shadows(r,g,b)        highlights(r,g,b)     sat   red boost
W = {
 "aussen": (0.14, (-0.08, 0.00, 0.14), (0.16, 0.08, -0.06), 1.45),
 "haus":   (0.20, (-0.08, 0.02, 0.12), (0.15, 0.06, -0.08), 1.60),
 "warm":   (0.24, (0.03, -0.04, 0.06), (0.22, 0.08, -0.14), 1.70),
 "nacht":  (0.26, (-0.02, -0.06, 0.14), (0.16, 0.04, -0.06), 1.75),
 "treppe": (0.22, (-0.03, -0.05, 0.12), (0.22, 0.08, -0.12), 1.75),
}
def LOOK(world, label, w=1920, h=1080, src="normal"):
    e, sh, hi, sat = W[world]
    if src == "dlog":
        pre = f"format=rgb48le,lut3d=file={CUBE}:interp=tetrahedral,"
        e = e * 0.4; sat = 1.0 + (sat - 1.0) * 0.6
    else:
        pre = "format=gbrp16le,"
    m1, m2 = 0.22 + e, 0.55 + e * 0.6
    # true black, lifted mids (the footage is dark), firm S curve, soft top
    tone = f"curves=all='0/0 0.04/0.02 0.12/{0.10+e*0.5:.3f} 0.3/{m1+0.1:.3f} 0.55/{m2+0.12:.3f} 0.8/0.9 1/0.98'"
    split = (f"colorbalance=rs={sh[0]}:gs={sh[1]}:bs={sh[2]}:rm={(sh[0]+hi[0])/2:.3f}:gm={(sh[1]+hi[1])/2:.3f}:bm={(sh[2]+hi[2])/2:.3f}"
             f":rh={hi[0]}:gh={hi[1]}:bh={hi[2]}")
    return (f"{pre}{tone},{split},hue=s={sat:.2f},format=gbrp,split=3[{label}a][{label}b][{label}c];"
            f"[{label}b]curves=all='0/0 0.68/0 1/1',scale={w//4}:{h//4},gblur=sigma=7,scale={w}:{h},colorchannelmixer=rr=1:gg=0.42:bb=0.18[{label}h];"
            f"[{label}c]curves=all='0/0 0.5/0 1/0.9',scale={w//8}:{h//8},gblur=sigma=12,scale={w}:{h}[{label}g];"
            f"[{label}a][{label}h]blend=all_mode=screen:all_opacity=0.7[{label}x];[{label}x][{label}g]blend=all_mode=screen:all_opacity=0.32,"
            f"vignette=PI/3.8")

if __name__ == "__main__" and sys.argv[1] == "still":
    clip, sec, world, out = sys.argv[2:6]
    fc = (f"[0:v]scale=1280:720:flags=lanczos,hqdn3d=4:3:5:5,split=2[o][n];"
          f"[n]{LOOK(world,'n',1280,720,'normal')}[N];"
          f"[o]format=gbrp[O];[O][N]hstack=2,scale=2400:-2")
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-ss", sec, "-i", clip, "-frames:v", "1",
                    "-filter_complex", fc, "-q:v", "3", out], check=True)
