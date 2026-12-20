"""KIRDAR (side): sari files ko jor kar ek zinda banda. Naya kirdar = kirdar/<naam>.png + <naam>.json (sirf nuqte), code nahi badalta."""
import json, os, cv2, numpy as np
import foot, walk, hands, eyes, mouth, body, props
from core import *
HERE = os.path.dirname(os.path.abspath(__file__)); OX, OY, CW, CH = 270, 150, 1000, 1240
class Kirdar:
    def __init__(s, naam, motai=None):
        c = s.c = json.load(open(f'{HERE}/kirdar/{naam}.json', encoding='utf-8')); s.naam = naam; S = cv2.imread(f"{HERE}/kirdar/{c['img']}", -1).astype(f32); S[..., 3] /= 255
        med = lambda b: np.median(S[b[1]:b[3], b[0]:b[2], :3].reshape(-1, 3), 0); s.skin, vest, s.cloth, kur = [med(c[k]) for k in ('skin', 'vest', 'cloth', 'kurta')]; m = lambda p, q=.8: mask(S.shape, p, q)
        O = f32([OX, OY]); s.SH, s.EL, s.AK, s.HA, s.NK = [f32(c[k])+O for k in ('shoulder', 'elbow', 'ankle', 'hand', 'neck')]; s.HX, s.HY, s.GY, s.HEM = c['hipx']+OX, c['hipy']+OY, c['ground']+OY, c['hem']+OY; s.h = c['ground']-20
        sl = S.copy(); sl[..., 3] *= m(c['sleeve']); fo = S.copy(); fo[..., 3] *= m(c['fore'], .5)
        for p in c['forefill']: paint(fo, p, s.skin)
        for p in c['forelines']: line(fo, p)
        ft = S.copy(); ft[..., 3] *= m(c['foot'])
        for p in c['footfill']: paint(ft, p, s.skin)
        bk = curve(c['back']); out = np.vstack([bk, c['hemback'], c['front']]); bo = S.copy(); al = m(out); bo[..., 3] *= al; paint(bo, np.vstack([bk, c['hole']]), vest); paint(bo, np.vstack([bk, c['shadow']]), vest*.76, 5, .9); paint(bo, c['kurtafix'], kur); bo[..., 3] = np.minimum(bo[..., 3], al)
        line(bo, bk, 6)
        if 'dupatta' in c: d = c['dupatta']; paint(bo, curve(d, 6), (205, 222, 232)); line(bo, curve(d+[d[0]], 6), 5)
        for p in c['lines']: line(bo, p)
        line(bo, c['hemback'][:4]); sl_ = [list(p) for p in c['slit']]; sl_[2][1] += 14; sl_[3][1] += 14; bo[..., 3] *= 1-m(sl_, .6); line(bo, c['hemback'][3:]); line(bo, c['hemfront']); line(bo, c['slit'][:3]); line(bo, [c['slit'][0], c['slit'][4], c['slit'][3]])
        bo = body.volume(bo); he = bo.copy(); q = m(c['head'], .6); he[..., 3] *= q; bo[..., 3] *= 1-q; nf = np.zeros_like(he); paint(nf, c['neckfill'], s.skin*.80); he[..., :3] = np.where(he[..., 3:] > .5, he[..., :3], nf[..., :3]); he[..., 3] = np.maximum(he[..., 3], nf[..., 3])
        s.rawhead = he; s.body = s.can(body.build(bo, c['hipx']+8, *c['chest'], motai or c['motai'])); s.sleeve, s.fore, s.ft = [s.can(body.volume(x, 9, .22)) for x in (sl, fo, ft)]; s._h = {}
        s.L1, s.L2 = np.hypot(*(s.EL-s.SH)), np.hypot(*(s.HA-s.EL)); ang = lambda v: float(np.degrees(np.arctan2(v[0], v[1]))); s.A1, s.A2 = ang(s.EL-s.SH), ang(s.HA-s.EL)
    def can(s, a): o = np.zeros((CH, CW, 4), f32); h, w = a.shape[:2]; o[OY:OY+h, OX:OX+w] = a[:CH-OY, :CW-OX]; o[..., :3] *= o[..., 3:]; return o
    def head(s, lid=0., talk=('X', 0.), look=0., fear=0.):
        k = (round(lid*4)/4, talk[0], round(talk[1]*6)/6, round(look*4)/4, round(fear*4)/4)
        if k not in s._h: a = s.rawhead.copy(); e = s.c['eye']; eyes.side(a, e, s.skin, k[0], *((0., 0.) if e.get('chashma') else (k[3], k[4]))); mouth.side(a, s.c['mouth'], s.skin, k[2], k[1]); s._h[k] = s.can(a)
        return s._h[k]
    def ik(s, sh, to):
        """haath ko nuqte tak: kandha aur kohni ke zaviye (kohni hamesha peeche/neeche)"""
        d = f32(to)-sh; L = float(np.clip(np.hypot(*d), abs(s.L1-s.L2)+2, s.L1+s.L2-2)); b = np.degrees(np.arctan2(d[0], d[1])); a = np.degrees(np.arccos((s.L1**2+L*L-s.L2**2)/(2*s.L1*L))); up = b-a; el = sh+s.L1*f32([np.sin(np.radians(up)), np.cos(np.radians(up))]); v = sh+d/np.hypot(*d)*L-el
        return up-s.A1, np.degrees(np.arctan2(v[0], v[1]))-s.A2-(up-s.A1)
    def draw(s, q, t=0., fear=0., seed=0, talk=('X', 0.), look=0., lid=None):
        """q = steps/act ki haalat. -> premultiplied parat, paon [(x, zameen y, uthan)] sprite canvas mein (koolha HX par)"""
        fear = max(fear, q.get('fear', 0.)); F = {}; need = -1e9
        for k, dx, gy in (('f', 7, -11), ('n', -5, 5)):
            x, y, th, up, on = q['feet'][k]; P = f32([s.HX+x, s.GY+gy+y]); F[k] = (P, th, s.HX+dx, s.GY+gy, up)
            if on and abs(th) < 30: need = max(need, P[1]-np.sqrt(max((walk.T1+walk.T2-3)**2-(x-dx)**2, 1)))
        H = max(s.HY+q['hy'], min(need, s.HY+q['hy']+60)); hip = f32([s.HX, H]); le = -q['lean']; jx, je = hands.tremble(t, fear); piv = f32([s.HX, s.HY]); R = lambda p: hip+rot(f32(p)-piv, -le*-1 if 0 else le)+f32([jx, 0])
        tw = 5*np.clip((F['n'][0][0]-F['f'][0][0])/236, -1, 1); out = np.zeros((CH, CW, 4), f32); c_arm = {}
        for k in 'fn':
            sh = R(s.SH+f32([s.c['farx'], 4] if k == 'f' else [0, 0]))+f32([tw if k == 'f' else -tw, 0]); a, e = q['a'+k]+le*-0., q['e'+k]+je; a = a-q['lean']*-.35 if 0 else a; tgt = q.get('h'+k); mh = q.get('mouthhand', 0) if k == 'n' else 0
            if tgt: A, E = s.ik(sh, (s.HX+tgt[0], s.GY+tgt[1]-14)); w = tgt[2]; a, e = a+(A-a)*w, e+(E-e)*w
            if mh: th_ = np.radians(95*q.get('cup', 0)); mo = s.NK+rot(f32([s.c['mouth']['box'][2], s.c['mouth']['box'][1]+3])+f32([OX, OY])-s.NK, -q.get('head', 0)); mp = R(mo)+f32([4+112*np.sin(th_)+20*(1-q.get('cup', 0)), 112*np.cos(th_)]); A, E = s.ik(sh, mp); a, e = a+(A-a)*mh, e+(E-e)*mh
            c_arm[k] = (sh, a, e)
        def arm(k, sd, out):
            sh, a, e = c_arm[k]; el = sh+rot(s.EL-s.SH, a); p = q.get('prop'); hand = el+rot(s.HA-s.EL, a+e)
            if p and p[1] == 'hand' and k == 'n':
                cup = q.get('cup', 0); tilt = {'bottle': 95*cup+4*(1-cup)}.get(p[0], (a+e)*.15); out = props.stamp(out, p[0], hand+rot(f32([2, 10]), a+e), tilt, 1-.55*q.get('done', 0.))
            return over(out, shade(over(turn(s.fore, s.EL, a+e, el), turn(s.sleeve, s.SH, a, sh)), sd))
        p = q.get('prop')
        if p and p[1] != 'hand': out = props.stamp(out, p[0], (s.HX+p[1][0], s.GY+p[1][1]+20), 0, 1., (40, 180) if p[0] == 'bottle' else None)
        out = arm('f', (.72, .70, .70), out)
        for k, sd in (('f', (.80, .78, .77)), ('n', (1, 1, 1))):
            P, th, hx, _, _ = F[k]; out = over(out, shade(turn(s.ft, s.AK, th-s.c['sole'], P), sd)); out = over(out, shade(walk.leg(out.shape, f32([hx, H]), P, s.cloth, s.HEM+H-s.HY, ink=9), sd))
        l = eyes.lid(t, seed, fear) if lid is None else lid; hd = turn(s.head(l, talk, look, fear), s.NK, -q.get('head', 0), s.NK); b = body.cloth(over(hd, s.body), q['ph'], s.HX, s.HY, s.HEM, 0, abs(F['n'][0][0]-F['f'][0][0])/300) if q['go'] > .02 else over(hd, s.body)
        out = over(out, turn(b, piv, le, hip+f32([jx, 0]))); out = arm('n', (1, 1, 1), out)
        return out, [(F[k][0][0], F[k][3], F[k][4]) for k in 'fn']
