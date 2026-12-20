"""BHOOT KA RENGNA: panja aage paksh kar zameen mein gaarta hai, phir jism jhatke se khinchta hai. Be-tarteeb waqt = khauf.
kirdar/<naam>.png + <naam>_reng.json (kandha, kohni, panja, tukre)"""
import json, os, cv2, numpy as np
from core import *
HERE = os.path.dirname(os.path.abspath(__file__))
class Reng:
    def __init__(s, naam):
        c = s.c = json.load(open(f'{HERE}/kirdar/{naam}_reng.json', encoding='utf-8')); S = cv2.imread(f"{HERE}/kirdar/{naam}.png", -1).astype(f32); S[..., 3] /= 255; z = s.z = S.shape[1]/1344; P = s.pad = int(150*z); g = lambda p: f32(p)*z
        bo = S.copy(); s.A = {}; skin = [165, 172, 178]
        for k, a in c['arms'].items():
            q = {}
            for part in ('up', 'fore'): t = S.copy(); t[..., 3] *= mask(S.shape, g(a[part]), .7); q[part] = t
            for p in a['joint']: paint(q['up'], g(p), skin, .7)
            if 'cap' in a: line(q['up'], g(a['cap']), int(5*z))
            bo[..., 3] *= 1-mask(S.shape, g(a['cut']), .7); s.A[k] = (q, *[g(a[n])+P for n in ('sh', 'el', 'ha')])
        for f in c['fill']: paint(bo, g(f['poly']), f['col'], .7); line(bo, g(f['edge']), int(5*z)); [line(bo, curve(g(q)), int(2*z), (18, 14, 40)) for q in f.get('folds', [])]
        sv = S.copy(); sv[..., 3] *= mask(S.shape, g(c['sleeve']), .8)
        can = lambda a: (lambda o: (o[..., :3].__imul__(o[..., 3:]), o)[1])(cv2.copyMakeBorder(a, P, P, P, P, cv2.BORDER_CONSTANT)); s.body = can(bo); s.slv = can(sv); s.A = {k: (can(v[0]['up']), can(v[0]['fore']), *v[1:]) for k, v in s.A.items()}; s.GY = c['ground']*z+P; s.CX = c['cx']*z+P; s.h = c['h']*z
    def x(s, t, per=.95, S=112):
        """jism kitna aage (native px): panja lagne ke baad jhatka"""
        i = np.floor(t/per); u = t/per-i; return S*(i+.85*float(ss(.42, .78, u))+.15*u)
    def draw(s, t, per=.95, S=112):
        z = s.z; bx = s.x(t, per, S); u = t/per-np.floor(t/per); j = 2*np.sin(t*37)*(1 if np.sin(t*2.3) > .6 else .15); pit = 2.6*np.sin(2*np.pi*(u-.3))+j; out = np.zeros_like(s.body); H, W = out.shape[:2]; pv = f32([s.CX, s.GY]); up = f32([0, -9*z*np.sin(np.pi*np.clip((u-.4)/.45, 0, 1))]); R = lambda p: pv+rot(p-pv, pit)+up; ft = []
        for k, ph in (('f', 0), ('n', 1)):
            U, Fo, SH, EL, HA = s.A[k]; i = np.floor((t/per-ph)/2)*2+ph; v = t/per-i; g = float(ss(0, .40, v)); xh = lambda q: s.x((q+1)*per, per, S)-S*.35
            X = xh(i-2)+(xh(i)-xh(i-2))*g-bx; lift = 62*np.sin(np.pi*np.clip(v/.40, 0, 1)); ha = HA+f32([X, -lift])*z; sh = R(SH); L1, L2 = np.hypot(*(EL-SH)), np.hypot(*(HA-EL)); d = ha-sh; D = float(np.clip(np.hypot(*d), abs(L1-L2)+3, L1+L2-3)); d = d/np.hypot(*d); a = (L1*L1+D*D-L2*L2)/(2*D); b = np.sqrt(max(L1*L1-a*a, 0)); el = sh+d*a+f32([-d[1], d[0]])*b; ang = lambda q: np.degrees(np.arctan2(q[0], q[1]))
            A1 = ang(el-sh)-ang(EL-SH); A2 = ang(ha-el)-ang(HA-EL); arm = over(turn(Fo, EL, A2, el), turn(U, SH, A1, sh)); ft.append((ha[0], s.GY-(26*z if k == 'f' else 0), lift*z))
            if k == 'f': out = over(out, shade(arm, (.74, .72, .72)))
            else: near = arm
        b = turn(s.body, pv, pit, pv+up); out = over(out, near) if 0 else over(over(out, near), b) if s.c.get('body_top') else over(over(over(out, b), near), turn(s.slv, pv, pit, pv+up)); return out, ft
