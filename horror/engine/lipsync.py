"""BOLNA + LIP-SYNC: lafzon ke huroof se munh ki shakal, aawaz ki unchai se kitna khula. Dono chehron (side, saamne) ke liye.
Shakal: X band, M hont bheenche (m b p), F (f v), A bara khula, E chaura (e i), O gol (o u), S daant (s t d n r..)"""
import re, numpy as np
MAP = dict(a='A', e='E', i='E', y='E', o='O', u='O', w='O', m='M', b='M', p='M', f='F', v='F')
OPEN = dict(X=0., M=0., F=.12, S=.28, E=.45, O=.55, A=1.)
def shapes(word):
    """lafz -> [(shakal, wazan)]. lambi aawaz (aa, ee, oo) zyada der"""
    w = re.sub(r"[^a-z]", '', word.lower()); w = re.sub(r'(kh|gh|ch|sh|th|dh|jh|ng|h|q|k|g)', 's', w); o = []
    for c in w:
        k = MAP.get(c, 'S')
        if o and o[-1][0] == k: o[-1][1] += .7
        else: o.append([k, 1.6 if k in 'AEO' else .8 if k in 'MF' else .55])
    return o or [['S', 1.]]
class Lip:
    def __init__(s, lines, amp=None, fps=24, hold=2):
        """lines = data.json ki lines (w = har lafz ka shuru), amp = aawaz ki unchai har frame (0..1)"""
        s.fps, s.hold, s.amp, s.E = fps, hold, amp, []
        for q in lines:
            W = re.findall(r"[\w']+", q['ro']); T = list(q['w'])+[q['t1']]; n = len(T)-1
            for j in range(n):
                txt = W[min(len(W)-1, round(j*(len(W)-1)/max(1, n-1)))] if W else 'a'; a, b = T[j], min(T[j+1], T[j]+.75); H = shapes(txt); tot = sum(h[1] for h in H); t = a
                for k, w in H: e = t+(b-a)*w/tot; s.E.append((t, e, k, q['s'])); t = e
        s.E.sort(); s.T = np.array([e[0] for e in s.E])
    def at(s, t, who=None, lead=.04):
        """-> (shakal, khulna 0..1). lead: munh aawaz se 1 frame pehle (animation ka usool)"""
        f = int(t*s.fps)//s.hold*s.hold; t = f/s.fps+lead; i = int(np.searchsorted(s.T, t, side='right'))-1
        if i < 0 or t > s.E[i][1] or (who and s.E[i][3] != who): return 'X', 0.
        v = 1. if s.amp is None else float(max(s.amp[min(f, len(s.amp)-1)], s.amp[min(f+1, len(s.amp)-1)])); k = s.E[i][2]
        if v < .07: return 'X', 0.
        return k, OPEN[k]*(.45+.55*min(v*1.6, 1))
    def front(s, t, who, closed, talk, oo, wide):
        """saamne wala chehra: sheet ki kaunsi drawing"""
        k, o = s.at(t, who); return closed if k in 'XMF' and o < .2 else oo if k == 'O' else wide if k == 'A' and o > .78 else talk
