import sys, os, subprocess, numpy as np
os.environ['NUMBA_NUM_THREADS']='1'
from functools import lru_cache
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator as Pch
import art
W,H,FPS,DUR=1080,1920,30,10.; N=int(FPS*DUR)
hx=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],np.float32)
K,Y,P,C,T,WH,SH=[hx(c) for c in ('#17130f','#ffd23f','#ff9ccb','#2337c8','#e8331a','#ffffff','#ef7db4')]
L=np.array([-.55,-.55,.62]); L/=np.linalg.norm(L); HV=L+[0,0,1]; HV/=np.linalg.norm(HV)
clamp=lambda x:max(0.,min(1.,x)); ease=lambda x:1-(1-clamp(x))**3
SLIP,LAND,HA1,HA2,LAUGH,GONG=2.7,3.7,4.05,4.35,5.0,7.0
def model():
    if os.path.exists('ban.npz'): return
    from scipy.spatial import cKDTree
    w,h=1040,640; yy,xx=np.mgrid[0:h,0:w]*1.; t=np.linspace(0,1,400); A=np.deg2rad(168-156*t); px=520+430*np.cos(A); py=30+470*np.sin(A)
    wd=Pch([0,.04,.075,.16,.35,.55,.75,.9,.97,1],[23,20,27,70,102,108,96,56,24,17])(t)
    dd,ii=cKDTree(np.c_[px,py]).query(np.c_[xx.ravel(),yy.ravel()]); dd=dd.reshape(h,w); ii=ii.reshape(h,w)
    tx,ty=np.gradient(px),np.gradient(py); q=np.hypot(tx,ty); tx/=q; ty/=q; T_=t[ii]
    u=(-(xx-px[ii])*ty[ii]+(yy-py[ii])*tx[ii])/wd[ii]; th=np.arcsin(np.clip(u,-1,1)); k=np.array([-1.25,-.62,.05,.72,1.3]); tf=.62*k[np.abs(th[...,None]-k).argmin(-1)]+.38*th
    m=np.zeros((h,w))
    for b in (-.935,-.285,.385,1.01): m+=.42*np.exp(-((th-b)/.032)**2)*art.smooth(.10,.2,T_)*(1-art.smooth(.86,.94,T_))
    m+=1.3*art.smooth(.955,.985,T_)+1.2*(1-art.smooth(.004,.02,T_))+.4*(T_<.085); r=np.random.default_rng(5)
    for _ in range(26):
        c=r.integers(70,350); f=r.uniform(-.75,.75); X=px[c]-ty[c]*wd[c]*f; Y_=py[c]+tx[c]*wd[c]*f; a=(xx-X)*tx[c]+(yy-Y_)*ty[c]; b=-(xx-X)*ty[c]+(yy-Y_)*tx[c]; m+=1.1*np.exp(-((a/r.uniform(8,22))**2+(b/r.uniform(2.5,5))**2))
    np.savez('ban.npz',a=np.stack([-np.sin(tf)*ty[ii],np.sin(tf)*tx[ii],np.cos(tf),m,(dd<wd[ii])*1.],0).astype(np.float32))
BA=lambda:model() or np.load('ban.npz')['a']
_b=None
def banana(fr,cx,cy,ang,sx,sy):
    """pose the banana, light it from the page's fixed lamp, then screen it: dots never rotate"""
    global _b
    if _b is None: _b=[Image.fromarray(q,'F') for q in BA()]
    a=np.deg2rad(ang); c,s=np.cos(a),np.sin(a); R=int(560*max(sx,sy))+10; x0,y0=max(0,int(cx-R)),max(0,int(cy-R)); x1,y1=min(W,int(cx+R)),min(H,int(cy+R))
    if x1-x0<4 or y1-y0<4: return
    # page -> model: undo squash (page axes), then rotation
    A=(c/sx,s/sy,520-(c*(cx-x0)/sx+s*(cy-y0)/sy), -s/sx,c/sy,350-(-s*(cx-x0)/sx+c*(cy-y0)/sy))
    nx,ny,nz,m,k=[np.asarray(q.transform((x1-x0,y1-y0),Image.AFFINE,A,Image.BILINEAR)) for q in _b]
    X,Y_=c*nx-s*ny,s*nx+c*ny; lum=.10+np.clip(X*L[0]+Y_*L[1]+nz*L[2],0,1)**1.1+.25*np.clip(X*HV[0]+Y_*HV[1]+nz*HV[2],0,1)**18-m
    ink=art.screen(np.clip(1-lum,0,1).astype(np.float32),(k>.5).astype(np.float32),7.6,np.deg2rad(20),.76,.72)
    reg=fr[y0:y1,x0:x1]; base=np.zeros_like(k); base[5:,5:]=np.clip((k[:-5,:-5]-.5)*2+.5,0,1); reg+=(Y-reg)*base[...,None]; reg+=(T-reg)*ink[...,None]
PT=None
def foot(an,sx,sy):
    global PT
    if PT is None: k=BA()[4]>.5; v,u=np.nonzero(k); PT=(u[::37]-520.,v[::37]-350.)
    a=np.deg2rad(an); X=(np.cos(a)*PT[0]-np.sin(a)*PT[1])*sx; Y_=(np.sin(a)*PT[0]+np.cos(a)*PT[1])*sy; i=np.argsort(Y_)[-12:]; return X[i].mean(),Y_.max()
F=lru_cache(None)(lambda n,s:ImageFont.truetype(f'fonts/{n}.ttf',s))
@lru_cache(None)
def box(txt,size,font):
    f=F(font,size*2); w=int(f.getlength(txt)); im=Image.new('L',(w+40,size*2+int(size*.5))); ImageDraw.Draw(im).text((20,int(.741*size*2)),txt,fill=255,font=f,anchor='ls'); return im,w/2
def text(fr,txt,size,cx,top,col,ang=0,sx=1.,sy=1.,font='modak',alpha=1.,dy=0,py=.5):
    """CSS-like line box (height = size) turned about its middle; py = height the squash is anchored to"""
    im,w=box(txt,size,font); v=1.
    if sy<.5: v=sy; im=im.resize((im.width,max(2,round(im.height*v))),Image.LANCZOS)
    a=np.deg2rad(ang); c,s=np.cos(a),np.sin(a); cy=top+size*py+dy; R=int(np.hypot(w*sx,size*1.3*sy)/2+size*.8*max(sx,sy)); x0,y0,x1,y1=max(0,int(cx-R)),max(0,int(cy-R)),min(W,int(cx+R)),min(H,int(cy+R))
    if x1-x0<2 or y1-y0<2 or min(sx,sy)<.02: return
    g=lambda u,v_:(2*(c*u+s*v_)/sx,2*(-s*u+c*v_)/sy*v); ox,oy=g(-(cx-x0),-(cy-y0)); A=(2*c/sx,2*s/sx,ox+im.width/2,-2*s/sy*v,2*c/sy*v,oy+2*size*py*v)
    m=np.asarray(im.transform((x1-x0,y1-y0),Image.AFFINE,A,Image.BICUBIC),np.float32)/255*alpha; reg=fr[y0:y1,x0:x1]; reg+=(col-reg)*m[...,None]
def left(fr,t,s,x,base,col,font,alpha=1.,dy=0,k=1.):  text(fr,t,s,x+F(font,1000).getlength(t)*s/2000,base-.741*s,col,font=font,alpha=alpha,dy=dy,sx=k,sy=k)
def right(fr,t,s,x,base,col,font,alpha=1.,dy=0,k=1.): text(fr,t,s,x-F(font,1000).getlength(t)*s/2000,base-.741*s,col,font=font,alpha=alpha,dy=dy,sx=k,sy=k)
wob=lambda tau,a,f=26,d=.13:a*np.exp(-tau/d)*np.cos(tau*f) if tau>=0 else 0
rng=np.random.default_rng(4); HAS=[(LAUGH+i*.036,i*2.39996,rng.uniform(1000,1450),rng.uniform(-28,28),i%3,rng.uniform(170,310)) for i in range(44)]
def frame(i):
    t=i/FPS; fr=np.empty((H,W,3),np.float32); fr[:]=P
    # set-up line
    if t<SLIP+.9:
        k=clamp((t-SLIP-.12)/.5)**1.6; 
        text(fr,'A banana walks',134,540,312,C,ang=-24*k,dy=-900*k)
        q=t-1.0
        if q>=-1e-6: g=1+.3*np.exp(-q/.05); text(fr,'into a hall…',178,540,462,C,ang=30*k,dy=-1000*k,sx=g,sy=g)
    # flying laughter
    for (t0,a,v,r,ci,sz) in HAS:
        q=t-t0
        if 0<q<1.7: d=v*q*(.55+.9*q); g=.25+1.1*q; text(fr,'ha',int(sz),540+d*np.cos(a),1010+d*np.sin(a)-sz/2,(T,WH,Y)[ci],ang=r*(1+q),sx=g,sy=g)
    gq=t-GONG
    if 0<=gq<.9:                                        # one gong
        yy,xx=np.mgrid[0:H,0:W].astype(np.float32); d=np.hypot(xx-540,yy-900)
        for j in range(3):
            r=2100*ease((gq-j*.09)/.9); w=46*(1-clamp((gq-j*.09)/.8)); a=np.clip(w/2-np.abs(d-r)+.5,0,1) if r>0 and w>0 else None
            if a is not None: fr+=(WH-fr)*a[...,None]
    buzz=9*np.exp(-gq/.35)*np.sin(gq*95) if gq>=0 else 0
    # laughing: two hearty bounces a beat, dying away before the gong
    q=t-LAUGH; la=np.sin(np.pi*clamp(q/1.9))**.5 if 0<q<1.9 else 0; ph=q*2*np.pi*2.6; jy=-34*la*abs(np.sin(ph)); jr=5*la*np.sin(ph)
    # banana
    if t<SLIP:
        n=int(t/.5); f=(t-n*.5)/.5
        if t<2.0: x=-60+600*(n+ (f if f<1 else 1))/4; hop=150*4*f*(1-f); sq=1-.16*np.exp(-f/.12)*(n>0); an=-110+(9 if n%2 else -9)*np.sin(np.pi*f)
        else: x,hop=540,0; z=t-2.; sq=1-.16*np.exp(-z/.07); an=-110+9*np.sin(np.pi*clamp((z-.2)/.38))
        fx=1/np.sqrt(sq); fo=foot(an,.86*fx,.86*sq); cy=1500-fo[1]-hop
        yy,xx=np.mgrid[0:H,0:W].astype(np.float32); s=1-.45*hop/150; e=np.hypot((xx-x-fo[0])/(135*s),(yy-1508)/(24*s)); a=np.clip((1-e)*20,0,1); fr+=(SH-fr)*a[...,None]
        banana(fr,x,cy,an,.86*fx,.86*sq)
    elif t<LAND:
        u=(t-SLIP)/(LAND-SLIP); an=-110+830*u**.92; x=540+70*np.sin(np.pi*u)*(1-u); y0=1500-foot(-110,.86,.86)[1]; y=y0+(1161-y0)*u-740*4*u*(1-u); sc=.86+(.9615-.86)*u; banana(fr,x,y,an,sc,sc)
    else:
        z=t-LAND; w=wob(z,-.26); sy=.9615*(1+w)*(1+.05*la*np.sin(ph*2)); sx=.9615*(1-w*.45); banana(fr,540+buzz,1161+22*(1-sy/.9615)*4+jy,jr*.7,sx,sy)
    # eyes
    for cxx,an,t0,sgn in ((289,-9,HA1,1),(788,9,HA2,-1)):
        z=t-t0
        if z>=0:
            fall=ease(z/.13); w=wob(z-.12,-.30,28,.11); sy=1+w; sx=1-w*.4
            for tb in ((4.78,) if sgn==1 else (4.78,8.7)):     # a blink, and later a wink
                b=abs(t-tb); sy*= .15+.85*clamp((b-.03)/.07) if b<.10 else 1
            text(fr,'Ha',415,cxx+buzz*sgn,358,C,ang=an+jr*sgn,sx=sx,sy=sy,dy=-900*(1-fall)+jy*(1 if sgn==1 else .7),py=.62)
    te=t-GONG-.25
    if te>0:
        r=lambda d:ease((te-d)/.24); q=r(0); left(fr,'Tallow Street Hall',48,48,262,C,'modak',q,-50*(1-q)); right(fr,'Friday 14 January',42,1032,262,C,'asap7',q,-50*(1-q))
        q=r(.14); left(fr,'Comedy night, 8 to 10.30',54,48,1565,C,'asap7',q,50*(1-q)); q=r(.26); left(fr,'Six stand-ups, one gong.',39,48,1620,C,'asap5',q,50*(1-q))
        z=te-.55
        if z>=0: right(fr,'$8',128,1032,1607,C,'modak',k=1+.8*np.exp(-z/.06))
    return np.uint8(np.clip(fr,0,255)).tobytes()

def audio(path,sr=48000):
    from scipy.signal import butter,sosfilt
    import scipy.io.wavfile as wv
    n=int(sr*DUR); mix=np.zeros(n); g=np.random.default_rng(1); fl=lambda k,c,s:sosfilt(butter(2,c,k,fs=sr,output='sos'),s); tt=lambda d:np.arange(int(d*sr))/sr
    def add(s,at,v=1.): i=int(at*sr); m=min(len(s),n-i); mix[i:i+m]+=v*s[:m]
    def pluck(f,d=.5): q=tt(d); return (np.sin(2*np.pi*f*q)+.5*np.sin(4*np.pi*f*q)*np.exp(-q/.08)+.25*np.sin(6*np.pi*f*q)*np.exp(-q/.04))*np.exp(-q/.17)*np.minimum(1,q/.003)
    def wood(f): q=tt(.12); return np.sin(2*np.pi*f*q)*np.exp(-q/.018)+.4*np.sin(2*np.pi*f*2.7*q)*np.exp(-q/.008)
    def snare(): q=tt(.2); return fl('high',1200,g.standard_normal(len(q)))*np.exp(-q/.05)*.8+.6*np.sin(2*np.pi*200*q)*np.exp(-q/.05)
    def tom(f): q=tt(.35); return np.sin(2*np.pi*(f*q+5*(1-np.exp(-q/.04))))*np.exp(-q/.11)
    def crash(d=1.3): q=tt(d); return fl('high',4500,g.standard_normal(len(q)))*np.exp(-q/.32)
    def tick(): q=tt(.05); return fl('high',7000,g.standard_normal(len(q)))*np.exp(-q/.012)
    def xylo(f): q=tt(.3); return (np.sin(2*np.pi*f*q)+.35*np.sin(2*np.pi*f*3.93*q)*np.exp(-q/.02))*np.exp(-q/.07)
    G=98.
    for j,f in enumerate((G,G*1.189,G*1.335,G*1.498)): add(pluck(f),.02+j*.5,.8); add(tick(),.27+j*.5,.25); add(wood(760 if j%2 else 620),.5+j*.5,.5)   # footsteps land on .5
    q=tt(.42); cr=np.sin(2*np.pi*4300*q)*(np.sin(2*np.pi*24*q)>.2)*np.minimum(1,(q%.21)/.02)*((q%.21)<.13); add(cr,2.2,.06)                                    # one cricket
    q=tt(.72); f=np.where(q<.36,500+1500*(q/.36)**1.2,2000-1450*((q-.36)/.36)**1.1)+22*np.sin(2*np.pi*7*q); add(np.sin(2*np.pi*np.cumsum(f)/sr)*np.minimum(1,q/.02)*np.minimum(1,(.72-q)/.03),SLIP,.28)      # slide whistle
    add(tom(150),LAND-.30,.9); add(snare(),LAND-.15,.7); add(tom(62),LAND,1.1); add(crash(),LAND,.55)                                                       # ba-dum-tss
    add(wood(520),HA1+.12,.9); add(tom(120),HA1+.12,.5); add(wood(700),HA2+.12,.9); add(tom(150),HA2+.12,.5); add(tick(),4.78,.4)
    sc=[1,1.122,1.26,1.498,1.682,2]
    for j in range(20): add(xylo(784*sc[(5-j)%6]*(1.0 if (j//6)%2==0 else 1.122)),LAUGH+j*.0962,.30)
    for j,f in enumerate((G,G*1.26,G*1.498,G*1.682)): add(pluck(f),LAUGH+j*.5,.8)
    for j in range(8): add(tick(),LAUGH+j*.25+(.04 if j%2 else 0),.28)
    for j in (1,3): add(snare(),LAUGH+j*.5,.4)
    q=tt(3.); go=sum(a*np.sin(2*np.pi*fr_*q+p)*np.exp(-q/d) for fr_,a,d,p in ((87,1,1.5,0),(131,.8,1.2,1),(178.5,.7,1.,2),(233,.5,.8,.4),(311,.45,.6,1.4),(402,.35,.45,.2),(563,.25,.3,.9),(811,.18,.2,2.2)))*(1+.18*np.sin(2*np.pi*4.3*q))*np.minimum(1,q/.006)
    add(go+.5*fl('band',[300,2500],g.standard_normal(len(q)))*np.exp(-q/.07),GONG,.55); add(wood(900),GONG+.8,.6); add(wood(1150),8.7,.45)
    x=np.arange(n)/sr; mix=np.tanh(mix*.9)*np.minimum(1,(DUR-x)/.25); mix*=.7/np.abs(mix).max(); d=np.r_[np.zeros(420),mix[:-420]]; wv.write(path,sr,np.int16(np.stack([mix*.92+d*.08,mix*.92-d*.08],1)*32000))
if __name__=='__main__':
    model(); w,h=300,533
    if sys.argv[1]=='still':
        ts=[0,.27,1.27,2.0,2.45,2.73,2.9,3.0,3.3,3.7,4.72,4.78,5.4,5.8,6.4,7.1,8.7,9.9]
        with Pool(4) as p: R=p.map(frame,[int(round(q*FPS)) for q in ts])
        c=Image.new('RGB',(6*w+50,3*h+20),'#888')
        for i,b in enumerate(R): c.paste(Image.frombytes('RGB',(W,H),b).resize((w,h),1),((i%6)*(w+10),(i//6)*(h+10)))
        c.save('ha_ha-sheet.png')
    else:
        audio('ha_ha.wav')
        o=subprocess.run(['ffmpeg','-hide_banner','-i','ha_ha.wav','-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr
        import json; q=json.loads(o[o.rindex('{'):o.rindex('}')+1]); gain=min(-14-float(q['input_i']),-1.5-float(q['input_tp'])); print('gain',gain)
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','ha_ha.wav','-vf','scale=out_color_matrix=bt709:out_range=tv','-af',f'volume={gain}dB','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-t',str(DUR),sys.argv[2]],stdin=subprocess.PIPE)
        with Pool(4) as p:
            for b in p.imap(frame,range(N),chunksize=4): ff.stdin.write(b)
        ff.stdin.close(); print('ffmpeg',ff.wait())
