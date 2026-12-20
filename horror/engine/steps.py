"""QADAM: har paon pehle se tay jagah par lagta hai aur uthne tak wahin rehta hai. Khare se chalna, rukna, daurna, langra sab isi se.
plan(x0,x1,t0,t1,S) -> P(t) = {x: koolha, f/n: (x, uthan, panje ka zaviya), jump}. x sprite px mein, chalne ki simt +."""
import numpy as np
from core import *
import foot
REST = dict(n=-12., f=20.)                    # khare hone par paon
STY = dict(walk=dict(step=236, per=.56, duty=.61, lift=34, strike=18, toe=48, lean=1.6, bob=8, sw=23, el=12, kick=0),
 run=dict(step=390, per=.335, duty=.37, lift=118, strike=4, toe=62, lean=13, bob=24, sw=44, el=86, kick=46),
 sneak=dict(step=150, per=.95, duty=.70, lift=52, strike=-14, toe=30, lean=9, bob=10, sw=9, el=40, kick=0),
 old=dict(step=150, per=.72, duty=.70, lift=20, strike=8, toe=26, lean=7, bob=5, sw=11, el=22, kick=0),
 limp=dict(step=175, per=.80, duty=.66, lift=16, strike=2, toe=20, lean=8, bob=16, sw=10, el=18, kick=0, lame=1))
class Plan:
    def __init__(s, x0, x1, t0, t1=None, style='walk', first='n'):
        c = s.c = STY[style]; D = x1-x0; nd = D/c['step']; n = max(2, int(round(nd if t1 is None else max(nd*.87, min((t1-t0)/c['per'], nd*1.8))))+1); s.T = (n+.15)*c['per'] if t1 is None else t1-t0; s.t0, s.t1, s.x0, s.x1, s.n = t0, t0+s.T, x0, x1, n; per = s.per = s.T/(n+.15); S = s.S = D/(n-1); sw = 2*(1-c['duty'])*per
        s.L = dict(n=[(-9., x0+REST['n'])], f=[(-9., x0+REST['f'])]); s.W = dict(n=[], f=[]); k, hips = first, [(t0, x0)]; prev = x0
        for i in range(n):
            X = min(x0+(i+1)*S, x1); land = t0+(i+1)*per+(.10*per if c.get('lame') and k == 'n' else 0); lift = max(land-sw, t0+.02+i*.02*per)
            s.W[k].append((lift, land, s.L[k][-1][1], X+REST[k])); s.L[k].append((land, X+REST[k])); hips.append((land, (X+prev)/2 if i < n-1 else x1)); prev = X; k = 'f' if k == 'n' else 'n'
        hips.append((s.t1+.12*per, x1)); T, X = np.array(hips, float).T; m = np.gradient(X, T); m[0] = m[-1] = m[-2] = 0; s.H = (T, X, m)
    def hip(s, t):
        T, X, m = s.H
        if t <= T[0]: return X[0]
        if t >= T[-1]: return X[-1]
        i = np.searchsorted(T, t, side='right')-1; h = T[i+1]-T[i]; u = (t-T[i])/h; return (2*u**3-3*u*u+1)*X[i]+(u**3-2*u*u+u)*h*m[i]+(3*u*u-2*u**3)*X[i+1]+(u**3-u*u)*h*m[i+1]
    def foot(s, k, t):
        """-> takhna (x, zameen se y), zaviya, uthan, zameen par?"""
        c = s.c; W = s.W[k]; last = len(W)-1
        def planted(i, t):                    # i = kaunsa lagna (0 = shuru wala khara)
            X = s.L[k][i][1]; t_ = s.L[k][i][0]; end = W[i][0] if i <= last else 1e9; a = 0.
            if i > 0 and i <= last: a = c['strike']*(1-ss(0, .13*s.per*2, t-t_))
            if end < 1e8: q = 1-(end-t)/max(.55*s.per*(1 if c['kick'] == 0 else .7), .01); a = a if q <= 0 else -c['toe']*(.6 if i == 0 else 1)*min(q, 1)**1.6
            p = f32([X, -foot.UP]); return (p+foot.HEEL-rot(foot.HEEL, a) if a > 0 else p+foot.BALL-rot(foot.BALL, a)), a
        for i, (l, d, xa, xb) in enumerate(W):
            if t < l: q, a = planted(i, t); return q, a, 0., True
            if t < d:
                u = (t-l)/(d-l); (a, ta), (b, tb) = planted(i, l), planted(i+1, d); e = u*u*(3-2*u); p = a+(b-a)*e; up = c['lift']*(np.sin(np.pi*u**.85)**1.5 if c['kick'] else np.sin(np.pi*u)**1.5)*(.55 if c.get('lame') and k == 'n' else 1)
                p[1] -= up; return p, float(ta*(1-ss(0, .6, u))+tb*ss(.45, 1, u)-c['kick']*np.sin(np.pi*min(u*1.5, 1))), up+20*np.sin(np.pi*u), False
        q, a = planted(last+1, t); return q, a, 0., True
    def __call__(s, t):
        c = s.c; x = s.hip(t); F = {k: s.foot(k, t) for k in 'nf'}; v = abs(s.hip(t+.04)-s.hip(t-.04))/.08; V = s.S/s.per; go = float(np.clip(v/max(V, 1), 0, 1)); ph = np.clip((t-s.t0)/s.per, 0, s.n)
        b = c['bob']*np.cos(2*np.pi*(ph-.08)); air = not F['n'][3] and not F['f'][3]
        sp = (F['f'][0][0]-REST['f']-F['n'][0][0]+REST['n'])/max(s.S, 1); lame = (10*np.cos(np.pi*ph) if c.get('lame') else 0)*go
        return dict(x=x, feet={k: (F[k][0][0]-x, F[k][0][1], F[k][1], F[k][2], F[k][3]) for k in 'nf'}, hy=b*go*(-1 if c['kick'] else 1)+(26*go if c['kick'] else 0)+abs(lame), lean=c['lean']*go+lame*.5, an=c['sw']*np.clip(sp, -1.2, 1.2)+3*(1-go), en=8+(c['el']-8)*go+np.clip(sp, 0, 1.2)*c['sw']*.5, af=-c['sw']*np.clip(sp, -1.2, 1.2)+3*(1-go), ef=8+(c['el']-8)*go+np.clip(-sp, 0, 1.2)*c['sw']*.5, ph=ph/2, go=go, head=-c['lean']*.45*go)
def stand(x, t=0., fear=0., seed=0):
    """khara: kabhi bilkul jama hua nahi. saans, wazan ka halka badalna"""
    w = np.sin(t*.9+seed)*(1-fear); br = np.sin(t*(1.7+3*fear)+seed); return dict(x=x+3*w, feet={k: (REST[k]-3*w, -float(foot.UP), 0., 0., True) for k in 'nf'}, hy=-7+1.5*br, lean=.6*w-2*fear, an=3+1.6*w+br, en=9+1.5*br, af=3-1.4*w+br, ef=10+1.5*br, ph=0., go=0., head=.8*np.sin(t*.63+seed))
def mix(a, b, k):
    if k <= 0: return a
    if k >= 1: return b
    o = {q: a[q]*(1-k)+b[q]*k for q in ('x', 'hy', 'lean', 'an', 'en', 'af', 'ef', 'head', 'go')}; o['ph'] = b['ph']; o['feet'] = {q: tuple(a['feet'][q][i]*(1-k)+b['feet'][q][i]*k for i in range(4))+(True,) for q in 'nf'}
    for q in ('hn', 'hf', 'prop', 'cup', 'grip'):
        if q in (b if k > .5 else a): o[q] = (b if k > .5 else a)[q]
    return o
