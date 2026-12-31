import sys, os, subprocess, json, numpy as np
os.environ['NUMBA_NUM_THREADS']='1'
from math import sin,cos,exp,pi,radians
from multiprocessing import Pool
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
import art
from teaser_ha_ha import text,left,right,F,hx,clamp,ease,W,H,FPS,DUR,N,K,Y,T,C,P
WH=hx('#ffffff'); ML=lambda s,n='modak':F(n,1000).getlength(s)/1000
LOOK,POP=.5,5.0; BLINKS=(6.9,8.6); INFO,FREE=7.35,7.85
_x=lambda j:(1080-ML('look')*444)/2+ML('look'[:j+1])*444-ML('look'[j])*222
BALL=((2.95,-90),(3.2,_x(0)-8),(3.45,_x(1)),(3.7,_x(2)),(3.95,_x(3)-48),(4.22,1170)); S,CX,CY=.985,540.,873.3
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); Y0,Y1=250,1300
X=(xx[Y0:Y1]-CX)/S; Yy=(yy[Y0:Y1]-CY)/S; U=X/600; AU=np.minimum(np.abs(U),1)
TOP=-330*np.clip(1-AU**2.1,0,1)**.85; BOT=290*np.clip(1-AU**2.0,0,1)**.95; CL=BOT*.6
_t=np.linspace(0,1,400); _bx=(1-_t)**3*-640+3*(1-_t)**2*_t*-402+3*(1-_t)*_t**2*-222; _by=(1-_t)**3*6+3*(1-_t)**2*_t*-250+3*(1-_t)*_t**2*-405+_t**3*-405
CRE=np.interp(np.abs(X)*-1,_bx,_by).astype(np.float32)
_r=np.random.default_rng(6); f1=gaussian_filter(_r.standard_normal(1440),2.2,mode='wrap'); f1/=f1.std(); f2=gaussian_filter(_r.standard_normal(1440),5,mode='wrap'); f2/=f2.std()
def key(t,ks):
    v=ks[0][1]
    for t0,b,d in ks[1:]:
        if t>=t0: e=ease((t-t0)/d); v=tuple(p+(q-p)*e for p,q in zip(v,b)) if isinstance(b,tuple) else v+(b-v)*e
    return v
def openness(t):
    if t<POP:
        o=key(t,((0,0.),(1.25,.26,.14),(2.32,0.,.10),(2.78,.44,.14),(4.25,0.,.08)))
        if t>4.4: o=max(o,.05*clamp((t-4.4)/.5)*abs(sin(t*47)))
        return o
    z=t-POP; o=1+.17*exp(-z/.16)*cos(z*21) if z>.02 else .75
    for b in BLINKS: o*=1-exp(-((t-b)/.05)**4)
    return o
def ball(t):
    if not BALL[0][0]<t<BALL[-1][0]: return None
    for (a,x0),(b,x1) in zip(BALL,BALL[1:]):
        if a<=t<=b:
            u=(t-a)/(b-a); top=lambda x:1174 if x in(BALL[2][1],BALL[3][1]) else 1111; y0,y1=top(x0),top(x1); return x0+(x1-x0)*u,y0+(y1-y0)*u-105*4*u*(1-u)
def gaze(t):
    g=key(t,((0,(0.,110.)),(1.42,(-250.,115.),.09),(1.86,(255.,115.),.09),(2.5,(-200.,130.),.1)))
    b=ball(min(max(t,2.96),4.2)) if 2.9<t<4.4 else None
    if b: g=(float(np.clip((b[0]-540)*.52,-290,290)),128+.12*(b[1]-1120))
    if t>=POP: g=key(t,((0,(0.,-5.)),(5.5,(-265.,5.),.09),(5.88,(275.,0.),.09),(6.26,(15.,-105.),.09),(6.66,(30.,78.),.10),(7.42,(-190.,112.),.09),(7.92,(230.,108.),.09),(8.6,(30.,78.),.05)))
    return g
pupil=lambda t:key(t,((0,.40),(2.95,.50,.5),(POP,.20,.04),(5.4,.34,.4),(6.66,.40,.3)))
def lashes(o,shake):
    """same twelve-ish lashes as the poster; closing foreshortens them and folds them down over the lid edge"""
    im=Image.new('L',(W*2,(Y1-Y0)*2),0); d=ImageDraw.Draw(im); n=13; s=float(np.interp(o,[0,.3,.62,1,1.2],[-.80,-.42,.30,1,1.12])); k=float(sm(.45,1.,o))
    for i in range(n):
        u=(i+.5)/n*2-1; x=u*560; tp=-330*max(0,1-abs(u)**2.1)**.85; bt=290*max(0,1-u*u)**.95; edge=.6*bt+(tp-.6*bt)*o; yo=10+tp-60*(1-u*u)+(o-1)*300*(1-u*u)*(o>1); rt=edge+(yo-edge)*k; a=-pi/2+u*.85; l=165-40*abs(u); w=22
        a2=a+u*.25; hx_=1+.25*(1-abs(s)); tx,ty=x+l*cos(a2)*hx_+shake*sin(i*2.3),rt+l*sin(a2)*s; m=(l*.5*cos(a),l*.5*sin(a)*s); r=26*(1 if s>0 else -.25)
        q=lambda p0,c,p1:[((1-v)**2*p0[0]+2*v*(1-v)*c[0]+v*v*p1[0],(1-v)**2*p0[1]+2*v*(1-v)*c[1]+v*v*p1[1]) for v in np.linspace(0,1,14)]
        pts=q((x-w,rt+r),(x-w*.4+m[0],rt+m[1]),(tx,ty))+q((tx,ty),(x+w*1.6+m[0],rt+m[1]),(x+w,rt+r)); d.polygon([((CX+p*S)*2,(CY+q_*S-Y0)*2) for p,q_ in pts],fill=255)
    return np.asarray(im.resize((W,Y1-Y0),Image.BOX),np.float32)/255,s
def eye(fr,t):
    o=openness(t); (ix,iy),p=gaze(t),pupil(t); sh=5*sin(t*83)*clamp((t-4.35)/.5)*(t<POP); reg=fr[Y0:Y1]
    top=CL+(TOP-CL)*o; bot=CL+(BOT-CL)*min(1.06,o**.6); x,y=X-sh,Yy; op=float(sm(0,1,o)); cre=6+(CRE-6)*(.62+.38*min(op,1)+max(0,o-1)*.5)
    lay=lambda a,c:reg.__iadd__((c-reg)*a[...,None]); la,s=lashes(o,sh*1.5)
    if s>0: lay(la,C)
    lay(np.clip((y-cre)*.8+.5,0,1)*np.clip((top+2-y)*.8+.5,0,1)*(np.abs(X)<640),P)
    M=(y>top)&(y<bot)&(AU<1); lay(np.clip((y-top)*.8+.5,0,1)*np.clip((bot-y)*.8+.5,0,1)*(AU<1),WH)
    lum=1.0-.55*AU**2.6-.85*np.exp(-np.maximum(y-top,0)/46)-.30*np.exp(-np.maximum(bot-y,0)/22)
    R=248; dx,dy=x-ix,y-iy; r=np.hypot(dx,dy)/R; a=((np.arctan2(dy,dx)/(2*np.pi)+.5)*1440).astype(int)%1440
    I=.40+.20*f1[a]+.55*np.exp(-((r-(p+.16))/.10)**2)*(1+.4*f2[a])+.42*np.clip(dy/R,-1,1)-.95*sm(.84,.99,r)-.7*np.exp(-np.maximum(y-top,0)/70); I=np.where(r<p+.018*f2[a],-.1,I); lum=np.where(r<1,I,lum-.35*np.exp(-np.maximum(r-1,0)/.05))
    hx0,hy0=30+.6*(ix-30),78+.6*(iy-78); lum=np.where((np.hypot((x-hx0+88)/62,(y-hy0+96)/50)<1)|(np.hypot((x-hx0-92)/24,(y-hy0-100)/19)<1),1.05,lum)
    for s_,y0,k in ((-1,60,.10),(-1,-10,-.05),(1,30,-.08),(1,110,.06)):
        for j,(q,le) in enumerate(((0,210),(14,120))): V=s_*x; b=y-y0-q*2-k*(540-V)-9*np.sin((540-V)/19+j*2); lum-=.75*np.exp(-(b/2.6)**2)*(V>540-le)*(V<560)
    lid=(y>=cre)&(y<=top)&(np.abs(X)<625); sp=np.maximum(top-cre,1); v=(y-cre)/sp; cl=1-min(1,op*1.3)
    dark=np.where(M,1-lum,np.where(lid&(cl>.02),cl*(.62*np.exp(-v*sp/26)+.50*sm(.55,1.05,v)*(.4+.6*AU)+.30*AU**3),0)); mask=(M|(lid&(cl>.02)))
    lay(art.screen(np.clip(dark,0,1).astype(np.float32),mask.astype(np.float32),7.5,radians(22),.76,.7),C)
    if s<=0: ln=np.clip(7*cl-np.abs(y-top)+.5,0,1)*(AU<.985); lay(ln,C); lay(la,C)
    return CY+S*(6+(-405-6)*(.62+.38*min(op,1)))
def frame(i):
    t=i/FPS; fr=np.empty((H,W,3),np.float32); fr[:]=P; z=t-POP
    if z>=-1e-6: r=420+9000*z; fr[:]=WH if r>1500 else fr; a=np.clip(r-np.hypot(xx-CX,yy-CY),0,1) if r<=1500 else None; fr=fr if a is None else fr+(WH-fr)*a[...,None]
    if z<.9 :                                      # "Don't" sits on the lid until the lashes throw it off
        sD=int(984/ML('Don’t')); bl=min(566,CY+S*(6-411*(.62+.38*float(sm(0,1,openness(min(t,POP-.04))))))-26); shk=4*sin(t*71)*clamp((t-4.4)/.5)*(z<0); q=max(z,0)
        text(fr,'Don’t',sD,540+shk+260*q,bl-.741*sD,C,ang=120*q,dy=-3100*q+700*q*q)
    apex=eye(fr,t)
    # the word underneath
    if t>=LOOK-1e-6:
        wd='look' if z<.05 else 'Look'; sz=444; x=43 if wd=='Look' else (1080-ML('look')*444)/2; q=t-LOOK; pop=1+.25*exp(-q/.05)
        for j,ch in enumerate(wd):
            dy=0
            for h,(tb,bx) in enumerate(BALL[1:5]):
                if h==j and t>=tb: dy+=22*exp(-(t-tb)/.07)*cos((t-tb)*26)
            sx=sy=pop; 
            if z>=0: v=z-j*.03; dy+=-150*4*(v/.32)*(1-v/.32) if 0<v<.32 else (12*exp(-(v-.32)/.06)*cos((v-.32)*30) if v>=.32 else 0)
            cx=x+ML(wd[:j+1])*sz-ML(ch)*sz/2+3*sin(t*77+j)*clamp((t-4.4)/.5)*(z<0); cx=540+(cx-540)*pop; text(fr,ch,sz,cx,1484-.741*sz,T,dy=dy,sx=sx,sy=sy)
    b=ball(t)
    if b:
        bx,by=b; R=66; x0,x1,y0,y1=max(0,int(bx-R-8)),min(W,int(bx+R+8)),int(by-R-8),int(by+R+8)
        if x1>x0+2: u,v=(xx[y0:y1,x0:x1]-bx)/R,(yy[y0:y1,x0:x1]-by)/R; r=np.hypot(u,v); L=np.clip(-.55*u-.55*v+.62*np.sqrt(np.clip(1-r*r,0,1)),0,1); reg=fr[y0:y1,x0:x1]; reg+=(Y-reg)*np.clip((1-r)*R+.5,0,1)[...,None]; ink=art.screen(np.clip(.74-L*1.15,0,1).astype(np.float32),(r<1).astype(np.float32),7.5,radians(22),.76,.7); reg+=(C-reg)*ink[...,None]
    te=t-BLINKS[0]-.03
    if te>=0:
        q=ease(te/.25); left(fr,'Tallow Street Hall',48,48,262,C,'modak',q,-20*(1-q)); right(fr,'1 to 30 April',42,1032,262,C,'asap7',q,-20*(1-q))
        q=ease((t-INFO)/.25); left(fr,'Forty photographs, one street',54,48,1562,C,'asap7',q,20*(1-q)) if q>0 else 0; q=ease((t-INFO-.15)/.25); left(fr,'Tuesday to Sunday, 10 to 6.',39,48,1616,C,'asap5',q,20*(1-q)) if q>0 else 0
        if t>=FREE-1e-6: right(fr,'Free',128,1032,1607,C,'modak',1.,0,1+.4*exp(-(t-FREE)/.06))
    k=16*exp(-z/.09)*cos(z*75) if z>=-1e-6 else 0
    if abs(k)>.6: fr=fr[np.clip(np.arange(H)-int(k),0,H-1)]
    return np.uint8(np.clip(fr,0,255)).tobytes()
def audio(path,sr=48000):
    from scipy.signal import butter,sosfilt,fftconvolve
    import scipy.io.wavfile as wv
    n=int(sr*DUR); x=np.arange(n)/sr; dry=np.zeros(n); wet=np.zeros(n); g=np.random.default_rng(5); fl=lambda k,c,s:sosfilt(butter(2,c,k,fs=sr,output='sos'),s); tt=lambda d:np.arange(int(d*sr))/sr
    def add(s,at,v,w=.25):
        i=int(at*sr); m=min(len(s),n-i); dry[i:i+m]+=v*s[:m]; wet[i:i+m]+=v*w*s[:m]
    def pizz(f,d=.6): q=tt(d); return np.tanh(1.5*(np.sin(2*np.pi*f*q)+.6*np.sin(4*np.pi*f*q)*np.exp(-q/.1)+.35*np.sin(6*np.pi*f*q)*np.exp(-q/.05)))*np.exp(-q/.16)*np.minimum(1,q/.003)
    def wood(f): q=tt(.15); return np.sin(2*np.pi*f*q)*np.exp(-q/.022)+.4*np.sin(2*np.pi*f*2.7*q)*np.exp(-q/.009)
    def xyl(f): q=tt(.5); return (np.sin(2*np.pi*f*q)+.35*np.sin(2*np.pi*f*3.93*q)*np.exp(-q/.02))*np.exp(-q/.12)*np.minimum(1,q/.001)
    def shutter():                                   # two curtain clicks and a little spring
        q=tt(.16); c=lambda at:np.where(q>=at,np.exp(-np.maximum(q-at,0)/.006),0); return fl('band',[900,7000],g.standard_normal(len(q)))*(c(.0)+.8*c(.065))*1.6+.25*np.sin(2*np.pi*2100*q)*np.exp(-q/.03)
    def slide(a,b,d): q=tt(d); return np.sin(2*np.pi*np.cumsum(a*(b/a)**(q/d))/sr)*np.minimum(1,q/.015)*np.minimum(1,(d-q)/.02)
    E=82.41
    for at,s_ in ((.0,0),(.5,3),(1.0,5),(1.5,6),(2.0,5),(2.5,3),(3.0,0),(3.5,3),(4.0,5)): add(pizz(E*2**(s_/12)),at+.01,.75)                       # tiptoe
    for at in (.25,.75,1.25,1.75,2.25,2.75,3.25,3.75): add(wood(1350),at,.12)
    add(wood(620),LOOK,.4); add(slide(420,620,.13),1.25,.22); add(wood(980),1.44,.45); add(wood(1180),1.88,.45); add(slide(620,330,.12),2.31,.22); add(slide(400,700,.14),2.78,.24)
    for (at,_),f in zip(BALL[1:5],(523.25,659.26,783.99,1046.5)): add(xyl(f),at,.5)
    add(slide(700,240,.13),4.23,.3); add(wood(420),4.33,.5)
    q=tt(POP-4.42-.03); r=q/q[-1]; add(np.sin(2*np.pi*np.cumsum(180+420*r**2)/sr)*(.55+.45*np.sin(2*np.pi*17*q))*r**1.3*np.minimum(1,(q[-1]-q)/.02),4.42,.95); add(fl('high',3000,g.standard_normal(len(q)))*r**3*.25*np.minimum(1,(q[-1]-q)/.02),4.42,.5)
    q=tt(.9); add(np.sin(2*np.pi*np.cumsum(190*(1+1.1*np.exp(-q/.07))*(1+.22*np.exp(-q/.3)*np.sin(2*np.pi*15*q)))/sr)*np.exp(-q/.26),POP,.7)              # boing
    q=tt(.5); add(np.tanh(2.2*np.sin(2*np.pi*(60*q+3*(1-np.exp(-q/.03))))*np.exp(-q/.13)),POP,.8); q=tt(1.4); add(fl('high',5000,g.standard_normal(len(q)))*np.exp(-q/.35),POP,.28)
    for f in (261.63,329.63,392.,523.25,659.26): q=tt(1.3); add(sum(np.sin(2*np.pi*f*h*q)/h**1.4 for h in (1,2,3,4))*np.exp(-q/.45)*np.minimum(1,q/.008),POP,.17,.5)
    for at,f in ((5.53,783.99),(5.91,987.77),(6.29,1318.5),(6.69,1046.5)): add(xyl(f),at,.42)
    C2=130.81
    for j,s_ in enumerate((0,7,9,7,0,4,7,12)): add(pizz(C2*2**(s_/12)),5.5+j*.38,.6)
    for b in BLINKS: add(shutter(),b-.03,1.1,.3)
    for at,f in ((INFO,659.26),(INFO+.15,783.99),(FREE,1046.5)): add(xyl(f),at,.45)
    for f in (C2,261.63,329.63,392.,523.25): add(xyl(f),8.95,.24,.6)
    add(pizz(C2,1.),8.95,.6)
    k=tt(1.); out=[]
    for _ in 'LR': ir=fl('low',6000,g.standard_normal(len(k)))*np.exp(-k/.2); ir/=np.sqrt((ir**2).sum()); out.append(dry+fftconvolve(wet,ir)[:n])
    o=np.tanh(np.stack(out,1)*.9)*np.minimum(1,(DUR-x)/.3)[:,None]; wv.write(path,sr,np.int16(o/np.abs(o).max()*.7*32000))
def mix(video,out):
    o=subprocess.run(['ffmpeg','-hide_banner','-i','look.wav','-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr
    q=json.loads(o[o.rindex('{'):o.rindex('}')+1]); gain=min(-14-float(q['input_i']),-1.8-float(q['input_tp'])); print('measured',q['input_i'],'gain',round(gain,1))
    print('mix',subprocess.run(['ffmpeg','-y','-loglevel','error','-i',video,'-i','look.wav','-map','0:v','-map','1:a','-c:v','copy','-af',f'volume={gain}dB,alimiter=limit=0.78:level=false:attack=1:release=40','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-t',str(DUR),out]).returncode)
if __name__=='__main__':
    if sys.argv[1]=='still':
        ts=[0,.7,1.33,1.6,2.1,2.4,2.9,3.3,3.7,4.1,4.7,5.0,5.07,5.2,5.7,6.4,6.87,9.9]; w,h=300,533
        with Pool(4) as p: R=p.map(frame,[int(round(q*FPS)) for q in ts],chunksize=1)
        c=Image.new('RGB',(6*w+50,3*h+20),'#888')
        for i,b in enumerate(R): c.paste(Image.frombytes('RGB',(W,H),b).resize((w,h),1),((i%6)*(w+10),(i//6)*(h+10)))
        c.save('look-sheet.png'); Image.frombytes('RGB',(W,H),R[-1]).save('look-last.png')
    elif sys.argv[1]=='audio': audio('look.wav')
    elif sys.argv[1]=='mix': mix('look-silent.mp4',sys.argv[2])
    else:
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','look-silent.mp4'],stdin=subprocess.PIPE)
        with Pool(4) as p:
            for b in p.imap(frame,range(N),chunksize=4): ff.stdin.write(b)
        ff.stdin.close(); print('ffmpeg',ff.wait())
