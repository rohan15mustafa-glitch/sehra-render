"""BAAZU: aasteen kohni ka jor chhupati hai. Taang ke ulat jhoolta hai, kohni thori der se murti hai (asal insaan jaisa)."""
import numpy as np
from core import *
def swing(ph, side):                          # side +1 paas wala, -1 door wala
    c, l = np.cos(2*np.pi*(ph-.02))*side, np.cos(2*np.pi*(ph-.09))*side; return -23*c+4, 12+11*(1-l)/2*1.5
def tremble(t, k=1.): return k*(1.6*np.sin(t*43)+1.1*np.sin(t*61+1)), k*2.4*np.sin(t*53+2)
def arm(K, a, e, shift, sd=(1, 1, 1)):
    """a = kandhe ka zaviya, e = kohni ka mor (0 = latka hua, 90 = saamne)"""
    sh = K.SH+f32(shift); el = sh+rot(K.EL-K.SH, a); return shade(over(turn(K.fore, K.EL, a+e, el), turn(K.sleeve, K.SH, a, sh)), sd)
