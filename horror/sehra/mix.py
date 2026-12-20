import json,subprocess,re,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;FPS=24;P="../../public/";r=np.random.default_rng(5)
L=[l.split("|")[:3] for l in open("script.txt",encoding="utf-8").read().splitlines()]
def load(p):return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).astype(np.float64)
def bp(x,lo=None,hi=None,o=2):
    if lo:x=sosfilt(butter(o,lo,"hp",fs=SR,output="sos"),x)
    if hi:x=sosfilt(butter(o,hi,"lp",fs=SR,output="sos"),x)
    return x
nz=lambda s:r.normal(size=int(s*SR))
nrm=lambda x:x/(np.abs(x).max()+1e-9)
_ir={}
def rev(x,s=1.2,w=.25,lp=4000):
    k=(s,lp)
    if k not in _ir:
        n=int(s*SR);i=bp(nz(s)*np.exp(-np.arange(n)/SR*5/s),150,lp);_ir[k]=i/np.sqrt((i**2).sum())
    i=_ir[k];return np.pad(x,(0,len(i)-1))*(1-w*.4)+fftconvolve(x,i)*w
fx=lambda p,s=None:nrm(load(P+"sfx-library/"+p))[:int(s*SR) if s else None]
# ---------- waqt
PRE={k:v for k,v in json.load(open("meta.json",encoding="utf-8"))["pre"].items()}
T=0.;M=[];A={};prev=None
for i,s,ro in L:
    x=load(f"vo/{i}.mp3");w=json.load(open(f"vo/{i}.json",encoding="utf-8"));a=max(0,w[0][0]-.04);b=w[-1][0]+w[-1][1]+.14
    x=x[int(a*SR):int(b*SR)].copy();k=1.0 if s in("G","J") else 1.05 if s=="B" else 1.1
    if k>1:x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-af",f"atempo={k}","-f","f32le","-"],input=x.astype(np.float32).tobytes(),capture_output=True,check=True).stdout,np.float32).astype(np.float64).copy()
    x[:480]*=np.linspace(0,1,480);x[-1500:]*=np.linspace(1,0,1500)
    sc=int(i.split(".")[0]);g=PRE.get(i,1.2 if prev and prev[0]!=sc else (.42 if prev and prev[1]!=s else .32));T+=g
    W=[round(T+(q[0]-a)/k,3) for q in w]
    M.append(dict(id=i,s=s,t0=round(T,3),t1=round(T+len(x)/SR,3),w=W,ro=ro));x/=np.sqrt((x[np.abs(x)>.02]**2).mean())/.14;A[i]=x;T+=len(x)/SR;prev=(sc,s)
DUR=round(T+3.4,2);N=int(DUR*SR);Lc=np.zeros(N);Rc=np.zeros(N);VO=np.zeros(N);BY={m["id"]:m for m in M}
t=np.arange(N)/SR
def add(x,at,g=1.,pan=0.,vo=False):
    i=int(at*SR)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)];Lc[i:i+len(x)]+=x*g*np.sqrt((1-pan)/2)*1.414;Rc[i:i+len(x)]+=x*g*np.sqrt((1+pan)/2)*1.414
    if vo:VO[i:i+len(x)]+=np.abs(x)
def wet(x,k):   # paani ke neeche wali aawaz
    n=len(x);q=np.arange(n);d=SR*.0035*(1+.8*np.sin(2*np.pi*.9*q/SR));y=np.interp(q-d-SR*.004,q,x);lo=np.interp(np.arange(0,n,.9),q,x)[:n];lo=np.pad(lo,(0,n-len(lo)))
    z=bp(.75*x+.5*y+.28*lo,90,3000);z*=1+.12*np.sin(2*np.pi*5.3*q/SR);z=rev(z,2.,.42,2300);return np.pad(x,(0,len(z)-n))*(1-k)+z*k*1.05
def whisper(x):
    from scipy.signal import stft,istft
    f,tt,Z=stft(x,SR,nperseg=1024,noverlap=768);m=np.abs(Z);k=np.ones(9)/9;m=np.apply_along_axis(lambda c:np.convolve(c,k,"same"),0,m)
    _,y=istft(m*np.exp(2j*np.pi*r.random(m.shape)),SR,nperseg=1024,noverlap=768);y=bp(y,500,7500);y=y[:len(x)];y/=np.sqrt((y[np.abs(y)>.01]**2).mean())/.15
    return rev(y,1.,.22,6000)
lip=np.zeros(int(DUR*FPS)+2)
for m in M:
    i,s,x=m["id"],m["s"],A[m["id"]]
    for f in range(int(len(x)/SR*FPS)):
        q=x[int(f/FPS*SR):int((f+1)/FPS*SR)];k=int(round(m["t0"]*FPS))+f
        if k<len(lip):lip[k]=min(1,np.sqrt((q**2).mean())/.2)
    if s=="G":x=.8*wet(x,.75)+np.pad(whisper(x)*.35,(0,10**6))[:len(wet(x,.75))]
    elif s=="J":x=rev(x,1.4,.3,3400)
    elif i in("3.20",):x=rev(x,1.,.2,3000)
    elif s=="R":x=rev(bp(x,65),.5,.07)
    else:x=rev(x,.6,.14)*1.04
    add(x,m["t0"],1.,0,True)
at=lambda i,k=0:BY[i]["t0"] if k==0 else (BY[i]["w"][k] if k<len(BY[i]["w"]) else BY[i]["t1"])
end=lambda i:BY[i]["t1"]
def wd(i,frag,nth=0):   # roman lafz ka waqt
    ro=re.findall(r"[\w']+",BY[i]["ro"].lower());h=[j for j,q in enumerate(ro) if q.startswith(frag)];j=h[min(nth,len(h)-1)];w=BY[i]["w"];return w[min(len(w)-1,round(j*(len(w)-1)/max(1,len(ro)-1)))]
# ---------- aawazein
def knock(g=1.):
    n=int(.5*SR);q=np.arange(n)/SR;e=lambda a:np.exp(-q*a)
    return rev((np.sin(2*np.pi*(88+40*np.exp(-q*60))*q)*e(16)+.5*np.sin(2*np.pi*235*q)*e(30)+.28*np.sin(2*np.pi*610*q)*e(60)+.5*bp(nz(.5),None,1800)*e(90))*g,1.3,.4,2500)
def hoof(hard=.5):
    n=int(.16*SR);q=np.arange(n)/SR;f=r.uniform(.92,1.08)
    return (np.sin(2*np.pi*105*f*q)*np.exp(-q*38)+hard*.55*np.sin(2*np.pi*720*f*q)*np.exp(-q*75)+.5*bp(nz(.16)[:n],300,2600)*np.exp(-q*42))*r.uniform(.8,1.1)
HOOF=[]
def ride(a,b,kind="walk",g0=.2,g1=None,hard=.5,lp=None,pan=0.):
    g1=g0 if g1 is None else g1;pat,per=((0,.27,.5,.77),1.08) if kind=="walk" else ((0,.16,.30),.52);y=np.zeros(int((b-a+.6)*SR));q=0.
    while q<b-a:
        for p in pat:
            u=q+p*(per if kind=="walk" else 1)
            if u<b-a:
                h=hoof(hard)*np.interp(u,[0,b-a],[g0,g1]);i=int(u*SR);y[i:i+len(h)]+=h[:len(y)-i]
                HOOF.append(round(a+u,3))
        q+=per
    if lp:y=bp(y,None,lp)
    add(rev(y,1.1,.2,2500),a,1.,pan)
def bell(g=1.):
    n=int(4.5*SR);q=np.arange(n)/SR;return nrm(sum(a*np.sin(2*np.pi*311*f*q+p)*np.exp(-q*d) for f,a,d,p in((.5,.6,.7,0),(1,1,1.0,.3),(1.19,.7,1.3,1),(1.5,.5,1.6,2),(2.02,.6,2.1,.5),(2.74,.35,3,.2),(3.76,.22,4.4,1))))*g
def crack(g=1.,s=.35):
    n=int(s*SR);q=np.arange(n)/SR;y=bp(nz(s)[:n],500,5200)*np.exp(-q*26)+.8*np.sin(2*np.pi*140*q)*np.exp(-q*22)
    for _ in range(7):
        i=int(r.uniform(0,.2)*SR);m=min(n-i,900);y[i:i+m]+=bp(r.normal(size=m),900,7000)*np.exp(-np.arange(m)/140)*r.uniform(.3,.9)
    return rev(nrm(y)*g,.9,.25)
def creak(s=1.1,f=170):
    n=int(s*SR);q=np.arange(n)/SR;ph=np.cumsum(f*(1+.5*np.sin(q*3.1)+.18*np.sin(q*17)))/SR;y=((ph%1)-.5)*(np.sin(np.pi*q/s)**.7);return rev(nrm(bp(y,350,2600)),.9,.3)
def splash(s=2.2):
    n=int(s*SR);q=np.arange(n)/SR;return rev(nrm(bp(nz(s)[:n],200,3800)*np.minimum(1,q/.02)*np.exp(-q*2.4)+.8*np.sin(2*np.pi*60*q)*np.exp(-q*5)),1.2,.3)
def rip(s=.7):
    n=int(s*SR);q=np.arange(n)/SR;return nrm(bp(nz(s)[:n],1200,9000)*(.4+.6*(np.sin(2*np.pi*(55+40*q)*q)>0))*np.sin(np.pi*q/s)**.5)
def breath(s,f=.62,rough=.6):
    n=nz(s);q=np.arange(len(n))/SR;e=np.sin(np.pi*np.clip(q/s,0,1)**.55)**1.6;x=(bp(n,380*f,900*f)+bp(n,1300*f,2300*f)*.8+bp(n,3200*f,6500)*.28)*e;return nrm(x*(1+rough*np.sign(np.sin(2*np.pi*28*q))*.5))
def rumble(s):
    n=int(s*SR);q=np.arange(n)/SR;return nrm(bp(nz(s)[:n],35,170)*np.sin(np.pi*q/s)**.6)
def fire(a,b,g=.05):
    n=int((b-a)*SR);y=bp(r.normal(size=n),200,900)*.05
    for _ in range(int((b-a)*9)):
        i=r.integers(0,max(1,n-700));y[i:i+600]+=bp(r.normal(size=600),1500,7000)*np.exp(-np.arange(600)/70)*r.uniform(.1,.7)
    k=int(.6*SR);y[:k]*=np.linspace(0,1,k);y[-k:]*=np.linspace(1,0,k);add(y,a,g*5)
HB=fx("impact/single-heart-beat.mp3");HIT=fx("impact/hard-horror-hit.mp3");BIG=fx("impact/big-cinematic-impact.mp3");SW=fx("suspense/suspense-swell.mp3");COIN=fx("money/clinking-coins.mp3",1.3);RISE=fx("riser/drama-riser.mp3");BASS=fx("impact/short-bass-hit.mp3");WH=fx("whoosh/windy-swoosh.mp3")
sw=lambda a,g=.16,s=3.5:add(SW[:int(s*SR)]*np.linspace(1,.0,len(SW[:int(s*SR)]))**.4,a,g)
def rise(b,s,g):x=RISE[:int(s*SR)];add(x*np.linspace(0,1,len(x))**1.5,b-len(x)/SR,g)
CUE={}
exec(open('cues.py',encoding='utf-8').read())
m=np.stack([Lc,Rc],1);m=np.tanh(m*1.15);m[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None];m*=.89/np.abs(m).max()
subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-c:a","libopus","-b:a","256k","-f","ogg","mix.flac"],input=m.astype(np.float32).tobytes(),check=True)
# ---------- captions
CAP=[]
for q in M:
    ws=q["ro"].split();w=q["w"];n=len(ws);jn=lambda c:" ".join(ws[k] for k in c);se=[];c=[]
    for j,x in enumerate(ws):
        c.append(j)
        if x[-1] in ".?!":se.append(c);c=[]
    if c:se.append(c)
    def cut(c):
        if len(jn(c))<=46:return [c]
        best=min(range(1,len(c)),key=lambda k:abs(len(jn(c[:k]))-len(jn(c[k:])))-(16 if ws[c[k-1]][-1]=="," else 0)-(7 if ws[c[k]] in("aur","magar","ke","jaise","jo","to") else 0))
        return cut(c[:best])+cut(c[best:])
    o=[]
    for c in se:
        if o and len(jn(o[-1]))<16 and len(jn(o[-1]+c))<=40:o[-1]=o[-1]+c
        else:o+=cut(c)
    for a,c in enumerate(o):
        s=w[min(len(w)-1,round(c[0]*(len(w)-1)/max(1,n-1)))] if a else q["t0"]
        if a and s<CAP[-1][0]+.45:s=CAP[-1][0]+.6
        CAP.append([round(s,2),0,q["s"]," ".join(ws[k] for k in c)])
        if a:CAP[-2][1]=round(s,2)
    CAP[-1][1]=round(q["t1"]+.3,2)
lip=np.convolve(lip,[.2,.6,.2],"same")
json.dump(dict(dur=DUR,hook=round(at('1.1')-.55,2),lines=[{k:v for k,v in q.items() if k!="ro"}|{"ro":q["ro"]} for q in M],cue=CUE,hoof=sorted(HOOF),cap=CAP,lip=[round(float(v),3) for v in lip]),open("data.json","w",encoding="utf-8"),ensure_ascii=False)
print("lambai",DUR,"frames",int(DUR*24),"captions",len(CAP));print({k:v for k,v in CUE.items()})
