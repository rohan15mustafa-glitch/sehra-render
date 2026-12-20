"""JAANCH: render se pehle chalao. paon phisalna, tukra alag hona, gulabi dhabba, roshni ka milna. Fail ho to video mat banao."""
import sys, cv2, numpy as np
from core import *
def slip():
    """har chaal mein zameen wala paon duniya mein kitne px khiska"""
    import steps; w = 0.
    for st in steps.STY:
        p = steps.Plan(0, 1900, 0, None, st)
        for k in 'nf':
            R = []
            for t in np.arange(0, p.t1+.3, 1/48):
                q = p(t); x, _, th, _, on = q['feet'][k]
                if on and abs(th) < .01: R.append(x+q['x'])
                else: w = max(w, np.ptp(R) if R else 0); R = []
    return float(w)
def putli():
    """nazar kahin bhi ho, putli ka kam se kam 45% siyah hissa dikhna chahiye"""
    import chehra; E = dict(c=[(100., 100.), (230., 100.)], r=33.); lo = 1e9
    for m in ('neu', 'fear', 'yell', 'sus', 'angry'):
        n = []
        for l in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (.8, -.8)):
            o = np.zeros((200, 330, 4), f32); o[..., :3] = (110, 150, 205); o[..., 3] = 1; o = chehra.aankhein(o, E, m, l, skin=f32([110, 150, 205])); z = o[76:126, 76:126] if 0 else o[60:140, 60:140]; n.append(int((np.abs(z[..., :3]-f32([38, 62, 96])).sum(2) < 40).sum()))
        lo = min(lo, min(n)/max(n[0], 1))
    return lo
def torn(al):
    """jism ke alag tairte tukre"""
    n, _, st, _ = cv2.connectedComponentsWithStats((al > .4).astype(np.uint8)); return sum(st[i, 4] > 60 for i in range(1, n))-1
def pink(c): q = c[..., :3]; return int(((np.minimum(q[..., 2], q[..., 0])-q[..., 1] > 45) & (c[..., 3] > .5)).sum())
def lit(ch, bgpatch):
    """kirdar / background roshni ka tanasub. .6 se 2.2 theek"""
    a = ch[..., 3] > .9; return float((ch[a][:, :3]@f32([.114, .587, .299])).mean()/max((bgpatch@f32([.114, .587, .299])).mean(), 1))
def run(naam):
    from kirdar import Kirdar; import act, steps
    K = Kirdar(naam); R = [('paon phisalna px', round(slip(), 3), lambda v: v < .5), ('putli dikhna', round(putli(), 2), lambda v: v > .45)]; T = P = 0; p = steps.Plan(0, 1400, 0, None, 'walk'); r = steps.Plan(0, 1900, 0, None, 'run')
    for t in (.8, 1.1, 1.4, 1.7):
        for q in (p(t), r(t*.8), act.gussa(0, t, t/2), act.daro(0, t, t/2)): o, _ = K.draw(q, t); T = max(T, torn(o[..., 3])); P = max(P, pink(o))
    R += [('alag tukre', T, lambda v: v == 0), ('gulabi px', P, lambda v: v < 60)]; ok = True
    for n, v, f in R: print(n, v, 'OK' if f(v) else 'FAIL'); ok &= f(v)
    return ok
if __name__ == '__main__': sys.exit(0 if run(sys.argv[1]) else 1)
