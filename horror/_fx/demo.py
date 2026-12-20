"""jaanch: har effect ke frame ek sheet mein. horror/clip10 folder mein chalao"""
import sys
sys.path[:0] = ["../_fx", "."]
import cv2, numpy as np
import cine, horror_fx as X
S = lambda t: cine.finish(cine.scene(t, int(t * 24)), t, int(t * 24)).clip(0, 255)
sit, talk, back, run, yell = S(1.), S(2.4), S(6.4), S(7.4), S(9.3)
R = [[X.lights_out(sit, yell, p, (700, 340)) for p in (.07, .2, .3, .4, .62, .9)], [X.ink(back, run, p) for p in (.12, .26, .4, .62, .76, .9)], [X.match(talk, yell, p, (880, 340), (900, 400)) for p in (.1, .3, .45, .55, .7, .9)],
     [X.dread(talk, d) for d in (1.5, .9, .3)] + [X.scare(yell, d, 1.) for d in (.0, .05, .1)], [X.scare(yell, d, 1.) for d in (.17, .25, .33, .45, .6, .85)]]
cv2.imwrite("fx.jpg", np.vstack([np.hstack([cv2.resize(f.clip(0, 255).astype(np.uint8), (480, 204), interpolation=cv2.INTER_AREA) for f in r]) for r in R]), [1, 90])
# chamak ki had: har effect mein 1 sec ke andar bari roshni ke jhatke gino
for n, f in (("lights_out", lambda p: X.lights_out(sit, yell, p)), ("ink", lambda p: X.ink(back, run, p)), ("scare", lambda p: X.scare(yell, p * .9, 1.))):
    N = int(X.DUR[n] * 24); L = [(f(i / N).clip(0, 255).mean() / 255) ** 2.2 for i in range(N + 1)]
    ext, d0, last = [], 0, L[0]
    for v in L:
        if abs(v - last) >= .02 and np.sign(v - last) != d0: d0 = np.sign(v - last); ext.append(1)
        if d0 == 0 or np.sign(v - last) == d0: last = v
    print(n, "roshni ke palte:", len(ext), "= chamak", len(ext) / 2)
