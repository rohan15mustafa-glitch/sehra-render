"""CHIPKA HUA NA LAGE: paon ka saya, zameen par jism ka saya, kinaron par background ki roshni, ek jaisi dhund aur daana."""
import cv2, numpy as np
from core import *
def feet(f, pts, h):
    """har paon ke neeche gehra saya: zameen par ho to tez, uthe to halka. pts = [(x, y, uthan px)]"""
    H, W = f.shape[:2]
    for x, y, up in pts:
        k = np.exp(-up/(h*.035)); rx, ry = h*(.085+.03*(1-k)), h*.017; x0, x1, y0, y1 = int(max(0, x-rx*3)), int(min(W, x+rx*3)), int(max(0, y-ry*4)), int(min(H, y+ry*4))
        if x1 <= x0 or y1 <= y0: continue
        Y, X = np.mgrid[y0:y1, x0:x1]; f[y0:y1, x0:x1] *= (1-(.22+.5*k)*np.exp(-((X-x)/rx)**2-((Y-y)/ry)**2))[..., None].astype(f32)
def cast(f, al, gy, s, k=.42, flat=.20):
    """jism ka lamba saya zameen par, roshni se ulti taraf. al = kirdar ka alpha screen par"""
    H, W = al.shape; a = float(np.clip(s*2, -2, 2)) if abs(s) > .12 else .6
    M = f32([[1, a, -a*gy], [0, -1/flat, gy+gy/flat]]); sh = cv2.warpAffine(al, M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP); sh[:int(gy)] = 0
    Y = np.arange(H, dtype=f32)[:, None]; a = cv2.GaussianBlur(sh, (0, 0), 5)*np.exp(-np.maximum(Y-gy, 0)/90); f *= (1-k*a)[..., None]
def wrap(f, ch, k=.35, r=9):
    """kinaron par peeche ki roshni ruk kar aaye"""
    al = ch[..., 3]; h, w = al.shape; bg = cv2.resize(cv2.GaussianBlur(cv2.resize(f, (w//4, h//4), interpolation=cv2.INTER_AREA), (0, 0), r/2), (w, h)); e = (1-cv2.GaussianBlur(al, (0, 0), r))*al
    o = ch.copy(); o[..., :3] += bg*e[..., None]*k; return o
_N = [np.random.default_rng(i).normal(0, 1, (540, 960)).astype(f32) for i in range(5)]
def finish(f, i, grain=2.6, vig=.42):
    """sab par ek hi daana, kinare andhere: kirdar aur background ek tasveer lagen"""
    H, W = f.shape[:2]; n = cv2.resize(_N[i % 5], (W, H)); Y, X = np.ogrid[-1:1:H*1j, -1:1:W*1j]; v = 1-vig*np.clip((X*X*.8+Y*Y*.7)-.25, 0, 1); return f*v[..., None].astype(f32)+n[..., None]*grain
