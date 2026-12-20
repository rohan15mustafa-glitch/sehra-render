"""CHEHRA saamne wala: aankhein khud banti hain, is liye putli kabhi nahi kat'ti aur darr mein aankhein jhatke se bahar aati hain.
Chehre ki drawing sheet se (neu, fear, yell..), us par: aankh ka daila, putli (hamesha andar), palak, khoon ki rag, paseena, maathe ka saya."""
import numpy as np, cv2
from core import *
#           daila w,h  putli  palak(0-1) sheet ka chehra
MOOD = dict(neu=(.80,.54,1.,.10), smi=(.80,.50,1.,.14), talk=(.80,.54,1.,.10), oo=(.84,.70,.95,0.), worry=(.84,.66,.92,.04), fear=(.98,.96,.74,0.), yell=(1.10,1.12,.80,0.), shock=(1.16,1.20,.50,0.), sus=(.84,.46,1.,.2), angry=(.84,.50,.86,.2), cry=(.86,.6,.95,.1), tired=(.8,.44,1.,.3))
def aankhein(o, E, mood='neu', look=(0., 0.), pop=1., lid=0., t=0., pupil=1., iris=(38, 62, 96), skin=None, glass=None):
    """o = sar ki seedha (na premultiplied) BGRA. E = dict(c=[(x,y),(x,y)], r=daile ka radius). look -1..1. pop = aankh kitni bahar"""
    w0, h0, p0, l0 = MOOD.get(mood, MOOD['neu']); l0 = max(l0, lid); r = E['r']; al0 = o[..., 3].copy()
    for j, (x, y) in enumerate(E['c']):
        rx, ry = r*w0*pop, r*h0*pop; e = lambda a, b, cx=x, cy=y: [(cx+a*np.cos(q), cy+b*np.sin(q)) for q in np.linspace(0, 2*np.pi, 40, endpoint=False)]
        if skin is not None: paint(o, e(r*1.14, r*max(.82, h0*1.04)), skin, 3)                # purani aankh saaf
        if lid > .85: line(o, [(x-rx, y+2), (x, y+ry*.28), (x+rx, y+2)], max(4, int(r*.16))); continue
        big = pop > 1.08
        if big: paint(o, e(rx*1.14, ry*1.14, x, y+r*.05), f32(skin if skin is not None else (110, 140, 190))*.62, 4, .8)      # daile ke gird gaddha
        ball = e(rx, ry) if h0 > .85 else [(x+rx*np.cos(q), y+ry*(np.sin(q) if np.sin(q) > 0 else np.sin(q)*1.12)*(1-.12*np.cos(q)**2)) for q in np.linspace(0, 2*np.pi, 40, endpoint=False)]
        M = mask(o.shape, ball, .8); c = o.copy(); paint(c, ball, (232, 240, 244), .5); Y, X = np.mgrid[0:o.shape[0], 0:o.shape[1]].astype(f32); c[..., :3] *= (1-.30*np.clip((np.hypot((X-x)/rx, (Y-y)/ry)-.55)/.5, 0, 1)*np.clip(.5-(Y-y)/ry*.6, 0, 1))[..., None]   # gol daila
        if big:
            for k in range(5): q = k*1.256+j*.7+.5; p = [(x+rx*u*np.cos(q+.12*np.sin(u*9+k)), y+ry*u*np.sin(q+.12*np.sin(u*9+k))) for u in (1., .84, .70, .60)]; line(c, p, 2, (96, 92, 200))
        ir = r*.46*p0*pupil*(pop**.35)                                                          # QANOON: putli ka markaz itna hi khiske ke poori putli dikhe
        mx, my = max(rx-ir*1.06, 0), max(ry-ir*.78, 0); n = max(np.hypot(*look), 1.); px, py = x+look[0]/n*mx, y+look[1]/n*my; jig = (r*.035*np.sin(t*57+j), r*.03*np.sin(t*71)) if big else (0, 0); px, py = px+jig[0], py+jig[1]
        paint(c, e(ir, ir, px, py), f32(iris)*.55, .5); paint(c, e(ir*.84, ir*.84, px, py), iris, .8); paint(c, e(ir*.52, ir*.52, px, py), (10, 8, 8), .5); paint(c, e(ir*.22, ir*.22, px-ir*.32, py-ir*.36), (250, 250, 250), .5)
        ly = y-ry*1.15+2*ry*l0
        if l0 > .02: paint(c, [(x-rx*1.3, y-ry*1.6), (x+rx*1.3, y-ry*1.6), (x+rx*1.3, ly+ry*.14), (x, ly-ry*.10), (x-rx*1.3, ly+ry*.14)], f32(skin if skin is not None else (110, 140, 190))*.88, .6)
        o[..., :3] = o[..., :3]*(1-M[..., None])+c[..., :3]*M[..., None]; k = int(len(ball)/2); th = max(4, int(r*.17)); line(o, ball[k:]+ball[:1], th); line(o, ball[:k+1], max(2, th-3 if not big else th-1))
        if glass: line(o, e(glass*1., glass*.94)+[(x+glass, y)], 5, (34, 52, 78))
    if glass: a, b = E['c']; line(o, [(a[0]+glass, a[1]), (b[0]-glass, b[1])], 5, (34, 52, 78))
    o[..., 3] = np.maximum(al0, o[..., 3]*(al0 > 0)); return o
def asar(o, E, k, t):
    """darr ka asar k 0..1: maathe par neela saya aur lakeerein, girta paseena"""
    if k < .05: return o
    (ax, ay), (bx, by) = E['c']; r = E['r']; cx = (ax+bx)/2; top = ay-r*2.5; Y = np.arange(o.shape[0], dtype=f32)[:, None]; m = np.clip(1-(Y-top)/(r*3.0), 0, 1)*(o[..., 3] > .5)*k*.38; o[..., :3] = o[..., :3]*(1-m[..., None])+o[..., :3]*f32([.92, .62, .52])*m[..., None]
    for s, d in ((-1, 0.), (1, .55)):
        u = (t*.55+d) % 1; x = cx+s*(abs(bx-ax)/2+r*1.45); y = ay-r*.9+r*3.2*u; q = r*.17; p = [(x, y-q*2.1), (x+q, y), (x+q*.7, y+q), (x, y+q*1.35), (x-q*.7, y+q), (x-q, y)]
        paint(o, p, (245, 225, 190), .5, k*(1-u**4)); line(o, p+[p[0]], 2, (120, 90, 60)) if k > .5 and u < .9 else None
    return o
def jhatka(d):
    """chaunkne ka waqt: d = jhatke se sec. -> (sheet chehra, pop, putli, palak, oopar px, darr)
    0-.08 aankh bhinchti hai, .08-.17 phat kar bahar (hadd se aage), phir kaanp kar ruk jati hai, phir dheere dheere 'fear'"""
    if d < 0: return None
    if d < .085: return 'worry', .86, 1., .95, -5., 0.
    if d < .17: u = float(ss(.085, .17, d)); return 'yell', .9+.56*u, 1-.42*u, 0., 16*u, u
    if d < 1.5: q = np.exp(-(d-.17)*7)*np.cos((d-.17)*30); return 'yell', 1.24+.24*q, .58+.06*q, 0., 5+10*q, 1.
    if d < 2.8: u = float(ss(1.5, 1.8, d)); return 'fear', 1.24-.12*u, .60+.14*u, 0., 5*(1-u), 1-.3*u
    return 'fear', 1.10, .78, 0., 0., .6
def dhoondo(o, cx, cy, r):
    """sheet ke chehre mein dono aankhon ke markaz khud dhoondo (safed daile). 'yell' chehre par chalao"""
    a = o[..., :3]; m = ((a.min(2) > 175) & (o[..., 3] > .9)).astype(np.uint8); m[:int(cy-r*1.6)] = 0; m[int(cy+r*1.6):] = 0; m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((int(r*.8),)*2, np.uint8)); n, _, st, ce = cv2.connectedComponentsWithStats(m); q = sorted(range(1, n), key=lambda i: -st[i, 4]); L = [i for i in q if ce[i][0] < cx][:1]+[i for i in q if ce[i][0] >= cx][:1]
    if len(L) < 2: return None
    return dict(c=[tuple(map(float, ce[i])) for i in L], r=float(np.mean([max(st[i, 2], st[i, 3]) for i in L])/2*1.08))
