"""AMAL: uthana, peena, ishara, gussa, darna, darwaza, baithna, girna. Har amal u 0..1 par: pehle tayyari, phir amal, phir thehrao.
hn/hf = haath ko kahan pahunchna hai (kandhe ke hisaab se nahi, sprite px: x koolhe se, y zameen se). kohni khud hisaab leti hai."""
import numpy as np
from core import *
from steps import stand, mix
key = lambda u, *K: float(np.interp(u, [k[0] for k in K], [k[1] for k in K]))
def ez(u, *K):                                 # narm keyframes
    for (a, x), (b, y) in zip(K, K[1:]):
        if u <= b: return x+(y-x)*float(ss(a, b, u)) if b > a else y
    return K[-1][1]
def _b(x, t, **k): s = stand(x, t, k.pop('fear', 0.)); s.update(k); return s
def uthao(x, t, u, obj=(172, -20), prop='bottle'):
    """zameen ya mez se cheez uthana. obj = cheez (koolhe se x, zameen se y)"""
    d = ez(u, (0, 0), (.10, -.06), (.42, 1), (.54, 1), (.94, 0), (1, 0)); low = np.clip((-obj[1]-60)/400, 0, 1); s = _b(x, t); s['hy'] += 150*max(d, -.2)*(1-low); s['lean'] += 46*d*(1-low*.75); s['head'] += 10*d
    g = u > .48; r = ss(.12, .42, u)*(1-ss(.56, .9, u)); s['hn'] = (obj[0], obj[1], float(r)) if r > 0 else None; s['an'] += 24*d*.2; s['en'] += ez(u, (0, 0), (.56, 0), (.92, 48), (1, 48)); s['af'] -= 14*d; s['ef'] += 30*d; s['grip'] = g
    if prop: s['prop'] = (prop, 'hand') if g else (prop, obj)
    return s
def piyo(x, t, u, prop='bottle'):
    """cold drink peena: haath munh tak, sar peeche, 3 ghoont, wapas"""
    k = ez(u, (0, 0), (.06, -.04), (.24, 1), (.78, 1), (1, 0)); s = _b(x, t); s['an'] += 1; s['en'] += 48*(1-max(k, 0)); s['mouthhand'] = max(k, 0.); s['head'] += 15*ez(u, (0, 0), (.18, 0), (.32, 1), (.74, 1), (.86, 0), (1, 0))*-1+(1.6*np.sin(u*38) if .34 < u < .72 else 0); s['lean'] -= 3*max(k, 0); s['prop'] = (prop, 'hand'); s['grip'] = True; s['cup'] = ez(u, (0, 0), (.22, 0), (.34, 1), (.72, 1), (.82, 0), (1, 0)); return s
def ishara(x, t, u):
    """ungli se dikhana: pehle haath thora peeche, phir tez aage, halka kaanp kar thehrna"""
    k = ez(u, (0, 0), (.12, -.18), (.26, 1.07), (.34, 1), (.85, 1), (1, 0)); s = _b(x, t); s['an'] += 78*k; s['en'] += 2*(1-k); s['lean'] += 4*k; s['head'] += 2*k; return s
def gussa(x, t, u, zor=1.):
    """cheekhna, jhagarna, gaali dena: haath har jhatke par neeche, jism aage"""
    a = ss(0, .1, u)*(1-ss(.9, 1, u)); b = abs(np.sin(u*21))**.6; s = _b(x, t); s['an'] += a*zor*(30+34*b); s['en'] += a*(62-30*b); s['af'] += a*zor*(14+10*np.sin(u*13)); s['ef'] += a*44; s['lean'] += a*(7+4*b); s['head'] += a*(3-6*b); s['hy'] += a*5*b; return s
def daro(x, t, u):
    """chaunkna: pehle jhatka neeche, phir peeche, haath saamne, kaanpna"""
    k = ez(u, (0, 0), (.06, .25), (.20, 1.1), (.30, 1), (1, 1)); s = _b(x, t, fear=1.); s['lean'] -= 11*k; s['an'] += 46*k+2*np.sin(t*41); s['en'] += 74*k+3*np.sin(t*47); s['af'] += 52*k+2*np.sin(t*44+1); s['ef'] += 66*k; s['hy'] += 22*k; s['head'] -= 4*k; s['fear'] = k; return s
def dastak(x, t, u, n=3):
    """darwaza khatkhatana"""
    a = ss(0, .18, u)*(1-ss(.86, 1, u)); q = max(0., np.sin(np.pi*2*n*np.clip((u-.2)/.62, 0, 1)-.6)); s = _b(x, t); s['an'] += a*58; s['en'] += a*(64-26*q); s['lean'] += a*(3+2*q); return s
def kholo(x, t, u):
    """darwaza ya nal pakar kar dhakelna"""
    a = ez(u, (0, 0), (.3, 1), (.8, 1), (1, 0)); s = _b(x, t); s['an'] += 52*a; s['en'] += 22*a; s['lean'] += a*ez(u, (0, 0), (.4, 0), (.7, 10), (1, 0)); return s
def baitho(x, t, u):
    """kursi ya takht par baithna"""
    k = ez(u, (0, 0), (.12, -.04), (.8, 1.03), (1, 1)); s = _b(x, t); s['hy'] += 168*max(k, 0); s['x'] -= 96*k; s['feet'] = {q: (v[0]+96*k+(30*k if q == 'n' else 40*k)*0, *v[1:]) for q, v in s['feet'].items()}; s['lean'] += 20*np.sin(np.pi*np.clip(u, 0, 1)); s['an'] += 22*k; s['en'] += 46*k; s['af'] += 24*k; s['ef'] += 44*k; return s
def haanpo(x, t, u):
    """daur ke baad jhuk kar saans"""
    k = ez(u, (0, 0), (.2, 1), (.85, 1), (1, 0)); b = np.sin(t*7.5); s = _b(x, t); s['lean'] += k*(34+2.5*b); s['hy'] += k*(44+5*b); s['an'] += k*30; s['en'] += k*12; s['af'] += k*34; s['ef'] += k*10; s['head'] -= k*(12-4*b); return s
ACT = dict(uthao=uthao, piyo=piyo, ishara=ishara, gussa=gussa, daro=daro, dastak=dastak, kholo=kholo, baitho=baitho, haanpo=haanpo)
class Kahani:
    """amal ki tarteeb: [('walk',x1), ('khara',1.2), ('piyo',3), ('run',x1) ...] -> K(t). chalna apna waqt khud leta hai ya ('walk',x1,sec)"""
    def __init__(s, x0, L, t0=0.):
        import steps; s.S = []; x, t = x0, t0
        for a in L:
            n = a[0]
            if n in steps.STY: p = steps.Plan(x, a[1], t, t+a[2] if len(a) > 2 else None, n); s.S.append((t, p.t1, lambda q, p=p: p(q))); x, t = a[1], p.t1
            else:
                d = a[1]; kw = a[2] if len(a) > 2 else {}; f = (lambda q, x=x, kw=kw: stand(x, q, **kw)) if n == 'khara' else (lambda q, x=x, n=n, t_=t, d=d, kw=kw: ACT[n](x, q, float(np.clip((q-t_)/d, 0, 1)), **kw)); s.S.append((t, t+d, f)); t += d
        s.end = t; u = next(((q[0], i) for i, q in enumerate(L) if q[0] == 'uthao'), None); s.obj = None
        if u: i = u[1]; kw = L[i][2] if len(L[i]) > 2 else {}; ob = kw.get('obj', (172, -20)); s.obj = (kw.get('prop', 'bottle'), s.S[i][2](s.S[i][0])['x']+ob[0], ob[1], s.S[i][0], s.S[i][1])
    def __call__(s, t, B=.16):
        i = next((i for i, q in enumerate(s.S) if t < q[1]), len(s.S)-1); a = s.S[i][2](t)
        if i and t < s.S[i][0]+B: a = mix(s.S[i-1][2](t), a, float(ss(0, B, t-s.S[i][0])))
        if s.obj and t < s.obj[3]: a = dict(a, prop=(s.obj[0], (s.obj[1]-a['x'], s.obj[2])))       # cheez pehle se wahin pari hai
        elif s.obj and t >= s.obj[4] and 'prop' not in a: a = dict(a, prop=(s.obj[0], 'hand'))      # uthane ke baad haath mein rahe
        return a
