"""Buniyadi auzaar: tukra kaatna, poora ghumana, parat jorna. Sab parat premultiplied BGRA float (0..255, alpha 0..1)."""
import cv2, numpy as np
ss = lambda a, b, x: (lambda q: q*q*(3-2*q))(np.clip((x-a)/(b-a), 0, 1))
f32 = np.float32; INK = f32([14, 14, 16])
def over(b, t): return t+b*(1-t[..., 3:])
def mask(shape, p, soft=.8):
    m = np.zeros(shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(f32(p)*16)], 255, cv2.LINE_AA, 4)
    return cv2.GaussianBlur(m, (0, 0), soft).astype(f32)/255 if soft else m.astype(f32)/255
def line(a, pts, w=5, col=INK):
    m = np.zeros(a.shape[:2], np.uint8); cv2.polylines(m, [np.int32(f32(pts)*16)], False, 255, w, cv2.LINE_AA, 4); m = m[..., None]/f32(255)
    a[..., :3] = a[..., :3]*(1-m)+f32(col)*m; a[..., 3:] = np.maximum(a[..., 3:], m)
def paint(a, poly, col, soft=.8, k=1.):
    m = mask(a.shape, poly, soft)[..., None]*k; a[..., :3] = a[..., :3]*(1-m)+f32(col)*m; a[..., 3:] = np.maximum(a[..., 3:], m)
def curve(p, n=12):
    p = f32(p); p = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); o = []
    for i in range(1, len(p)-2):
        for t in np.linspace(0, 1, n, endpoint=False): o.append(.5*(2*p[i]+(p[i+1]-p[i-1])*t+(2*p[i-1]-5*p[i]+4*p[i+1]-p[i+2])*t*t+(3*p[i]-p[i-1]-3*p[i+1]+p[i+2])*t**3))
    return f32(o+[p[-2]])
def rot(v, deg): a = np.deg2rad(deg); return f32([v[0]*np.cos(a)+v[1]*np.sin(a), -v[0]*np.sin(a)+v[1]*np.cos(a)])
def turn(img, piv, deg, to):
    """poora tukra ghumao (+ = aage). Kabhi khencho mat"""
    M = cv2.getRotationMatrix2D(tuple(map(float, piv)), float(deg), 1); M[:, 2] += f32(to)-piv
    return cv2.warpAffine(img, M, (img.shape[1], img.shape[0]), flags=cv2.INTER_LINEAR)
def shade(r, k): r = r.copy(); r[..., :3] *= f32(k); return r
