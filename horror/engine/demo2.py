import sys,cv2,numpy as np
cv2.setNumThreads(1); G=lambda o:o[...,:3]+185*(1-o[...,3:])
if sys.argv[1]=='fb':
    from front import Front; R=[]
    for v,P in (('front',lambda e:(0,900+200*e,700+260*e)),('back',lambda e:(0,1100-200*e,960-260*e))):
        F=Front('sameer',v); R.append(np.hstack([cv2.resize(G(F.draw(P,1+i*.14,4.)[0]),None,fx=.33,fy=.33,interpolation=cv2.INTER_AREA) for i in range(8)]))
    cv2.imwrite('out/sheet_fb.jpg',np.vstack(R).astype(np.uint8))
else:
    from rengna import Reng; K=Reng('m_walk'); r=[cv2.resize(G(K.draw(2+i*.2375)[0]),None,fx=.2,fy=.2,interpolation=cv2.INTER_AREA) for i in range(8)]; cv2.imwrite('out/sheet_reng.jpg',np.vstack([np.hstack(r[:4]),np.hstack(r[4:])]).astype(np.uint8))
