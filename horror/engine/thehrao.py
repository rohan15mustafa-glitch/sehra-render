"""THEHRAO: lehar band. Qanoon: poora jism, sar ya screen kabhi lagataar sin() par nahi jhoolta (kaagaz hilta lagta hai).
Asal animation: pose ruki rehti hai, phir jaldi se nayi pose, phir ruki. Zinda rehne ke liye sirf palak, nazar, halki saans (dhar, taangein nahi)."""
import numpy as np
from core import ss
def ruk(t, seed=0, amp=1., lo=1.3, hi=2.9, move=.22):
    """ruk ruk kar badalta number: thehra .. jhat se naya .. thehra"""
    r = np.random.default_rng(int(seed)+11); T, a = 0., 0.; t = t % 60
    while True:
        hold = r.uniform(lo, hi); b = r.uniform(-1, 1)*amp
        if t < T+hold: return a
        if t < T+hold+move: return a+(b-a)*float(ss(0, move, t-T-hold))
        T += hold+move; a = b
def saans(t, fear=0., amp=1.6): return round(amp*(1+fear)*np.sin(t*(1.5+3*fear))*2)/2      # aadhe px ke qadam: subpixel laharein nahi
