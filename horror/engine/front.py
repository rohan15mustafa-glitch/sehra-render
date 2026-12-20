"""SAAMNE aur PEETH wali chaal: kirdar kamre/gali mein aata ya jata hai. Paon zameen ke nuqte par jama, qareeb wala bara, uthta paon mura hua.
kirdar/<naam>_front.png, <naam>_back.png + <naam>_fb.json"""
import json, os, cv2, numpy as np
import body
from core import *
HERE = os.path.dirname(os.path.abspath(__file__)); OX, OY, CW, CH = 180, 60, 700, 1160
class Front:
    def __init__(s, naam, view):
        C = json.load(open(f'{HERE}/kirdar/{naam}_fb.json', encoding='utf-8')); c = s.c = C[view]; s.view = view; S = cv2.imread(f'{HERE}/kirdar/{naam}_{view}.png', -1).astype(f32); S[..., 3] /= 255; O = f32([OX, OY])
        b = c['cloth']; s.cloth = np.median(S[b[1]:b[3], b[0]:b[2], :3].reshape(-1, 3), 0); bo = S.copy(); bo[..., 3] *= mask(S.shape, [[0, 0], [S.shape[1], 0], [S.shape[1], c['hem'][-1][1]]]+c['hem'][::-1]+[[0, c['hem'][0][1]]], .6); line(bo, c['hem'], 5); s.body = s.can(body.volume(bo)); s.ft = []
        for p in c['feet']: f = S.copy(); f[..., 3] *= mask(S.shape, p); s.ft.append(s.can(f))
        s.hip = [f32(p)+O for p in c['hips']]; s.ank = [f32(p)+O for p in c['ankles']]; s.GY, s.CX, s.h, s.hemy = c['ground']+OY, c['cx']+OX, c['ground']-c['top'], min(p[1] for p in c['hem'])+OY
    def can(s, a): o = np.zeros((CH, CW, 4), f32); h, w = a.shape[:2]; o[OY:OY+h, OX:OX+w] = a[:CH-OY]; o[..., :3] *= o[..., 3:]; return o
    def leg(s, out, hip, ak, r, lift, side):
        kn = (hip+ak)/2+f32([side*5*lift, 26*lift-6]); c = curve([hip, hip+(kn-hip)*.6, kn, kn+(ak-kn)*.55, ak], 10); sp = np.linspace(0, 1, len(c)); w = np.interp(sp, [0, .5, 1], [40, 37+4*lift, 33])*(1+(r-1)*sp); L, R = c-np.stack([w, w*0], 1), c+np.stack([w, w*0], 1); P = np.vstack([L, R[::-1]]); a = np.zeros_like(out)
        paint(a, P, s.cloth, .5); dk = lambda q, k, b: a.__setitem__((Ellipsis, slice(0, 3)), a[..., :3]*(1-(1-k)*mask(a.shape, q, b)[..., None])); inn = R if side < 0 else L; dk(np.vstack([inn, (c+(inn-c)*.45)[::-1]]), .80, 2); dk([[0, 0], [CW, 0], [CW, s.hemy+26], [0, s.hemy+26]], .78, 10)
        if lift > .1: i = len(c)//2; dk(np.vstack([L[i:], R[i:][::-1]]), 1-.22*lift, 5); line(a, [L[i]*.7+R[i]*.3+[0, 8], c[i]+[0, 14], L[i]*.3+R[i]*.7+[0, 8]], 4)
        j = int(len(c)*.88); line(a, [L[j], c[j]+[0, 5], R[j]], 4); line(a, np.vstack([L, [c[-1]+[0, 6]], R[::-1]]), 8); a[..., :3] *= a[..., 3:]; return over(out, a)
    def khara(s, t, seed=0):
        import eyes, thehrao
        if not hasattr(s, 'base'):
            s.base = np.zeros((CH, CW, 4), f32)
            for i in (0, 1): f = s.ft[i]; g = lambda o: s.leg(o, s.hip[i], s.ank[i]+f32([0, 4]), 1., 0., -1 if i == 0 else 1); s.base = over(g(s.base), f) if s.view == 'front' else g(over(s.base, f))
        b = s.body.copy(); l = eyes.lid(t, seed)
        for x0, y0, x1, y1 in s.c.get('eyes', []) if l > .5 else []: k = [x0+OX, y0+OY, x1+OX, y1+OY]; paint(b, [(k[0], k[1]), (k[2], k[1]), (k[2], k[3]), (k[0], k[3])], s.c['skin'], 1.5); line(b, [(k[0]+2, k[3]-9), ((k[0]+k[2])/2, k[3]-5), (k[2]-2, k[3]-9)], 4)
        M = f32([[1, 0, 0], [0, 1, thehrao.saans(t)]]); return over(s.base, cv2.warpAffine(b, M, (CW, CH))), [(a[0], s.GY, 0.) for a in s.ank]
    def draw(s, P, t, L, n=None):
        """P(e) -> (x, y, h) screen/duniya mein, e = 0..1 safar. -> parat, jagah (x, y, h), paon"""
        n = n or max(2, int(round(L/.56))); per = L/n; e = t/L; x, y, h = P(e); k = h/s.h; F = []
        for i in (0, 1):
            q = t/per-i; j = np.floor(q/2)*2; u = q-j; e0, e1 = (j+i+.5)/n, (j+i+2.5)/n       # u 0..1.25 zameen par, 1.25..2 hawa mein
            g = float(ss(1.22, 2., u)); ef = e0+(e1-e0)*g; up = np.sin(np.pi*np.clip((u-1.22)/.78, 0, 1))**1.2; X, Y, H_ = P(ef); r = H_/h; F.append((f32([(X-x)/k+s.CX+(s.ank[i][0]-s.CX)*r, (Y-y)/k+s.GY+(s.ank[i][1]-s.GY)*r-46*up]), r, up))
        sw = np.sin(np.pi*t/per); bob = -5*np.cos(2*np.pi*t/per); out = np.zeros((CH, CW, 4), f32)
        for i in sorted((0, 1), key=lambda i: F[i][1]):
            a, r, up = F[i]; M = f32([[r, 0, a[0]-r*s.ank[i][0]], [0, r*(1-.12*up), a[1]-r*(1-.12*up)*s.ank[i][1]]]); f = cv2.warpAffine(s.ft[i], M, (CW, CH), flags=cv2.INTER_LINEAR); sd = 1 if r >= 1 else .86; hp = s.hip[i]+f32([4*sw, bob]); g = lambda o: s.leg(o, hp, a+f32([0, 4]), r, up, -1 if i == 0 else 1)
            out = over(g(out), shade(f, sd)) if s.view == 'front' else g(over(out, shade(f, sd)))
        Y, X = np.mgrid[0:CH, 0:CW].astype(f32); q = ss(s.GY-440, s.hemy, Y); b = cv2.remap(s.body, (X-q*7*np.sin(np.pi*t/per-.7)).astype(f32), Y, cv2.INTER_LINEAR); out = over(out, turn(b, f32([s.CX, s.hemy-120]), 1.5*sw, f32([s.CX+5*sw, s.hemy-120+bob])))
        return out, (x, y, h), [(a[0], s.GY+(P(0)[1]*0)+(a[1]+46*u-s.ank[i][1]), 46*u) for i, (a, r, u) in enumerate(F)]
