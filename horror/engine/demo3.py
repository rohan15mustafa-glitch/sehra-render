import cv2,numpy as np,sys
sys.path.insert(0,'out/sp'); import cut, chehra as C
R=[]
for ch,ir,gl in (('sameer',(38,62,96),None),('hina',(30,48,80),None),('ustad',(50,70,100),50)):
    S=cut.SHEET[ch]; cx,cy=212,(S['eye'][1]-S['hy'][0])*4
    def h(n): a=cv2.imread(f'out/sp/sp/h_{ch}_{n}.png',-1).astype(np.float32); a[...,3]/=255; return a
    E=C.dhoondo(h('yell'),cx+(S['eye'][0]-S['hx'])*4,cy,36); print(ch,E); n=h('neu'); sk=np.median(n[int(cy+34):int(cy+50),180:200,:3].reshape(-1,3),0); row=[]
    def put(head,**k):
        fx=k.pop('fx',0); o=C.aankhein(h(head),E,k.pop('mood',head),skin=sk,iris=ir,glass=gl,**k); o=C.asar(o,E,fx,.6); row.append(cv2.resize(o[...,:3]*o[...,3:]+150*(1-o[...,3:]),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    put('neu'); put('neu',look=(1,0)); put('neu',look=(-1,0)); put('neu',look=(.3,-1)); put('neu',lid=1)
    for d in (.05,.16,.6): hd,pop,pu,lid,up,fx=C.jhatka(d); put(hd,pop=pop,pupil=pu,lid=lid,t=d,fx=fx)
    put('fear',look=(-1,.2),pop=1.1,fx=.6); put('angry',look=(.4,0)); R.append(np.hstack(row))
w=min(r.shape[0] for r in R); cv2.imwrite('out/sheet_chehra.jpg',np.vstack([r[:w] for r in R]).astype(np.uint8))
