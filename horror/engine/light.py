"""ROSHNI MILANA: kirdar wahi roshni leta hai jo us jagah background mein hai. Andhera = andhera, laltain ke paas = laltain ka rang."""
import cv2, numpy as np
from core import *
LU = f32([.114, .587, .299])
def probe(bg):
    """background ki dhundli roshni ka naqsha (ek dafa)"""
    s = cv2.resize(bg, (bg.shape[1]//8, bg.shape[0]//8), interpolation=cv2.INTER_AREA).astype(f32)/255; return cv2.GaussianBlur(s, (0, 0), 9)
def read(pr, x, y, h):
    """x, y = paon (bg px), h = unchai. -> andhera rang, roshan rang, simt (-1 bayein..1 dayein)"""
    H, W = pr.shape[:2]; yc = int(np.clip((y-h*.55)/8, 0, H-1)); d = h*.6/8
    g = lambda a, b: pr[max(0, yc-int(d*.8)):yc+int(d*.8)+1, int(np.clip(x/8+a*d, 0, W-2)):int(np.clip(x/8+b*d, 1, W-1))+1].reshape(-1, 3).mean(0)
    l, r, c = g(-1.6, -.2), g(.2, 1.6), g(-.6, .6); ll, lr = l@LU, r@LU; s = float(np.clip((lr-ll)/(lr+ll+1e-3)*3, -1, 1)); key = r if s > 0 else l
    return c, key, s
def expose(c, gain=2.1, sat=.75, lo=.16):
    """us jagah ki roshni -> kirdar par zarb. rang aadha rakho warna chamri neeli ho jati hai"""
    L = float(c@LU); tint = c/max(L, 1e-3); return np.clip(L*gain, lo, 1.05)*(1+(np.clip(tint, .55, 1.7)-1)*sat)
def match(ch, env, rim=.55):
    """ch = premultiplied kirdar (screen naap)"""
    c, key, s = env; al = ch[..., 3]; h = max(al.any(1).sum(), 1); r = max(h/42, 2)
    b = cv2.GaussianBlur(al, (0, 0), r*1.6); gx = cv2.Sobel(b, cv2.CV_32F, 1, 0, ksize=3); gx /= max(np.abs(gx).max(), 1e-4)
    amb, ky = expose(c)*.78, expose(key)*1.25; sd = np.sign(s) if s else 1; k = np.clip(.5-gx*sd*1.1, 0, 1)[..., None]*abs(s)+.5*(1-abs(s))
    o = ch.copy(); dk = float(np.clip(1-c@LU*2.6, 0, 1))*.38; g = o[..., :3]@LU; o[..., :3] = o[..., :3]*(1-dk)+g[..., None]*dk   # andhere mein rang pheeke
    o[..., :3] *= amb*(1-k)+ky*k
    M = f32([[1, 0, -sd*r*.5], [0, 1, r*.18]]); ed = cv2.GaussianBlur(np.clip(al-cv2.warpAffine(al, M, al.shape[::-1]), 0, 1), (0, 0), r*.16+.4)*al   # roshni wali taraf ki lakeer
    o[..., :3] += ed[..., None]*np.clip(key*255*1.6, 0, 235)*rim*(.25+.75*abs(s)); return o
