"""MUNH side chehra: lipsync ki shakal (X M F S E O A) aur khulna -> drawing. Saamne wala chehra lipsync.Lip.front se sheet ki drawing badalta hai."""
from core import *
def side(a, M, skin, o, k='A'):
    if o < .1 and k != 'O': return
    x0, y0, x1, y1 = M['box']; tl = M.get('tilt', -4); w = x1-x0; h = (5+15*o)*w/26; back = x0+w*(.38 if k == 'O' else .12 if k == 'E' else .22); y = y0+2; fr = x1-3+(2 if k == 'O' else 0)
    paint(a, [(x0+1, y0+1), (x1-4, y0-1), (x1-5, y1+2), (x0+5, y1+3)], skin, .7)                # purana nichla hont
    up = [(back, y), ((back+fr)/2, y+tl*.45-1), (fr, y+tl)]; lo = [(fr-2-o*2, y+tl+h), ((back+fr)/2, y+h*.98+1), (back+2, y+h*.45)]
    paint(a, up+lo, (34, 22, 78), .5); 
    if o > .3 and k != 'O': paint(a, [(back+3, y+.5), (fr-2, y+tl+1), (fr-3, y+tl+4), (back+5, y+3.5)], (226, 236, 240), .5)     # daant
    if o > .55: paint(a, [(back+5, y+h*.62), (fr-6, y+tl+h*.72), (fr-6, y+tl+h-1), ((back+fr)/2, y+h-1)], (92, 84, 186), .6)     # zubaan
    line(a, up, 3); line(a, lo, 3); line(a, [((back+fr)/2, y+h+5), (fr-5, y+tl+h+4)], 2, (60, 80, 120))
