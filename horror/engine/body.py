"""JISM: golai (kaagaz jaisa na lage), motai, saans, kapre ka jhoolna."""
import cv2, numpy as np
from core import *
def volume(a, r=16, k=.30):
    """har tukre ke kinaron par golai ka saya: beech ubhra hua, kinara ghooma hua. seedha BGRA"""
    al = a[..., 3]; h = cv2.GaussianBlur(al, (0, 0), r); e = np.clip((h/np.maximum(al, .01)-.5)*2, 0, 1)
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3); gx = cv2.GaussianBlur(gx, (0, 0), r/3); gx /= max(np.abs(gx).max(), 1e-4)
    o = a.copy(); o[..., :3] *= (1-k*(1-e)*np.clip(.55+.9*gx, 0, 1)*al)[..., None]; return o
def build(a, cx, y0, y1, m):
    """motai: m .88 dubla .. 1.2 mota. gardan se neeche, sar nahi"""
    if m == 1: return a
    Y, X = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(f32); k = 1+(m-1)*ss(y0, y1, Y); return cv2.remap(a, (cx+(X-cx)/k).astype(f32), Y, cv2.INTER_LINEAR)
def cloth(b, ph, hipx, y0, y1, dy, spread):
    """daman taang ke saath khulta aur thora der se jhoolta hai; dhar qadam ke saath oopar neeche"""
    Y, X = np.mgrid[0:b.shape[0], 0:b.shape[1]].astype(f32); q = ss(y0, y1, Y); mx = X-q*(8*np.sin(4*np.pi*ph+.6)+(X-hipx)*.16*spread); my = Y-dy+q*3*np.sin(4*np.pi*ph+1)
    return cv2.remap(b, mx.astype(f32), my.astype(f32), cv2.INTER_LINEAR)
def breath(t, fear=0.): return 1+(.004+.006*fear)*np.sin(t*(1.6+3.2*fear))
