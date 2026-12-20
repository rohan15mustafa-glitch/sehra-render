"""Disclaimer card (5 sec) -> disclaimer.mp4. Laptop par chalta hai, halka."""
import subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
W,H=1920,1080;F="C:/Windows/Fonts/"
b=cv2.imdecode(np.fromfile("../nadi/src9/path.jpg",np.uint8),1);b=cv2.GaussianBlur(cv2.resize(b,(W,H)),(0,0),16).astype(np.float32)*np.float32((.3,.24,.24))
y,x=np.mgrid[0:H,0:W];b*=(1-.6*np.clip(np.hypot((x-W/2)/W*1.7,(y-H/2)/H*1.7),0,1))[...,None]
im=Image.fromarray(b.clip(0,255).astype(np.uint8)[...,::-1]);d=ImageDraw.Draw(im)
t=lambda s,y,f,z,c:d.text((W/2,y),s,font=ImageFont.truetype(f,z),fill=c,anchor="mm")
t("DISCLAIMER",270,"../../fonts/impact.ttf",104,(214,34,28));d.line((760,350,1160,350),fill=(150,28,24),width=4)
t("Yeh video sirf ENTERTAINMENT ke liye hai.",452,F+"segoeuib.ttf",58,(246,240,228))
for i,s in enumerate(("Is ki kahani aur kirdar lok kathaon aur khayal par mabni hain.","Kisi shakhs, mazhab, qaum ya jagah ko nuqsan pahunchana hamara maqsad nahi.","Kamzor dil wale aur bachay yeh video na dekhein.")):t(s,560+i*66,F+"segoeui.ttf",42,(212,206,196))
t("This video is for entertainment purposes only.",800,F+"segoeui.ttf",36,(150,146,140))
im.save("disclaimer.png")
D=5
subprocess.run(["ffmpeg","-y","-v","error","-loop","1","-framerate","24","-t",str(D),"-i","disclaimer.png","-f","lavfi","-t",str(D),"-i","anoisesrc=c=brown:r=48000:a=.5:seed=4,lowpass=f=420,volume=.22","-f","lavfi","-t",str(D),"-i","aevalsrc=.07*sin(2*PI*55*t)+.05*sin(2*PI*58.3*t):s=48000",
"-filter_complex",f"[0:v]fade=in:0:10,fade=out:st={D-.5}:d=0.45,format=yuv420p[v];[1:a][2:a]amix=2:normalize=0,afade=in:st=0:d=0.6,afade=out:st={D-.7}:d=0.7,aformat=channel_layouts=stereo[a]","-map","[v]","-map","[a]","-r","24","-c:v","libx264","-crf","18","-c:a","aac","-b:a","192k","disclaimer.mp4"],check=True)
