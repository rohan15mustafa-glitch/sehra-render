"""AANKHEIN: palak kab jhapke, nazar kahan jaye, darr mein phaili putli. Chehra kabhi khenchna nahi."""
import cv2, numpy as np
from core import *
def lid(t, seed=0, fear=0.):
    """0 khuli .. 1 band. darr mein kam jhapakti hai"""
    r = np.random.default_rng(seed); x = r.uniform(.8, 2.); v = 0.
    while x < t+1:
        v = max(v, float(np.clip((.12-abs(t-x))/.08, 0, 1))); x += .32 if r.random() < .15 else r.uniform(2.2, 4.4)*(1+fear)
    return v
def side(a, E, skin, lid=0., look=0., fear=0.):
    """side wala chehra (seedha BGRA). E = {box:[x0,y0,x1,y1]}"""
    x0, y0, x1, y1 = E['box']; w, h = x1-x0, y1-y0
    if look or fear:                          # putli khiskao / chhoti karo
        paint(a, [(x0+3, y0+4), (x1-1, y0+2), (x1-1, y1-1), (x0+8, y1)], (205, 218, 232), .6)
        c = (x1-3+look*4-fear*3, (y0+y1)/2+1); p = [(c[0]+(4.5-1.6*fear)*np.cos(q), c[1]+(h*.42-1.8*fear)*np.sin(q)) for q in np.linspace(0, 6.28, 20)]; paint(a, p, INK, .5)
        line(a, [(x0-2, y0+5), (x0+5, y0), (x1, y0-1)], 4)
    if lid > .12:
        yb = y0+h*lid; paint(a, [(x0-4, y0-3), (x1+3, y0-3), (x1+3, yb), (x0-4, yb)] if lid < .8 else [(x0-5, y0-4), (x1+4, y0-4), (x1+4, y1+3), (x0-5, y1+3)], skin, 1.)
        line(a, [(x0-3, yb-1), ((x0+x1)/2, yb+1.5), (x1+1, yb-1)], 4)
