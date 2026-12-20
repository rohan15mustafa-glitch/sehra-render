"""MANZAR: engine ko shots.py wali video se jorta hai. anim.py ka s() yahin se poochta hai; jawab None ho to purani tasveer lagti hai.
Khud badalta hai: <naam>_walk/_run/_right/_left -> asli chaal; <naam>_back/_front + m=walk -> peeth/saamne wali chaal; m_walk -> rengna.
Khaas amal shots.py mein: dict(do='piyo', act=3.) ya dict(do=[('walk', x1), ('khara', 1), ('uthao', 3), ('piyo', 3)]) (x manzar ke px)."""
import os, re, cv2, numpy as np
import steps, act, light, visual, foot
from core import *
HERE = os.path.dirname(os.path.abspath(__file__)); _K = {}; LIP = None; WHO = {}; SPR = None; SAAMNE = set(); MUR = (.34, .13, .13)      # saamne thehra, tircha, side: phir chale
has = lambda f: os.path.exists(f'{HERE}/kirdar/{f}.json')
def get(kind, n, v=None):
    k = (kind, n, v)
    if k not in _K:
        if kind == 'side': from kirdar import Kirdar; _K[k] = Kirdar(n)
        elif kind == 'fb': from front import Front; _K[k] = Front(n, v)
        else: from rengna import Reng; _K[k] = Reng(n)
    return _K[k]
def lagao(f, o, M, gy, h, ft, flip, al=1., dim=1., sil=False):
    """parat ko screen par: roshni background se, paon ka saya, zameen ka saya, kinare. M = canvas->screen"""
    H, W = f.shape[:2]; s = abs(M[0, 0]); o_ = cv2.GaussianBlur(o, (0, 0), .45/max(s, .2)) if s < .7 else o; L = cv2.warpAffine(o_, M, (W, H), flags=cv2.INTER_LINEAR); x = M[0, 2]+M[0, 0]*(sum(p[0] for p in ft)/len(ft))
    pr = light.probe(np.clip(f, 0, 255).astype(np.uint8)); env = light.read(pr, float(np.clip(x, 0, W-1)), float(np.clip(gy, h*.3, H+h*.4)), h); L = np.where(L[..., 3:] > 0, L*f32([.03, .03, .03, 1]), L) if sil else light.match(L, env); L[..., :3] *= dim; L *= al
    f = f.astype(f32).copy(); visual.cast(f, L[..., 3], min(gy, H-1), env[2], .34*al) if gy < H-2 else None; visual.feet(f, [(M[0, 0]*a+M[0, 2], M[1, 1]*b+M[1, 2]-2, u*s) for a, b, u in ft], h) if gy < H+40 else None; L = visual.wrap(f, L) if not sil else L; return L[..., :3]+f*(1-L[..., 3:])
def murna(who, d):
    """saamne -> tircha -> side: kis drawing par hain (None = mur chuka)"""
    a, b, c = MUR; return 'front' if d < a else 'q' if d < a+b else None
def kirdar(f, n, x, y, h, o, d, L, t, S, r, Q):
    """f = screen, x/y/h = manzar px (adad ya (shuru, aakhir)), S = manzar->screen, r = manzar px ka screen naap"""
    m = re.match(r'(.+)_(walk|run|right|left|back|front)$', n); mode = o.get('m', 'idle'); al, sil = o.get('al', 1.), o.get('l') == 'sil'; al = Q(al, np.clip(d/L, 0, 1))
    if o.get('engine') is False or o.get('l') in ('ghost', 'old') or d < o.get('at', 0) or d > o.get('till', 1e9): return None
    if n == 'm_walk' and has('m_walk_reng') and not isinstance(y, tuple) and mode != 'float' and 'rot' not in o and o.get('reng'):
        K = get('reng', n); hh = Q(h, 0)*r; s = hh/K.h; per = .95; D = K.x(L, per)-K.x(0, per); X0 = x[0] if isinstance(x, tuple) else x-D*K.z*s/r/2; fl = o.get('fl', isinstance(x, tuple) and x[1] < x[0]); g = -1 if fl else 1; c, ft = K.draw(d, per); X, Y = S(X0+g*(K.x(d, per)-K.x(0, per))*K.z*s/r, y); return lagao(f, c, f32([[g*s, 0, X-g*s*K.CX], [0, s, Y-s*K.GY]]), Y, hh, ft, fl, al)
    if not m: return None
    who, po = m.groups(); e_ = np.clip(d/L, 0, 1)
    if po in ('back', 'front'):
        if not has(who+'_fb'): return None
        K = get('fb', who, po); mv = mode == 'walk' and isinstance(h, tuple)
        if mv: P = lambda e: (Q(x, e), Q(y, e), Q(h, e)); c, (wx, wy, wh), ft = K.draw(P, d, L)
        elif any(isinstance(v, tuple) for v in (x, y, h)) or mode not in ('idle', 'still'): return None
        else: (c, ft), wx, wy, wh = K.khara(t if mode == 'idle' else 0., len(who)), x, y, h
        s = wh*r/K.h; X, Y = S(wx, wy); return lagao(f, c, f32([[s, 0, X-s*K.CX], [0, s, Y-s*K.GY]]), Y, wh*r, ft, False, al, sil=sil)
    if not has(who) or isinstance(y, tuple) or isinstance(h, tuple): return None
    K = get('side', who); k = h/K.h; x0, x1 = x if isinstance(x, tuple) else (x, x); fl = o.get('fl', False) if x0 == x1 else x1 < x0; fl = (not fl) if po == 'left' and x0 == x1 else fl; g = -1 if fl else 1; u = lambda X: g*(X-x0)/k; old = who == 'ustad'
    do = o.get('do')
    if isinstance(do, str): a = act.ACT[do]
    if do:
        key = (who, round(x0), str(do))
        if key not in _K: _K[key] = act.Kahani(0., [(q[0], u(q[1]), *q[2:]) if q[0] in steps.STY else q for q in do] if not isinstance(do, str) else [('khara', o.get('wait', .25)), (do, o.get('act', 3.)), ('khara', 99.)])
        q = _K[key](d)
    elif x0 == x1:
        if po in ('walk', 'run'): return None
        q = steps.stand(0., t, 1. if mode == 'shake' else 0.)
    else:
        mur = SPR is not None and o.get('muro', who in SAAMNE and L > 2.4) and mode != 'run' and po != 'run'; T0 = sum(MUR)
        if mur and murna(who, d):
            p = SPR(f'{who}_{murna(who, d)}', fl); s = h*r/p.shape[0]; X, Y = S(x0, y); hh, ww = p.shape[:2]; return lagao(f, p, f32([[s, 0, X-s*ww/2], [0, s, Y-s*hh]]), Y, h*r, [(ww*.36, hh-4., 0.), (ww*.64, hh-4., 0.)], fl, al, sil=sil)
        key = ('pl', who, round(x0), round(x1), round(L, 2), po, mode, mur)
        if mur and key not in _K: _K[key] = steps.Plan(0., 1.22*u(x1), T0, T0+1.22*(L-T0), 'old' if old else 'walk')
        if key not in _K: D = u(x1); st = 'run' if po == 'run' or mode == 'run' else 'old' if old else 'sneak' if o.get('sneak') else 'walk'; _K[key] = steps.Plan(-.22*D, 1.22*D, -.22*L, 1.22*L, st)      # shot ke bahar se chalta aaye, bahar tak jaye
        q = _K[key](d)
    tk = ('X', 0.) if LIP is None or who not in WHO or o.get('talk') is False else (lambda z: (z[0], z[1]))(LIP.at(t, WHO[who])); c, ft = K.draw(q, t, 1. if mode == 'shake' else o.get('fear', 0.), len(who), tk, o.get('look', 0.)); X, Y = S(x0+g*q['x']*k, y); s = k*r
    return lagao(f, c, f32([[g*s, 0, X-g*s*K.HX], [0, s, Y-s*K.GY]]), Y, h*r, ft, fl, al, sil=sil)
