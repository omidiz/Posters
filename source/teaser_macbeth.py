import sys, os, subprocess, json, numpy as np
os.environ['NUMBA_NUM_THREADS']='1'
from math import sqrt,atan2,cos,sin,exp,floor,pi
from numba import njit
from functools import lru_cache
from multiprocessing import Pool
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.interpolate import PchipInterpolator as Pch
import art
from teaser_ha_ha import text,left,right,F,hx,clamp,ease,W,H,FPS,DUR,N,K,Y,T
WH=hx('#ffffff')
BEATS=(.5,1.5,2.5,3.5); BLOOD,CUT,MAC,BETH,CROWN=4.5,5.9,6.0,6.5,7.0
@njit(cache=True)
def crown(w,h,cx,cy,sc,th,spin,Lx,Ly,Lz,I):
    """crown as a flared ring seen from just above, turned by spin, tilted by th, lit in page space"""
    lum=np.zeros((h,w),np.float32); mask=np.zeros((h,w),np.float32); n=8; s,c=.30,.954; ct,st=cos(th),sin(th)
    hx_,hy_,hz_=Lx,Ly,Lz+1; q=sqrt(hx_*hx_+hy_*hy_+hz_*hz_); hx_/=q; hy_/=q; hz_/=q
    def lit(a,b,z,am,d,sp,p):
        nx=ct*a-st*b; ny=st*a+ct*b; q=sqrt(nx*nx+ny*ny+z*z)+1e-9
        return am+d*max(0.,(nx*Lx+ny*Ly+z*Lz)/q)**1.1+sp*max(0.,(nx*hx_+ny*hy_+z*hz_)/q)**p
    def Hf(p): return 170+250*abs(((p*n/(2*pi)+.5)%1)*2-1)**1.35
    bx=np.zeros(n); by=np.zeros(n); bc=np.zeros(n); RR=330+.17*420
    for k in range(n):
        p=(2*k+1)*pi/n-spin; bx[k]=RR*sin(p); by[k]=cos(p)*RR*s-438*c; bc[k]=cos(p)
    for j in range(h):
        for i in range(w):
            dx,dy=i-cx,j-cy; x=(ct*dx+st*dy)/sc; y=(-st*dx+ct*dy)/sc-180; v=0.; m=False
            if abs(x)>450 or y>120 or y<-560: continue
            for side in (-1,1):
                hh=100.; R=330.; cp=0.
                for _ in range(25):
                    R=330+.17*hh; cp=sqrt(max(0.,1-(x/R)**2))*side; hh=.5*hh+.5*min(600.,max(-50.,(cp*R*s-y)/c))
                R=330+.17*hh; ph=atan2(x/R,cp)+spin
                if abs(x)<R and 0<hh<Hf(ph):
                    m=True
                    if side<0:
                        u=min(1.,max(0.,(200-hh)/180)); u=u*u*(3-2*u); v=.30-.35*(x/R)*(Lx/.61)-.30*u
                    else:
                        v=lit(x/R,.10,cp,.14,1.,.5,24); e=Hf(ph)-hh; v-=.85*exp(-((e-20)/4.5)**2)
                        for e0 in (14.,112.): v+=-.95*exp(-((hh-e0)/4.5)**2)+.35*exp(-((hh-e0+10)/5)**2)
                        jj=floor(ph*n/pi+.5); a=(ph-jj*pi/n)*R; bh=hh-63
                        J=(abs(a)+abs(bh))/34 if jj%2==0 else sqrt(a*a+bh*bh)/16
                        if hh<112:
                            if J<1: v=.05 if a-bh<0 else .55
                            elif J<1.25: v=1.05
                            elif J<1.42: v=0.
                        a2=ph*n/(2*pi)+.5; a2=(a2-floor(a2+.5))*2*pi/n*R; r2=sqrt(a2*a2+(hh-235)**2)/24
                        if r2<1: v=.02
                        elif r2<1.3: v=1.05
                for k in range(n):
                    if (bc[k]>0)==(side>0):
                        sp_=bx[k]/RR; x2,y2=(330+.17*318)*sp_,(330+.17*318)*bc[k]*s-318*c; ex,ey=x2-bx[k],y2-by[k]; f=((x-bx[k])*ex+(y-by[k])*ey)/(ex*ex+ey*ey)
                        if 0<f<1:
                            g=((x-bx[k])*ey-(y-by[k])*ex)/sqrt(ex*ex+ey*ey)/(5.5+4*f)
                            if abs(g)<1 and not m: v=lit(-g if ey>0 else g,0.,sqrt(1-g*g),.05,.9,.4,24); m=True
                        r=27.5+2.5*max(-1.,min(1.,bc[k]*2.6)); X=(x-bx[k])/r; Y_=(y-by[k])/r; q=X*X+Y_*Y_
                        if q<1: v=lit(X,Y_,sqrt(1-q),0.,1.,.6,30)*(.875+.125*max(-1.,min(1.,bc[k]*2.6))); m=True
                        elif q<1.35 and m: v-=.6
            if m: mask[j,i]=1; lum[j,i]=max(0.,v)*I
    return lum,mask
LT=np.array([-.55,-.55,.62]); LT/=np.linalg.norm(LT)
SPIN=Pch([0,4.5,6,6.5,7.0,7.7,10],[-pi-3.1,-pi-.95,-pi,-1.5,-.32,0,0])
def pose(t):
    if t<MAC: return 540,560+6*sin(t*1.3),.83,0.,float(SPIN(t))
    u=min(1,(t-MAC)/(CROWN-MAC)); hop=228*4*u*(1-u); z=t-CROWN
    tilt=-15*sin(pi*min(1,u*1.25))*(u<.8)+13*max(0,(u-.8)/.2) if z<0 else 13+7.5*exp(-z/.28)*sin(z*17)
    b=26*exp(-z/.12)*abs(sin(z*12)) if z>0 else 0
    return 540-20*u,560+15*u-hop-b,.83+(.719-.83)*u,np.deg2rad(tilt),float(SPIN(t))
def light(t):
    k=clamp((t-.2)/3.6); k=k*k*(3-2*k); a=np.array([.93,-.30,-.05])*(1-k)+LT*k+np.array([0,0,.5])*k*(1-k)
    f=.03*sin(t*7.3)+.025*sin(t*11.9+1)+.015*sin(t*23.); a=a+np.array([f*.8,f*.5,0]); a/=np.linalg.norm(a)
    I=.62+.38*clamp(t/3.8)+f*1.2
    for b in BEATS: I+=.16*exp(-max(0,t-b)/.18)*(t>=b)
    return a,I*(1 if t<9.9 else 1)
def draw_crown(fr,t):
    cx,cy,sc,th,sp=pose(t); L,I=light(t); R=560*sc
    x0,x1,y0,y1=max(0,int(cx-R)),min(W,int(cx+R)),max(0,int(cy-R)),min(H,int(cy+R)); y1=max(y1,y0+2)
    lum,m=crown(x1-x0,y1-y0,cx-x0,cy-y0,sc,th,sp,L[0],L[1],L[2],I)
    g=gaussian_filter(m,.9); ink=art.screen(np.clip(1-lum,0,1).astype(np.float32),(g>.5).astype(np.float32),6.6,np.deg2rad(20),.76,.72)
    k=clamp((t-BLOOD)/.5); o=(int(round(6*k)),int(round(5*k))); base=np.zeros_like(g); q=np.clip((g-.5)*2.6+.5,0,1); base[o[1]:,o[0]:]=q[:q.shape[0]-o[1],:q.shape[1]-o[0]]
    if k<=0: base=np.clip((gaussian_filter(m,1.2)-.72)*3+.5,0,1)          # on black, no sliver of gold round the dark edge
    reg=fr[y0:y1,x0:x1]; reg+=(Y-reg)*base[...,None]; reg+=(K-reg)*ink[...,None]
# the line from the play, justified like a title page
@lru_cache(None)
def stack():
    out=[]; words=('Something','wicked','this way','comes'); hs=[]
    for w_ in words:
        b=F('modak',1000).getbbox(w_,anchor='ls'); s=984/(b[2]-b[0])*1000; hs.append((w_,s,b))
    tot=sum((b[3]-b[1])*s/1000 for _,s,b in hs); k=min(1,(800-3*20)/tot); y=838+(800-60-tot*k)/2
    for w_,s,b in hs: s=int(s*k); out.append((w_,s,y-b[1]*s/1000,b)); y+=(b[3]-b[1])*s/1000+20
    return out
D=[(70,46,.62,0.),(196,34,.30,.10),(318,58,.95,.02),(452,30,.20,.16),(566,50,.55,.06),(690,38,1.10,.0),(806,62,.42,.08),(930,34,.82,.03),(1034,48,.25,.12)]
def blood(fr,t):
    u=(t-BLOOD)/(CUT-BLOOD-.12)
    if u<=0: return
    if u>=1.12: fr[:]=T; return
    yy,xx=np.mgrid[0:H//2,0:W//2].astype(np.float32)*2; front=-420+2500*clamp(u)**1.9
    if u>1: front+=2500*(u-1)*2
    f=yy-front+14*np.sin(xx/97.)+9*np.sin(xx/41.+1); k=46.
    for x,w_,l,d in D:
        e=front+60+l*620*clamp((u-d)*1.5)**.8; dy=np.maximum(yy-e,0); r=w_*(1+.22*np.exp(-((yy-e)/70)**2)); s=np.hypot(xx-x,dy)-r
        h_=np.clip(.5+.5*(s-f)/k,0,1); f=s*(1-h_)+f*h_-k*h_*(1-h_)
    f=np.asarray(Image.fromarray(f).resize((W,H),Image.BILINEAR)); a=np.clip(.5-f,0,1); fr+=(T-fr)*a[...,None]
def drop(fr,t):                                   # one drop gathers on the rim and falls through the line
    q=t-3.5
    if not 0<q<1.25: return
    x=545; y0=773+6*sin(t*1.3); g=ease(q/.5); fall=max(0,q-.5); y=y0+14*g+1900*fall**2; r=17*g; st_=1+min(1.6,fall*4)
    yy,xx=np.mgrid[0:H,x-40:x+40].astype(np.float32); d=np.where(yy<y,np.hypot((xx-x)*(1+np.clip((y-yy)/(r*1.3*st_+1e-3),0,2)*.9),(yy-y)/(1.6*st_)),np.hypot(xx-x,yy-y))-r
    a=np.clip(.5-d,0,1); reg=fr[:,x-40:x+40]; reg+=(T-reg)*a[...,None]
def frame(i):
    t=i/FPS; fr=np.empty((H,W,3),np.float32); fr[:]=K
    if t<CUT:
        for (w_,s,base,b),t0 in zip(stack(),BEATS):
            q=t-t0
            if q>=-1e-6: a=ease((q+.04)/.35); left(fr,w_,s,540-(b[0]+b[2])/2*s/1000,base,WH,'modak',a,0,1+.07*exp(-q/.10))
        drop(fr,t); blood(fr,t)
    else: fr[:]=T
    if t>=BETH-.1:                                 # the title is hammered up from below
        u=clamp((t-BETH+.1)/.1); z=t-BETH; left(fr,'beth',470,48,1482+900*(1-u)**1.5-(16*exp(-z/.06)*cos(z*30) if z>0 else 0),WH,'modak')
    draw_crown(fr,t)
    if t>=MAC-.1:
        u=clamp((t-MAC+.1)/.1); z=t-MAC; z2=t-BETH; z3=t-CROWN; dy=1200*(1-u)**1.5
        if z>0: dy-=20*exp(-z/.06)*cos(z*30)
        if z2>0: dy-=12*exp(-z2/.06)*cos(z2*34)
        if z3>0: dy+=12*exp(-z3/.07)*cos(z3*30)
        left(fr,'Mac',548,48,1140+dy,WH,'modak')
    te=t-7.35
    if te>0:
        r=lambda d:ease((te-d)/.4); q=r(0); left(fr,'Tallow Street Hall',48,48,262,WH,'modak',q,-24*(1-q)); right(fr,'2 to 11 December',42,1032,262,WH,'asap7',q,-24*(1-q))
        q=r(.2); left(fr,'Ninety minutes, from 7.30',54,48,1562,WH,'asap7',q,24*(1-q)); q=r(.35); left(fr,'No interval, no mercy.',39,48,1616,WH,'asap5',q,24*(1-q)); q=r(.5); right(fr,'$14',128,1032,1607,WH,'modak',q,24*(1-q))
    k=sum(a*exp(-(t-b)/.07) for a,b in ((13,MAC),(11,BETH),(8,CROWN)) if t>=b)
    if k>.6: fr=fr[np.clip(np.arange(H)-int(k*cos(t*190)),0,H-1)]
    return np.uint8(np.clip(fr,0,255)).tobytes()
def audio(path,sr=48000):
    from scipy.signal import butter,sosfilt,fftconvolve
    import scipy.io.wavfile as wv
    n=int(sr*DUR); x=np.arange(n)/sr; dry=np.zeros(n); wet=np.zeros(n); g=np.random.default_rng(3); fl=lambda k,c,s:sosfilt(butter(2,c,k,fs=sr,output='sos'),s); tt=lambda d:np.arange(int(d*sr))/sr
    def add(bus,s,at,v): i=int(at*sr); m=min(len(s),n-i); bus[i:i+m]+=v*s[:m]
    def thud(f,d): q=tt(.5); return np.tanh(2.4*np.sin(2*np.pi*(f*q+2.2*(1-np.exp(-q/.03))))*np.exp(-q/d))+.12*fl('low',900,g.standard_normal(len(q)))*np.exp(-q/.02)
    for b in (*BEATS,4.5): add(dry,thud(58,.10),b,.55); add(dry,thud(66,.07),b+.27,.32); add(wet,thud(58,.10),b,.25)
    saw=lambda f:sum(((x*f*(1+d))%1)*2-1 for d in (-.004,.0,.0035))/3
    env=np.interp(x,[0,.8,4.5,5.85,5.9,7,7.6,9.2,10],[.25,.5,.75,1,0,0,.45,.35,0]); dr=fl('low',420,saw(73.42)+.7*saw(110)+.35*saw(155.56)*(x<6)); dry+=.20*dr*env
    wind=fl('band',[350,900],g.standard_normal(n))*(.6+.4*np.sin(2*np.pi*.23*x+1)); dry+=.10*wind*np.interp(x,[0,1,5.85,5.9,10],[.5,1,1,0,0])
    ri=np.clip((x-BLOOD)/(CUT-BLOOD),0,1)*(x<CUT); gl=1+.12*ri; ph=lambda f:np.cumsum(f*gl)/sr
    st_=sum((ph(f)%1)*2-1 for f in (587.3,622.3,659.3,880,932.3)); dry+=.25*fl('high',400,fl('low',4200,st_))*ri**1.8*(.65+.35*np.sin(2*np.pi*13*x))*np.minimum(1,np.clip(CUT-x,0,1)/.012)
    dry+=.40*fl('high',1500,g.standard_normal(n))*ri**3*np.minimum(1,np.clip(CUT-x,0,1)/.012)
    def knock(v=1.): q=tt(.4); return v*(np.tanh(2*(np.sin(2*np.pi*92*q)*np.exp(-q/.09)+.7*np.sin(2*np.pi*187*q)*np.exp(-q/.05)+.5*np.sin(2*np.pi*331*q)*np.exp(-q/.03)))+.6*fl('low',2500,g.standard_normal(len(q)))*np.exp(-q/.012))
    for b,v in ((MAC,1.),(BETH,1.),(CROWN,.8)): add(dry,knock(),b,.62*v); add(wet,knock(),b,.5*v)
    q=tt(3.); f0=146.8; bell=sum(a*np.sin(2*np.pi*f0*r*q+r)*np.exp(-q/d) for r,a,d in ((.5,.6,2.2),(1,.9,1.6),(1.183,.75,1.3),(1.506,.4,1.),(2,.9,.9),(2.514,.35,.6),(2.662,.3,.5),(3.011,.3,.4),(4.166,.25,.25),(5.43,.15,.15)))*np.minimum(1,q/.003)
    add(dry,bell,CROWN,.26); add(wet,bell,CROWN,.10)
    for j in range(3): c=tt(.25); add(wet,np.sin(2*np.pi*(2350+j*310)*c)*np.exp(-c/.06),CROWN+(0,.13,.21)[j],.10*(.6**j))       # the crown rocks as it settles
    c=tt(.2); add(wet,np.sin(2*np.pi*(900+1400*c/.2)*c)*np.exp(-c/.035),3.5+.5+.42,.12)                                          # the drop
    q=tt(1.7); ir=fl('low',3800,g.standard_normal(len(q)))*np.exp(-q/.34); ir/=np.sqrt((ir**2).sum()); ir2=fl('low',3800,g.standard_normal(len(q)))*np.exp(-q/.34); ir2/=np.sqrt((ir2**2).sum())
    fade=np.minimum(1,(DUR-x)/.45); L_=np.tanh((dry+.75*fftconvolve(wet,ir)[:n])*1.1)*fade; R_=np.tanh((dry+.75*fftconvolve(wet,ir2)[:n])*1.1)*fade; m=max(np.abs(L_).max(),np.abs(R_).max())
    wv.write(path,sr,np.int16(np.stack([L_,R_],1)/m*.7*32000))
if __name__=='__main__':
    crown(8,8,4.,4.,.8,0.,0.,-.55,-.55,.62,1.)          # compile once here; never start the threaded screen before the fork
    if sys.argv[1]=='still':
        ts=[0,.7,1.6,2.8,3.7,4.2,4.9,5.3,5.6,5.8,5.97,6.1,6.45,6.8,7.0,7.13,7.7,9.9]; w,h=300,533
        with Pool(4) as p: R=p.map(frame,[int(round(q*FPS)) for q in ts])
        c=Image.new('RGB',(6*w+50,3*h+20),'#888')
        for i,b in enumerate(R): c.paste(Image.frombytes('RGB',(W,H),b).resize((w,h),1),((i%6)*(w+10),(i//6)*(h+10)))
        c.save('macbeth-sheet.png'); Image.frombytes('RGB',(W,H),R[-1]).save('macbeth-last.png')
    else:
        audio('macbeth.wav'); o=subprocess.run(['ffmpeg','-hide_banner','-i','macbeth.wav','-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr
        q=json.loads(o[o.rindex('{'):o.rindex('}')+1]); gain=min(-14-float(q['input_i']),-1.5-float(q['input_tp'])); print('measured',q['input_i'],'gain',round(gain,1))
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','macbeth.wav','-vf','scale=out_color_matrix=bt709:out_range=tv','-af',f'volume={gain}dB','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-t',str(DUR),sys.argv[2]],stdin=subprocess.PIPE)
        with Pool(4) as p:
            for b in p.imap(frame,range(N),chunksize=4): ff.stdin.write(b)
        ff.stdin.close(); print('ffmpeg',ff.wait())
