S_=lambda s:np.arange(int(s*SR))/SR
def ghis(s=.42,g=1.):
    q=S_(s);return nrm(bp(r.normal(size=len(q)),700,5200)*np.sin(np.pi*q/s)**.8*(.7+.3*np.sin(2*np.pi*47*q)))*g
def step(g=1.):return rev(hoof(.12)*g,.6,.15,1800)
def steps(a,b,per,g,pan=0.):
    q=a
    while q<b:add(step(),q,g*r.uniform(.8,1.1),pan);q+=per*r.uniform(.94,1.06)
def hum(s,g=1.,lp=1500):      # lori, apni dhun
    N_=(392,440,392,330,349,330,294,262,294,330,294,262);q=S_(s);y=np.zeros(len(q));d=.62;ph=0.
    f=np.array([N_[int(u/d)%12] for u in q[::480]],float);f=np.interp(np.arange(len(q)),np.arange(len(f))*480,np.convolve(np.pad(f,8,"edge"),np.ones(9)/9,"same")[8:-8]);f=f*.5*(1+.012*np.sin(2*np.pi*5.2*q))
    ph=2*np.pi*np.cumsum(f)/SR;y=np.sin(ph)+.5*np.sin(2*ph)+.22*np.sin(3*ph)+.1*np.sin(4*ph);e=.55+.45*np.abs(np.sin(np.pi*q/d))**.5
    k=int(.5*SR);w=np.ones(len(q));w[:k]=np.linspace(0,1,k);w[-k:]=np.linspace(1,0,k);return rev(nrm(bp(y*e*w,160,lp)),1.3,.3)*g
def ring(g=1.):
    q=S_(1.5);y=sum(np.sin(2*np.pi*f*q) for f in(880,1108,1318))*((q*9%1)<.55)*((q%.75)<.5);return rev(nrm(bp(y,600,4000)),.5,.12)*g
def chirp():
    q=S_(r.uniform(.07,.14));return np.sin(2*np.pi*(r.uniform(2600,4200)*q+r.uniform(-9000,9000)*q*q))*np.sin(np.pi*q/q[-1])
def latch():return rev(nrm(np.r_[hoof(1.),np.zeros(2600),hoof(1.4)]),1.,.3,5000)
buzz=fx("wrong/system-beep-fail.mp3",.9);PAP=fx("slide/paper-slide.mp3");GL=fx("suspense/glass-hit-suspense.mp3",1.6);MB=fx("suspense/mystery-bass.mp3");TK=fx("suspense/tick-tock-clock.mp3");DH=fx("impact/deep-heartbeat-impact.mp3")
def big(q,g=.85):add(HIT,q-.03,g);add(BIG,q,g*.45);add(bp(nrm(np.diff(np.pad(breath(1.1,1.5,.9),(1,0)))),500,6000),q,g*.16)
def hb(a,b,g=.45,per=.95):
    q=a
    while q<b:add(HB,q,g);q+=per;per=max(.5,per*.97)

def click(g=1.):return rev(nrm(np.r_[hoof(1.)[:2400],np.zeros(900),hoof(1.2)[:2600]]),.5,.2,5000)*g
def shutter(s=1.4):return nrm(bp(nz(s)*(.4+.6*(np.sin(2*np.pi*23*S_(s)[:len(nz(s))])>0)),200,3200)*np.hanning(int(s*SR)))
def dhol(a,b,g=.3):
    q=a;k=0;P_=(1,0,.6,.6,1,0,.7,0)
    while q<b:
        h=P_[k%8]
        if h:
            z=S_(.35);lo=np.sin(2*np.pi*(75+45*np.exp(-z*30))*z)*np.exp(-z*13);hi=np.sin(2*np.pi*310*z)*np.exp(-z*36)+.5*bp(nz(.35)[:len(z)],900,5000)*np.exp(-z*60)
            add(rev((lo if k%4==0 else .5*lo+.7*hi)*h,.5,.15),q,g,.15*(-1)**k)
        q+=.21;k+=1

# ================= SHAPIT SEHRA ki aawazein
SH=fx("camera/camera-shutter.mp3");FL=fx("camera/reporters-camera-flashes.mp3",1.)
def drip(g=1.,f=1.):          # TIP: kahani ka ishara (geela paon)
    q=S_(.5);fr=(1400+900*np.exp(-q*40))*f;y=np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-q*18)+.3*bp(nz(.5)[:len(q)],2000,8000)*np.exp(-q*120)
    return rev(nrm(y),1.4,.45,4500)*g
def tips(a,b,per=.75,g=.35,p0=0.,p1=0.):
    q=a;k=0
    while q<b:add(drip(1,1+.04*(k%3)),q,g*r.uniform(.85,1.05),p0+(p1-p0)*min(1,(q-a)/max(.1,b-a)));q+=per*r.uniform(.95,1.05);k+=1
def tipw(i,frag,nth=0,g=.5):add(drip(),wd(i,frag,nth)+.05,g)
def neigh(g=1.):
    q=S_(1.4);f=600+500*np.sin(np.pi*q/1.4)**.6+60*np.sin(2*np.pi*11*q);y=np.sin(2*np.pi*np.cumsum(f)/SR)*(.6+.4*np.sin(2*np.pi*23*q))*np.sin(np.pi*q/1.4)**.5
    return rev(nrm(bp(y+.3*np.sin(4*np.pi*np.cumsum(f)/SR),300,4000)),1.,.3)*g
def scream(s=2.2,g=1.):
    q=S_(s);f=500+300*np.sin(np.pi*q/s)-200*q/s;y=np.sin(2*np.pi*np.cumsum(f)/SR)+.6*bp(nz(s)[:len(q)],600,3000)
    return wet(nrm(y*np.sin(np.pi*q/s)**.4)*g,.9)
def rooster(g=1.):
    y=np.zeros(int(2.2*SR))
    for a,b,d in((.0,700,.18),(.22,900,.16),(.42,1000,.25),(.72,1150,.8)):
        q=S_(d);f=b*(1+.15*np.sin(np.pi*q/d))+40*np.sin(2*np.pi*30*q);x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*q/d)**.4;i=int(a*SR);y[i:i+len(x)]+=x
    return rev(nrm(bp(y,500,5000)),1.5,.35)*g
def snap(g=1.):return crack(g,.5)
def blow(g=1.):return nrm(bp(nz(.7),300,3000)*np.hanning(int(.7*SR)))*g
def cat(g=1.):
    q=S_(1.1);f=520+180*np.sin(np.pi*q/1.1);return rev(nrm(bp(np.sin(2*np.pi*np.cumsum(f)/SR)*(1+.5*np.sign(np.sin(2*np.pi*40*q))),400,3500)*np.sin(np.pi*q/1.1)**.6),.6,.2)*g
J={i for i,v in json.load(open("meta.json",encoding="utf-8"))["jhatka"].items() if v=="HAAN"}
# 0 JHALAK
tips(at("0.2")+1.2,end("0.2")+.4,.8,.42);tipw("0.2","tip",0,.6);tipw("0.2","tip",1,.6);sw(at("0.3"),.14,5);hb(at("0.4"),end("0.4"),.4)
CUE["s0"]=end("0.5")+.15;rise(CUE["s0"],2.2,.2);big(CUE["s0"],.8)
# 1 HAVELI
dhol(at("1.2")-.6,at("1.4")-.4,.18);add(knock(1.3),wd("1.4","is")-.25,.55)
add(BASS,at("1.10")-.2,.4);CUE["s1"]=wd("1.11","cheekh")-.05;add(neigh(),CUE["s1"],.6);big(CUE["s1"],.75);add(snap(),wd("1.11","rassi"),.35);tipw("1.11","geele",0,.45)
sw(at("1.14"),.12,5);add(WH,at("1.16")-.3,.15)
# 2 KOTHRI
steps(at("2.1"),end("2.1"),.42,.18);add(creak(1.2,150),at("2.5")+.5,.3);add(latch(),wd("2.5","khula"),.35);add(PAP,at("2.6"),.2)
tipw("2.7","tip",0,.75);CUE["lo0"]=end("2.7")+.1;add(BASS,at("2.8"),.35);sw(at("2.8"),.15,6);tips(at("2.8")+2,end("2.8"),.7,.18,.6,-.2)
add(SH,wd("2.12","camera")+.4,.4);CUE["s2"]=wd("2.12","ek",1)-.05 if "ek" in BY["2.12"]["ro"].lower() else at("2.13");CUE["s2"]=at("2.13")-.05;big(CUE["s2"],.95);hb(at("2.13")+1,end("2.13"),.45)
CUE["fl"]=at("2.14");add(FL,CUE["fl"],.5);add(HIT,CUE["fl"],.3)
# 3 MEHNDI
add(SH,wd("3.1","qainchi"),.25);add(latch(),wd("3.1","taala"),.3);add(MB,at("3.2")+2,.3)
for k in range(5):add(chirp(),at("3.4")+k*1.3,.05,.5)
add(BASS,at("3.6")+1,.35);sw(at("3.6"),.12,6)
dhol(at("3.8")-1,end("3.12")+.3,.3);tips(wd("3.8","tip"),end("3.10"),.82,.28,-.6,.5);add(drip(),end("3.10")-.2,.6)
add(BASS,at("3.11")+2,.4);CUE["lari"]=at("3.12")-.05;add(HIT,CUE["lari"],.35);add(WH,at("3.13")-.2,.2)
add(TK[:int(min(len(TK)/SR,end("3.26")-at("3.26"))*SR)],at("3.26"),.07);hb(at("3.27"),end("3.27"),.4);add(creak(.7,200),wd("3.27","khirka"),.35)
add(cat(),at("3.28")+.1,.4);add(MB,at("3.31")+1,.35);sw(at("3.31"),.16,6)
CUE["s3"]=at("3.32")-.05;big(CUE["s3"],.9);tips(at("3.32")+1,end("3.32"),.9,.25)
# 4 PARDE KE PEECHE
add(WH,at("4.1"),.25);add(WH,wd("4.1","murin"),.22);CUE["s4"]=at("4.3")-.05;rise(CUE["s4"],2.3,.25);big(CUE["s4"],1.)
hb(at("4.4"),end("4.4"),.45,.8);add(BASS,at("4.6")+2,.4);add(creak(1.5,110),wd("4.6","jhukne"),.35);CUE["subah0"]=at("4.7");add(rooster(),at("4.7")+.3,.4);add(splash(1.5),wd("4.7","paani"),.25)
# 5 CHAABI
add(BASS,at("5.4")+.5,.3);add(MB,at("5.6")+1,.25);add(BASS,at("5.11")+1.5,.3)
CUE["batti"]=at("5.12");tipw("5.12","tip",0,.6);tipw("5.12","tip",1,.6);x=bp(nz(1.),200,900)*(np.sin(2*np.pi*34*S_(1.))>0);add(nrm(x)*np.hanning(len(x)),CUE["batti"]-.3,.12)
tips(at("5.13"),end("5.15"),.75,.3,-.7,.7);CUE["s5"]=at("5.13")+.2;add(HIT,CUE["s5"],.35);add(DH,at("5.14"),.4);add(BASS,at("5.19")+2,.3)
# 6 AAG
fire(at("6.1")-.5,end("6.8")-2,.08);add(WH,wd("6.1","dal"),.25);CUE["cheekh"]=wd("6.2","cheekh")-.1;add(scream(2.4),CUE["cheekh"],.45)
add(TK[:int(4*SR)],at("6.5"),.06);for_=None
CUE["s6"]=at("6.8")-.05;big(CUE["s6"],.9)
# 7 KUAN
steps(at("7.1"),end("7.1")-1,.28,.25);add(BASS,at("7.2")+2,.45);hb(at("7.2"),end("7.3"),.45,.8)
add(snap(1.2),wd("7.4","toot"),.5);add(blow(),wd("7.4","laltain"),.3);CUE["lo1"]=wd("7.4","bujh");add(HIT,CUE["lo1"],.3)
add(DH,at("7.9")+2,.5);CUE["palta"]=at("7.10");add(BASS,end("7.10")+.3,.6)
CUE["sab"]=[end("7.10")+1.0+.8*k for k in range(3)]
for u in CUE["sab"]:add(BASS,u,.5);add(drip(),u,.4)
# 8 JHUKO BETA
add(creak(1.,180),wd("8.1","bandh"),.2);tips(wd("8.5","tip"),end("8.5")+1.5,.8,.4);hb(at("8.6"),end("8.10"),.42,.85);add(breath(1.8,.5,1.),at("8.9")+.5,.25)
CUE["khamosh"]=end("8.15")+.05;CUE["s7"]=at("8.16")-.05;big(CUE["s7"],1.);add(WH,at("8.16")+1,.25)
CUE["roshni"]=wd("8.19","roshni")-.1;add(fx("magic/magic-transition-sweep.mp3"),CUE["roshni"],.3);rise(CUE["roshni"]+2.5,2.5,.18)
CUE["khoon0"]=at("8.21b");add(scream(1.6),wd("8.21b","cheekh"),.5);add(crack(1.3,.6),wd("8.21b","haddi"),.6);add(knock(.9),wd("8.21b","gira"),.5)
CUE["khoon"]=at("8.21c")-.05;big(CUE["khoon"],1.);tips(at("8.21c")+1.5,end("8.21c")+.5,.6,.35)
CUE["raakh"]=at("8.23");add(fx("magic/fairy-magic-sparkle.mp3"),CUE["raakh"]+1,.2);add(WH,CUE["raakh"]+.5,.2)
for k in range(6):add(chirp(),wd("8.24","parinda")+.2+k*.25,.12,.3)
# 9 AAKHIR
for k in range(8):add(chirp(),at("9.1")+k*1.4,.05,-.4)
add(PAP,at("9.6"),.15);add(BASS,at("9.8"),.45);add(drip(),end("9.8")+.5,.45);CUE["end"]=end("9.9")

# ---- mahol (hawa, drone) + music
w=bp(r.normal(size=N),160,700);w*=.65+.35*np.sin(2*np.pi*t/7.3);w=nrm(w)
def seg(L_,f=.5):
    y=np.zeros(N)
    for a,b,g in L_:y=np.maximum(y,g*np.clip(np.minimum((t-a)/f+1e-9,(b-t)/f),0,1))
    return y
e=at;Q=CUE
wg=seg([(0,Q["s0"],.12),(e("2.1"),end("2.16"),.08),(e("3.26"),end("4.7"),.12),(e("5.12"),end("5.15"),.08),(e("6.1"),end("6.8"),.1),(e("7.1"),end("8.16"),.13),(e("8.19"),end("8.23"),.07)])
Lc+=w*wg;Rc+=np.roll(w,4000)*wg
dr=(np.sin(2*np.pi*52*t)+.7*np.sin(2*np.pi*55.3*t+.4)+.4*np.sin(2*np.pi*78*t))/2.1
dg=seg([(0,Q["s0"],.13),(e("1.10"),end("1.11"),.08),(e("2.5"),end("2.8"),.1),(e("2.12"),end("2.16"),.13),(e("3.4"),end("3.7"),.07),(e("3.11"),end("3.15"),.08),(e("3.31"),end("4.6"),.15),(e("5.12"),end("5.15"),.11),(e("6.7"),end("6.8"),.12),(e("7.1"),end("8.16"),.14),(e("9.7"),end("9.9"),.1)],.4);Lc+=dr*dg;Rc+=dr*dg
du=np.convolve(VO[::480],np.ones(40)/40,"same");du=np.interp(np.arange(N),np.arange(len(du))*480,1-.6*np.clip(du/.05,0,1))
def mus(f,a,b,g,fi=1.5,fo=1.2):
    x=load(P+"music/mixkit/"+f+".mp3");x/=np.sqrt((x**2).mean())/.12;n=int((b-a)*SR);k=int(2*SR)
    while len(x)<n:
        y=x.copy();z=np.zeros(len(x)+len(y)-k);z[:len(x)]=x;z[len(x)-k:len(x)]*=np.linspace(1,0,k);y[:k]*=np.linspace(0,1,k);z[len(x)-k:]+=y;x=z
    x=x[:n].copy();i,o=int(fi*SR),int(fo*SR);x[:i]*=np.linspace(0,1,i);x[-o:]*=np.linspace(1,0,o);s=int(a*SR);x=x[:N-s]*g;d=du[s:s+len(x)];Lc[s:s+len(x)]+=x*d;Rc[s:s+len(x)]+=x*d
mus("horror-piano",.3,Q["s0"]-.2,.35)
mus("mystery-fragments-of-bangkok",e("1.1")-.4,e("1.10"),.38);mus("dark-unforgiven",e("1.12"),end("1.17")+.6,.4)
mus("mystery-echoes",e("2.1")-.3,e("2.7"),.42);mus("dark-vampires-in-the-city",Q["s2"]+.3,end("2.16")+.6,.48,.4)
mus("sad-fallen",e("3.1"),e("3.4"),.36);mus("mystery-echoes",e("3.4"),end("3.7"),.42);mus("sad-fallen",e("3.16"),end("3.25")+.5,.4);mus("horror-piano",e("3.26"),Q["s3"]-.2,.4,1,.3);mus("dark-vampires-in-the-city",Q["s3"]+.2,end("4.6")+.6,.5,.3)
mus("mystery-fragments-of-bangkok",e("5.1"),e("5.11"),.4);mus("dark-unforgiven",e("5.11"),end("5.21")+.6,.44)
mus("mystery-echoes",e("6.1")-.3,e("6.5"),.4);mus("sad-fallen",e("6.5"),e("6.8")-.5,.38,1,.3)
mus("dark-vampires-in-the-city",e("7.1")-.2,e("7.10")-.5,.5,.4,.3);mus("sad-fallen",end("7.12")-1,e("8.5"),.42);mus("dark-unforgiven",e("8.5"),Q["khamosh"]-.1,.5,1,.15)
mus("sad-fallen",Q["roshni"]-.5,end("8.24")+1,.5,1.5,1.5);mus("horror-piano",e("9.1"),Q["end"]+2.5,.38,1.5,2)
