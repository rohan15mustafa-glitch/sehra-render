"""python demo.py sheet <naam>  -> har amal ke frames ek sheet mein (out/sheet_<naam>.jpg)"""
import sys, cv2, numpy as np
import act, steps
from kirdar import Kirdar, CH, CW
def row(K, f, T, **k):
    r = []
    for t in T:
        o, _ = K.draw(f(t), t, lid=0., **k); r.append(cv2.resize((o[..., :3]+185*(1-o[..., 3:]))[60:, 60:940], None, fx=.27, fy=.27, interpolation=cv2.INTER_AREA))
    return np.hstack(r)
if __name__ == '__main__':
    cv2.setNumThreads(1); n = sys.argv[2]; K = Kirdar(n); R = []
    for st in (('walk', 'run') if n != 'ustad' else ('old', 'limp')): p = steps.Plan(0, 2400, 0, None, st); m = p.t0+p.per*4; R.append(row(K, p, m+np.arange(8)/8*2*p.per))
    if n == 'sameer':
        for a in ('uthao', 'piyo', 'ishara', 'daro', 'gussa', 'baitho', 'haanpo'): R.append(row(K, lambda t, a=a: act.ACT[a](0, t, t/3), np.linspace(.15, 2.85, 8)))
    else: R.append(row(K, lambda t: act.gussa(0, t, t/3), np.linspace(.1, 2.9, 8), talk=('A', .9)))
    cv2.imwrite(f'out/sheet_{n}.jpg', np.vstack(R).astype(np.uint8))
