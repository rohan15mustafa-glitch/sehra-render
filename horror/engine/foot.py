"""PAON: eri pehle lage, talwa jame, panje se uthe. Zameen par wala paon duniya mein 1 px bhi nahi khisakta."""
import numpy as np
from core import *
A, TRAVEL, ST = 152, 296, .61                 # aage ka faasla, zameen par safar, chakkar ka kitna hissa zameen par
STRIDE = TRAVEL/ST                            # ek chakkar mein kirdar kitna aage jata hai (sprite px)
HEEL, BALL, UP = f32([-16, 56]), f32([72, 56]), 56
def stance(p):
    x, q = A-p*STRIDE, p/ST
    if q < .16: th = 20*(1-ss(0, .16, q)); return f32([x, -UP])+HEEL-rot(HEEL, th), th
    if q > .56: th = -50*((q-.56)/.44)**1.6; return f32([x, -UP])+BALL-rot(BALL, th), th
    return f32([x, -UP]), 0.
def path(p):
    """p 0..1 -> takhna (koolhe se x, zameen se y), panje ka zaviya"""
    if p <= ST: return stance(p)
    u = (p-ST)/(1-ST); (a, ta), (b, tb) = stance(ST), stance(0); e = .004
    va, vb = (a-stance(ST-e)[0])/e*(1-ST), (stance(e)[0]-b)/e*(1-ST)
    P = (2*u**3-3*u*u+1)*a+(u**3-2*u*u+u)*va+u*u*(3-2*u)*b+(u**3-u*u)*vb; P[1] -= 30*np.sin(np.pi*u)**2*(1-.3*u)
    return P, float(ta*(1-ss(0, .6, u))+tb*ss(.45, 1, u))
def contact(p):
    """zameen ko chhune wala nuqta (jaanch ke liye) ya None"""
    if p > ST: return None
    P, th = stance(p); return P+rot(HEEL, th)-HEEL if p/ST < .16 else P+rot(BALL, th)-BALL
