"""CHEEZEIN jo haath mein aati hain. Har cheez = chhoti parat + pakarne ka nuqta. Nayi cheez = naya function."""
import numpy as np
from core import *
_C = {}
def bottle(full=1.):
    """cold drink ki sheeshe ki botal. full = kitni bhari"""
    o = np.zeros((190, 80, 4), f32); b = curve([(30,8),(30,40),(27,62),(16,88),(15,120),(16,172),(24,180)], 8); r = b[::-1]*[-1, 1]+[80, 0]; B = np.vstack([b, r]); paint(o, B, (120, 150, 130), .5, .75)
    y = 180-float(full)*125; q = np.vstack([[p for p in b if p[1] >= y], [p for p in r if p[1] >= y]]) if full > .03 else None
    if q is not None and len(q) > 4: paint(o, (q-[40, 0])*[.88, 1]+[40, 0], (18, 22, 48), .5)
    paint(o, [(15,104),(65,104),(65,142),(15,142)], (40, 36, 190), .5); line(o, [(24,124),(34,116),(44,128),(56,118)], 4, (235, 235, 240)); line(o, [(24,80),(21,100),(21,170)], 3, (225, 240, 235)); line(o, np.vstack([B, B[:1]]), 4); paint(o, [(28,2),(52,2),(53,14),(27,14)], (60, 60, 200), .5); line(o, [(28,2),(52,2),(53,14),(27,14),(28,2)], 3); return o, f32([40, 118])
def laltain(full=1.):
    o = np.zeros((200, 110, 4), f32); line(o, [(25,60),(30,18),(55,6),(80,18),(85,60)], 5, (50, 50, 55)); paint(o, [(32,62),(78,62),(86,150),(24,150)], (90, 190, 250), .6, .85); paint(o, [(55,84),(66,118),(55,140),(44,118)], (190, 245, 255), 2); line(o, [(32,62),(78,62),(86,150),(24,150),(32,62)], 5); paint(o, [(18,150),(92,150),(88,178),(22,178)], (46, 50, 62)); line(o, [(18,150),(92,150),(88,178),(22,178),(18,150)], 5); return o, f32([55, 10])
def phone(full=1.):
    o = np.zeros((100, 56, 4), f32); paint(o, [(6,4),(50,4),(50,94),(6,94)], (40, 36, 34)); paint(o, [(11,12),(45,12),(45,84),(11,84)], (235, 215, 190)); line(o, [(6,4),(50,4),(50,94),(6,94),(6,4)], 4); return o, f32([28, 60])
ALL = dict(bottle=bottle, laltain=laltain, phone=phone)
def stamp(out, name, at, deg, full=1., piv=None):
    k = (name, round(full, 1))
    if k not in _C: a, p = ALL[name](k[1]); a = a.copy(); a[..., :3] *= a[..., 3:]; _C[k] = a, p
    a, p = _C[k]; p = p if piv is None else f32(piv); M = cv2.getRotationMatrix2D(tuple(map(float, p)), float(deg), 1); M[:, 2] += f32(at)-p; return over(out, cv2.warpAffine(a, M, (out.shape[1], out.shape[0])))
