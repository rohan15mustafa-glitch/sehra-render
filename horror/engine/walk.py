"""TAANG: koolha-ghutna-takhna. Har frame nayi banti hai (gol saya, shikan, siyah lakeer), is liye koi jor ya tooti line nahi."""
import cv2, numpy as np
from core import *
T1, T2, Q = 194, 190, 2                       # raan, pindli, 2x bara bana kar chhota
def leg(shape, hip, ak, cloth, hem, w=(58, 52, 43, 36, 34, 34), ink=10):
    CH, CW = shape[:2]; d = ak-hip; L = np.hypot(*d); k = min(L, T1+T2-1.5); a = np.arccos(np.clip((T1*T1+k*k-T2*T2)/(2*T1*k), -1, 1))*.82; b = np.arctan2(d[0], d[1])+a
    kn = hip+T1*f32([np.sin(b), np.cos(b)]); u = (ak-kn)/np.hypot(*(ak-kn)); end = ak-u*8
    c = curve([hip, hip+(kn-hip)*.5, hip+(kn-hip)*.86+(end-hip)*.02, kn+(end-kn)*.14, kn+(end-kn)*.55, end], 12); n = len(c); s = np.linspace(0, 1, n)
    tn = np.gradient(c, axis=0); tn /= np.linalg.norm(tn, axis=1)[:, None]; nr = np.stack([tn[:, 1], -tn[:, 0]], 1)
    ww = np.interp(s, [0, .3, .55, .8, .97, 1], w); F, B = c+nr*ww[:, None], c-nr*ww[:, None]; ply = np.vstack([F, B[::-1]])
    x0, y0 = np.maximum(np.floor(ply.min(0)).astype(int)-12, 0); x1, y1 = np.ceil(ply.max(0)).astype(int)+12; x1, y1 = min(x1, CW), min(y1, CH); off = f32([x0, y0]); sh = ((y1-y0)*Q, (x1-x0)*Q)
    I = lambda p: [np.int32((f32(p)-off)*Q*16)]; al = np.zeros(sh, np.uint8); cv2.fillPoly(al, I(ply), 255, cv2.LINE_AA, 4); o = np.empty((*sh, 3), f32); o[:] = f32(cloth)
    def tint(p, k, soft=2):
        m = np.zeros(sh, np.uint8); cv2.fillPoly(m, I(p), 255, cv2.LINE_AA, 4); m = cv2.GaussianBlur(m, (0, 0), soft); o[:] *= 1-(1-f32(k))*(m[..., None]/f32(255))
    band = lambda i: np.vstack([c-nr*(ww*i)[:, None], (c-nr*(ww*1.2)[:, None])[::-1]])
    tint(band(.28), (.80, .83, .86)); tint(band(.72), (.86, .88, .90), 4); tint(f32([[x0, y0], [x1, y0], [x1, hem], [x0, hem]]), (.72, .74, .78), 12)
    def ln(p, t): m = np.zeros(sh, np.uint8); cv2.polylines(m, I(p), False, 255, t, cv2.LINE_AA, 4); m = m[..., None]/f32(255); o[:] = o*(1-m)+INK*m; return m[..., 0]
    i = int(n*.56)
    if L < T1+T2-12:                          # ghutna mure to peeche shikan
        for j, r in ((0, .9), (3, .6)): ln([B[i+j], B[i+j]*(1-.25*r)+c[i+j]*.25*r+[0, 3], B[i+j]*(1-.6*r)+c[i+j]*.6*r+[0, -2]], 4)
    j = int(n*.90); ln([F[j], c[j]+tn[j]*5, B[j]], 4); p, q = int(n*.68), int(n*.77); ln([c[p]+nr[p]*8, c[q]+nr[q]*12], 3)
    e = ln(np.vstack([F, (F[-1:]+B[-1:])/2+tn[-1]*5, B[::-1]]), ink); al = np.maximum(al/f32(255), e); o = np.dstack([o*al[..., None], al])
    r = np.zeros((CH, CW, 4), f32); r[y0:y1, x0:x1] = cv2.resize(o, (x1-x0, y1-y0), interpolation=cv2.INTER_AREA); return r
def hip_y(base, ph, reach):
    """koolha: qadam ke beech oopar, qadam khule to neeche. reach = [(faasla x, takhna y)] sirf zameen wale paon"""
    h = base+9*np.cos(4*np.pi*(ph-.03))
    for dx, ay in reach: h = max(h, ay-np.sqrt(max((T1+T2-3)**2-dx*dx, 1)))
    return h
