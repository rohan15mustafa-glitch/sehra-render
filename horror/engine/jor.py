"""JOR: scene narmi se badle, sakht cut nahi (user, 2026-12-20: "cut cut lag raha hai").
Ek hi jagah: camera aage barhte hue ghulta hai. Nayi jagah: halke andhere se guzar kar. Sirf darr ke jhatke (SCARE) par sakht cut."""
import cv2, numpy as np
from core import ss
SAME, NEW = .46, .62                          # sec
def zoom(f, z):
    if abs(z-1) < 1e-3: return f
    h, w = f.shape[:2]; return cv2.warpAffine(f, np.float32([[z, 0, w/2*(1-z)], [0, z, h*.46*(1-z)]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def muddat(la, lb, same):
    """jor kitna lamba: chhote shot mein chhota"""
    return min(SAME if same else NEW, .42*la, .42*lb)
def ghulo(A, B, u, same):
    """u 0..1. A = pichla scene, B = agla (dono zinda chalte rehte hain)"""
    e = float(ss(0, 1, u))
    if same: k = float(ss(.22, .78, u)); return zoom(A, 1+.09*e)*(1-k)+zoom(B, 1+.05*(1-e))*k
    k = float(ss(.30, .70, u)); d = 1-.42*np.sin(np.pi*u)**2; return (zoom(A, 1+.05*e)*(1-k)+zoom(B, 1+.04*(1-e))*k)*d
def camera(d, L, cut, Z, move=.9):
    """lambe shot mein achanak punch-in ki jagah camera narmi se sarke. -> (zoom, sarkao) Z = [(zoom, sarkao)...]"""
    n = max(1, int(np.ceil(L/cut))); z, o = Z[0]
    for i in range(1, n): q = float(ss(-move/2, move/2, d-L*i/n)); a, b = Z[i % len(Z)]; z, o = z+(a-z)*q, o+(b-o)*q
    return z, o
