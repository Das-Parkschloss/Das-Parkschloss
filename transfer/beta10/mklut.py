#!/usr/bin/env python3
"""Writes /tmp/psg/dlogm_to_709.cube: DJI D-Log M -> linear (DJI white paper curve) -> filmic tone map -> Rec.709."""
import math
N = 33
def lin(x):
    return (x - 0.0929) / 6.025 if x <= 0.14 else (10 ** ((x - 0.584555) / 0.241514) - 0.0108) / 0.9892
A, B, C, D, E, F = 0.22, 0.30, 0.10, 0.20, 0.01, 0.30
f = lambda x: ((x * (A * x + C * B) + D * E) / (x * (A * x + B) + D * F)) - E / F
FW = f(8.0)
def tm(l):
    y = f(max(l, 0.0) * 1.6) / FW
    y = 4.5 * y if y < 0.018 else 1.099 * y ** 0.45 - 0.099
    return min(max(y, 0.0), 1.0)
with open('/tmp/psg/dlogm_to_709.cube', 'w') as fh:
    fh.write('TITLE "D-Log M to Rec709 filmic"\nLUT_3D_SIZE 33\n')
    for bi in range(N):
        for gi in range(N):
            for ri in range(N):
                r, g, b = (tm(lin(i / (N - 1))) for i in (ri, gi, bi))
                l = 0.2126 * r + 0.7152 * g + 0.0722 * b
                r, g, b = (min(max(l + (c - l) * 1.18, 0.0), 1.0) for c in (r, g, b))
                fh.write('%.6f %.6f %.6f\n' % (r, g, b))
print('ok')
