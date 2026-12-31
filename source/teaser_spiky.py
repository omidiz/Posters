import sys, os, subprocess, json, random, numpy as np
os.environ['NUMBA_NUM_THREADS']='1'
from math import sin,cos,exp,pi,radians,sqrt,asin,floor
from numba import njit
from multiprocessing import Pool
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
from scipy.interpolate import PchipInterpolator as Pch
import art
from teaser_ha_ha import text,left,right,F,hx,clamp,ease,W,H,FPS,DUR,N,K,Y,T,C,P
WH,M,GR=hx('#ffffff'),hx('#9fe3c4'),hx('#0b6b42'); ML=lambda s,n='modak':F(n,1000).getlength(s)/1000
S,X0,Y0=.94,4.,183.; Q=.935*S; OX,OY=398*S+X0,152*S+Y0; FS=round(488*S); px=lambda x,y:(OX+x*Q,OY+y*Q)      # poster layout scaled to a story
CARE,PHEW,POP=1.95,3.35,5.0; BLOOM=(5.55,5.75,5.95); LET=[5.22+.13*j for j in range(5)]; HEAD,INFO,FREE,PEEK=6.6,6.9,7.35,8.0
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
@njit(cache=True)
def limb(P_,wd,ribs,w,h,ox,oy,q_):
    """one cactus limb: ribbed tube round a polyline, as on the poster"""
    n=P_.shape[0]-1; s=np.zeros((h,w),np.float32); m=np.zeros((h,w),np.bool_); nl=sqrt(.36+.1225+.49); L0,L1,L2=-.6/nl,-.35/nl,.7/nl
    ln=np.zeros(n); tot=0.
    for i in range(n): ln[i]=sqrt((P_[i+1,0]-P_[i,0])**2+(P_[i+1,1]-P_[i,1])**2); tot+=ln[i]
    for j in range(h):
        for i in range(w):
            x=(i-ox)/q_; y=(j-oy)/q_; best=1e9; lat=al=nx=ny=0.; c=0.
            for k in range(n):
                ux=(P_[k+1,0]-P_[k,0])/ln[k]; uy=(P_[k+1,1]-P_[k,1])/ln[k]; dx=x-P_[k,0]; dy=y-P_[k,1]; a=dx*ux+dy*uy; ac=min(max(a,0.),ln[k]); d=sqrt((dx-ac*ux)**2+(dy-ac*uy)**2)
                if d<best: best=d; lat=-dx*uy+dy*ux; al=c+a; nx=-uy; ny=ux
                c+=ln[k]
            if best<wd:
                ov=max(al-tot,0.); r=wd*sqrt(max(1-(ov/wd)**2,1e-4)); u=min(1.,max(-1.,lat/r)); th=asin(u); ph=th*ribs/pi; f=ph-floor(ph+.5)
                b=min(1.,max(-1.,u+.70*sin(2*pi*f)*cos(th))); nz=sqrt(max(0.,1-b*b)); l=min(1.,max(0.,b*nx*L0+b*ny*L1-ov/wd*.5*L1+nz*L2))
                s[j,i]=.05+l**1.1-.55*exp(-((abs(f)-.5)/.10)**2); m[j,i]=True
    return s,m
arc=lambda cx,cy,r,a,b,n=14:[(cx+r*cos(t),cy+r*sin(t)) for t in np.linspace(radians(a),radians(b),n)]
LIMBS=(([(380,700),(250,705)]+arc(205,620,86,80,180)+[(119,420)],66,5),([(380,560),(520,565)]+arc(560,480,86,100,0)+[(646,250)],66,5),([(380,1120),(380,175)],132,8))
def cut(P_,f):
    P_=np.array(P_,float); d=np.diff(P_,axis=0); l=np.hypot(*d.T); g=f*l.sum(); out=[P_[0]]
    for i in range(len(l)):
        if g<=l[i] or i==len(l)-1: out.append(P_[i]+d[i]/l[i]*max(g,1e-3)); break
        g-=l[i]; out.append(P_[i+1])
    return np.array(out)
_g=Pch([-.1,0,.32,.5,.80,1.0,1.28,1.42,9.9],[.20,.22,.46,.46,.76,.76,1.03,1.,1.]); _l=Pch([-1,1.12,1.45,1.58,9.9],[.25,.25,1.04,1.,1.]); _r=Pch([-1,1.28,1.61,1.74,9.9],[.25,.25,1.04,1.,1.])
grow=lambda t:(float(_l(t)),float(_r(t)),float(_g(t))) if t<1.8 else (1.,1.,1.)
STARS=[]; random.seed(4)
for k in range(-3,3):
    for j in range(15):
        y=150+abs(k)*14+j*64+(32 if k%2 else 0)
        if y<1030: STARS.append((380+132*sin(k*pi/8),y,10,random.random(),2))
for li,(ax,y0,y1) in enumerate(((119,420,620),(646,250,480))):
    for k in (-1,0,1):
        for j in range(5):
            y=y0-22+abs(k)*8+j*56+(28 if k else 0)
            if y<y1: STARS.append((ax+66*sin(k*pi/5),y,9,random.random(),li))
_c={}
def plant(gr):
    if gr in _c: return _c[gr]
    lum=np.zeros((H,W),np.float32); mask=np.zeros((H,W),bool)
    for (P_,wd,rb),f in zip(LIMBS,gr):
        if f<.30 and wd<100: continue                 # an arm does not exist until it sprouts
        s,m=limb(cut(P_,f),float(wd),rb,W,H,OX,OY,Q); sh=np.roll(gaussian_filter(m.astype(np.float32),8),(8,10),(0,1)); lum=np.where(mask&~m,lum-sh,lum); lum=np.where(m,s,lum); mask|=m
    mask&=yy<OY+1060*Q; k=gaussian_filter(mask.astype(np.float32),.7); base=np.clip((gaussian_filter(mask.astype(np.float32),2.2)-.86)*4+.5,0,1); ink=art.screen(np.clip(1-lum,0,1).astype(np.float32),(k>.5).astype(np.float32),6.3,radians(18),.76,.7)
    im=Image.new('L',(W*2,H*2)); d=ImageDraw.Draw(im); tips=[cut(P_,f)[-1] for (P_,_,_),f in zip(LIMBS,gr)]
    for x,y,r,a,li in STARS:
        v=clamp((y-(tips[li][1]-(66 if li<2 else 90)))/50) if gr!=(1.,1.,1.) else 1; v=0 if li<2 and gr[li]<.6 else v
        if v>0:
            r*=v*(1+.8*sin(pi*v)); cx,cy=px(x,y)
            for i in range(3): e=(r*cos(a+i*pi/3)*Q,r*sin(a+i*pi/3)*Q); d.line([((cx-e[0])*2,(cy-e[1])*2),((cx+e[0])*2,(cy+e[1])*2)],fill=255,width=5)
    st=np.asarray(im.resize((W,H),Image.BOX),np.float32)/255
    if len(_c)>3: _c.pop(next(k for k in _c if k not in('pot',(1.,1.,1.))),None)
    _c[gr]=(base,ink,st); return _c[gr]
def pot(fr):
    if 'pot' not in _c:
        x,y=(xx-OX)/Q,(yy-OY)/Q; top,rim,bot=1050,1130,1318; rr=np.where(y<rim,222,np.interp(y,[rim,bot],[196,146])); u=(x-380)/rr; pm=(np.abs(u)<1)&(y>top)&(y<bot); L=np.array([-.6,-.35,.7]); L/=np.linalg.norm(L)
        pl=.10+np.clip(np.clip(u,-1,1)*L[0]+np.sqrt(np.clip(1-u*u,0,1))*L[2],0,1)**1.1-.75*np.exp(-np.maximum(y-rim,0)/22)*(y>=rim); b=np.roll(np.clip((gaussian_filter(pm.astype(np.float32),.7)-.5)*4+.5,0,1),(4,5),(0,1)); _c['pot']=(b,art.screen(np.clip(1-pl,0,1).astype(np.float32),pm.astype(np.float32),7.1,radians(18),.76,.7))
    b,i=_c['pot']; fr+=(Y-fr)*b[...,None]; fr+=(T-fr)*i[...,None]
def balloon(fr,cx,cy,r,sx=1.,sy=1.,tilt=0.,t=0.,col=P,ink=T):
    """rubber balloon on a string, lit like everything else"""
    pts=[(cx+(9*sin(k*.28+t*5)+tilt*1.2)*(k/14),cy+r*1.2*sy+16+k*11.5*r/120) for k in range(15)]; im=Image.new('L',(W*2,H*2)); ImageDraw.Draw(im).line([(a*2,b*2) for a,b in pts],fill=255,width=7,joint='curve'); y0,y1=int(max(0,pts[0][1]-6)),int(min(H,pts[-1][1]+8))
    if y1>y0: a=np.asarray(im.crop((0,y0*2,W*2,y1*2)).resize((W,y1-y0),Image.BOX),np.float32)/255; g=fr[y0:y1]; g+=(WH-g)*a[...,None]
    x0,x1,y0,y1=max(0,int(cx-r*1.4)),min(W,int(cx+r*1.4)),max(0,int(cy-r*1.5)),min(H,int(cy+r*1.6))
    if x1-x0<3 or y1-y0<3: return
    a=radians(tilt); u,v=(xx[y0:y1,x0:x1]-cx)/r,(yy[y0:y1,x0:x1]-cy)/r; u,v=(u*cos(a)+v*sin(a))/sx,(-u*sin(a)+v*cos(a))/sy
    e=np.where(v>0,v/1.2,v/1.08); wd=1-.13*np.clip(v,0,1.2)**1.5; d=np.hypot(u/wd,e); kn=(np.abs(u)<(v-1.15)*.75+.03)&(v>1.15)&(v<1.33); n=np.sqrt(np.clip(1-d*d,0,1)); L=np.clip(-.55*u-.5*e+.67*n,0,1); lum=np.where(kn,.45,.16+.95*L**.9); lum-=.25*np.clip(d-.8,0,1)*(u+v>0)*3
    m=np.clip((1-d)*r+.5,0,1); m=np.maximum(m,kn*1.); g=fr[y0:y1,x0:x1]; g+=(col-g)*m[...,None]; g+=(ink-g)*art.screen(np.clip(1-lum,0,1).astype(np.float32),(m>.5).astype(np.float32),7.1,radians(18),.76,.75)[...,None]
    hl=np.clip((1-np.hypot((u*.8+v*.6+.72)/.13,(-u*.6+v*.8+.13)/.27))*20,0,1); g+=(WH-g)*hl[...,None]
def flower(fr,x,y,s,t):
    if t<=0: return
    cx,cy=px(x,y); s*=Q; R=int(110*s)+4; q=3; x0,y0=int(cx)-R,int(cy)-R; im=Image.fromarray(np.uint8(np.clip(fr[y0:y0+2*R,x0:x0+2*R],0,255))).resize((2*R*q,2*R*q),Image.BICUBIC); d=ImageDraw.Draw(im); G=tuple(int(v) for v in GR); c=lambda v:tuple(int(k) for k in v)
    for j,a in enumerate((-78,-40,0,40,78)):
        b=t-.05*(2-abs(j-2)); o=ease(b/.2)*(1+.35*exp(-max(b,0)/.09)*cos(max(b,0)*26)) if b>0 else 0
        if o<.05: continue
        a=radians(a*min(1.12,o)); pts=[]
        for th in np.linspace(0,2*pi,48,endpoint=False): u,v=17*cos(th)*o,(-34+34*sin(th))*o; pts.append((((u*cos(a)-v*sin(a))*s+cx-x0)*q,((u*sin(a)+v*cos(a))*s+cy-y0)*q))
        d.polygon(pts,fill=c(P)); d.line(pts+pts[:2],fill=G,width=max(1,round(3*s*q)))
    o=min(1.3,ease(t/.12)*(1+.4*exp(-t/.07))); r=13*s*o; d.ellipse(((cx-x0-r)*q,(cy-6*s-y0-r)*q,(cx-x0+r)*q,(cy-6*s-y0+r)*q),fill=c(Y)); fr[y0:y0+2*R,x0:x0+2*R]=np.asarray(im.resize((2*R,2*R),Image.LANCZOS),np.float32)
R_=122.; HIT=(px(248,0)[0]-R_-2,455.)
_bx=Pch([1.75,2.25,2.80,2.95,3.12,3.5,4.0,4.5,4.86,5.0],[-190,40,286,300,170,140,232,330,418,HIT[0]]); _by=Pch([1.75,2.25,2.80,2.95,3.12,3.5,4.0,4.5,4.86,5.0],[1010,850,752,745,742,700,470,408,440,HIT[1]])
SCR=[(random.uniform(0,2*pi),random.uniform(500,1500),random.uniform(-900,900),random.uniform(16,46),random.uniform(.35,.8)) for _ in range(30)]
def frame(i):
    t=i/FPS; fr=np.empty((H,W,3),np.float32); fr[:]=GR; z=t-POP
    adv=0.
    for j,ch in enumerate('Spiky'):                     # the title inflates, letter by letter, out of the same rubber
        w=ML('Spiky'[:j+1])*FS-ML(ch)*FS/2; q=t-LET[j]
        if q>=-1e-6: k=ease(q/.13)*(1+.30*exp(-max(q-.05,0)/.10)*cos(max(q-.05,0)*25)) ; k=max(k,.06); text(fr,ch,FS,X0+408.6*S-.29*FS,Y0+1392*S-w-.451*FS,P,ang=-90+9*exp(-q/.12)*sin(q*24),sx=k,sy=k*(1+.12*exp(-q/.1)*sin(q*30)),py=.451)
    b,ink,st=plant(grow(t)); fr+=(M-fr)*b[...,None]; fr+=(GR-fr)*ink[...,None]; fr+=(WH-fr)*st[...,None]
    for (x,y,s),t0 in zip(((119,360,.8),(646,190,.8),(380,52,1.25)),BLOOM): flower(fr,x,y,s,t-t0)
    pot(fr)
    caps=((0.,1.75,'It’s just a plant.',0),(CARE,PHEW-.1,'Careful…',0),(PHEW,4.25,'Phew.',0))
    for a,e,wd,_ in caps:
        if a-1e-6<=t<e: q=t-a; o=clamp((e-t)/.08); sz=int(min(190,984/ML(wd))); p=1+(.25*exp(-q/.05)*cos(q*22) if a else 0); left(fr,wd,sz,48,1636,WH,'modak',o,0,p)
    if 1.75<t<POP-1e-6:
        x,y=float(_bx(t)),float(_by(t)); near=clamp((t-2.45)/.45)*(t<2.98)+clamp((t-4.55)/.4); vx=(float(_bx(min(5,t+.02)))-float(_bx(max(1.75,t-.02))))/.04; j=3.5*near
        fl=.10*exp(-(t-2.98)/.12)*cos((t-2.98)*26) if t>2.98 else 0; balloon(fr,x+j*sin(t*83),y+9*sin(t*3.2)*(1-near)+j*cos(t*71),R_,1-.07*near+fl,1+.06*near-fl,max(-20,min(20,vx*.03)),t)
    if z>=-1e-6:
        cx,cy=px(248,0)[0]-8,HIT[1]
        if z<.17:                                       # the bang is spiky too
            k=(.55,1.,1.12,.85,.45,.2)[min(5,int(round(z*FPS)))]; r=np.hypot(xx-cx,yy-cy); th=np.arctan2(yy-cy,xx-cx); sp=np.abs(((th/(2*pi)*15+.13*np.sin(th*3)+z)%1)*2-1)
            for rr,cl in ((520,Y),(345,WH)): e=rr*k*(.50+.50*sp**1.4*(1+.2*np.sin(th*7))); a=np.clip((e-r)*.5+.5,0,1); fr+=(cl-fr)*a[...,None]
        if z<1.6:                                       # scraps of rubber
            im=Image.new('L',(W,H)); d=ImageDraw.Draw(im)
            for a,v,w,s,h_ in SCR:
                dd=v*(1-exp(-z*5))/5*2.1; x=cx+cos(a)*dd; y=cy+sin(a)*dd+900*max(0,z-.05)**2; an=radians(w*z); f=abs(cos(w*.01+z*9))*.7+.3
                d.polygon([(x+s*(u*cos(an)-v2*f*sin(an)),y+s*(u*sin(an)+v2*f*cos(an))) for u,v2 in ((-1,-.2),(-.3,-h_),(.8,-.5),(1,.3),(.1,h_),(-.7,.5))],fill=255)
            a=np.asarray(im,np.float32)/255; fr+=(P-fr)*a[...,None]
    te=t-HEAD
    if te>0:
        q=ease(te/.25); left(fr,'Tallow Street Hall',48,48,262,WH,'modak',q,-16*(1-q)); right(fr,'Saturday 25 September',42,1032,262,WH,'asap7',q,-16*(1-q))
        for l,s,bl,fo,t0 in (('Cactus swap, 11 to 3',54,1562,'asap7',INFO),('Bring a cutting, leave with another.',39,1616,'asap5',INFO+.18)):
            q=ease((t-t0)/.25)
            if q>0: left(fr,l,s,48,bl,WH,fo,q,20*(1-q))
        if t>=FREE-1e-6: right(fr,'Free',128,1032,1607,WH,'modak',1.,0,1+.4*exp(-(t-FREE)/.06))
    q=t-PEEK
    if 0<q<1.35:                                        # a second balloon has a look, and thinks better of it
        y=-190+275*ease(q/.45)-1500*max(0,q-1.0)**1.5*3; sh=5*clamp((q-.55)/.2)*(q<1.05); balloon(fr,600+sh*sin(t*85),y,78,1-.05*(sh>0),1+.05*(sh>0),4*sin(q*5),t)
    k=22*exp(-z/.08)*cos(z*80) if z>=-1e-6 else 0
    if abs(k)>.6: fr=fr[np.clip(np.arange(H)-int(k),0,H-1)]
    return np.uint8(np.clip(fr,0,255)).tobytes()
def audio(path,sr=48000):
    from scipy.signal import butter,sosfilt,fftconvolve
    import scipy.io.wavfile as wv
    n=int(sr*DUR); x=np.arange(n)/sr; dry=np.zeros(n); wet=np.zeros(n); g=np.random.default_rng(4); fl=lambda k,c,s:sosfilt(butter(2,c,k,fs=sr,output='sos'),s); tt=lambda d:np.arange(int(d*sr))/sr; m=lambda k:440*2**((k-69)/12)
    def add(s,at,v,w=.2): i=int(at*sr); q=min(len(s),n-i); dry[i:i+q]+=v*s[:q]; wet[i:i+q]+=v*w*s[:q]
    def pizz(k,d=.6): q=tt(d); f=m(k); return np.tanh(1.5*(np.sin(2*np.pi*f*q)+.6*np.sin(4*np.pi*f*q)*np.exp(-q/.1)+.35*np.sin(6*np.pi*f*q)*np.exp(-q/.05)))*np.exp(-q/.17)*np.minimum(1,q/.003)
    def xyl(k,d=.7): q=tt(d); f=m(k); return (np.sin(2*np.pi*f*q)+.35*np.sin(2*np.pi*f*3.93*q)*np.exp(-q/.02))*np.exp(-q/.15)*np.minimum(1,q/.001)
    def slide(a,b,d,h=.3): q=tt(d); p=np.cumsum(a*(b/a)**(q/d))/sr; return (np.sin(2*np.pi*p)+h*np.sin(4*np.pi*p))*np.minimum(1,q/.012)*np.minimum(1,(d-q)/.025)
    def tick(f=5200): q=tt(.03); return np.sin(2*np.pi*f*q)*np.exp(-q/.004)
    def squeak(a,b,d): q=tt(d); f=a*(b/a)**(q/d)*(1+.05*np.sin(2*np.pi*31*q)); p=np.cumsum(f)/sr; return (np.sin(2*np.pi*p)+.6*np.sin(6*np.pi*p)+.35*np.sin(10*np.pi*p))*(.6+.4*np.sin(2*np.pi*43*q))*np.minimum(1,q/.02)*np.minimum(1,(d-q)/.03)
    for at,a,b,d in ((.02,130,260,.30),(.5,170,340,.30),(1.0,220,520,.32),(1.13,330,620,.30),(1.29,390,780,.30)): add(slide(a,b,d),at,.40)
    for at in np.r_[np.linspace(.12,.36,7),np.linspace(.6,.85,8),np.linspace(1.1,1.75,16)]: add(tick(g.uniform(4200,6800)),at,.22)
    for j,k in enumerate((45,52,45,52,45,52,45,52)): add(pizz(k),j*.25+.005,.5)
    def trem(at,d,ks,v,up=0.):                         # nervous strings
        q=tt(d); s=sum(((np.cumsum(m(k)*(1+up*q/d))/sr)%1)*2-1 for k in ks); s=fl('high',300,fl('low',3600,s))*(.55+.45*np.sin(2*np.pi*13*q))*(q/d)**1.1*np.minimum(1,(d-q)/.02); add(s,at,v,.4)
    trem(1.95,1.0,(69,72,75),.34,.06); add(squeak(700,980,.17),2.62,.45); add(squeak(820,1250,.15),2.83,.5); [add(pizz(k,.3),2.0+j*.25,.45) for j,k in enumerate((45,46,45,47))]
    q=tt(.55); add(fl('band',[500,2600],g.standard_normal(len(q)))*np.sin(np.pi*np.clip(q/.55,0,1))**1.5,PHEW-.05,.42); [add(xyl(k),PHEW+.02+.09*i,.32) for i,k in enumerate((79,76,72))]; add(pizz(48),PHEW+.02,.6)
    for j,k in enumerate((45,45,46,46,47,47,48)): add(pizz(k,.3),3.95+j*.13,.35+.05*j)
    trem(4.0,.86,(72,75,78,81),.24,.12); add(squeak(760,1000,.15),4.42,.22); add(squeak(900,1650,.24),4.62,.34)
    q=tt(.35); pop=g.standard_normal(len(q))*np.exp(-q/.012)*1.5+np.sin(2*np.pi*(95*q+4*(1-np.exp(-q/.012))))*np.exp(-q/.07)*1.4+.3*fl('high',2500,g.standard_normal(len(q)))*np.exp(-q/.08); add(fl('low',7000,np.tanh(pop*1.5)),POP,1.1,.6)
    for j,(t0,k) in enumerate(zip(LET,(60,64,67,72,76))): add(slide(m(k)*.7,m(k)*1.0,.11),t0,.34); add(xyl(k+12),t0+.05,.36); add(pizz(k-24),t0+.02,.5)
    for t0,k in zip(BLOOM,(84,88,91)): [add(xyl(k+d),t0+.03*i,.22,.6) for i,d in enumerate((0,4,7))]
    for j,k in enumerate((48,55,52,55,48,55,52,55)): add(pizz(k-12),6.1+j*.25,.6); add(tick(3500),6.225+j*.25,.12)
    for at,k in ((HEAD,72),(INFO,76),(INFO+.18,79),(FREE,84)): add(xyl(k),at,.42)
    add(slide(300,560,.35),PEEK+.05,.4); add(squeak(900,1300,.16),PEEK+.62,.4); add(squeak(1000,1500,.14),PEEK+.82,.42); add(slide(500,1900,.22),PEEK+1.02,.32)
    for k in (36,48,60,64,67,72,84): add(pizz(k,.8) if k<50 else xyl(k,1.),9.3,.5 if k<50 else .24,.5)
    k=tt(1.); out=[]
    for _ in 'LR': ir=fl('low',6000,g.standard_normal(len(k)))*np.exp(-k/.17); ir/=np.sqrt((ir**2).sum()); out.append(dry+fftconvolve(wet,ir)[:n])
    o=np.tanh(np.stack(out,1)*.9)*np.minimum(1,(DUR-x)/.25)[:,None]; wv.write(path,sr,np.int16(o/np.abs(o).max()*.7*32000))
def mix(video,out):
    o=subprocess.run(['ffmpeg','-hide_banner','-i','spiky.wav','-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr
    q=json.loads(o[o.rindex('{'):o.rindex('}')+1]); gain=min(-14-float(q['input_i']),7); print('measured',q['input_i'],'gain',round(gain,1))
    print('mix',subprocess.run(['ffmpeg','-y','-loglevel','error','-i',video,'-i','spiky.wav','-map','0:v','-map','1:a','-c:v','copy','-af',f'volume={gain}dB,aresample=192000,alimiter=limit=0.66:level=false:attack=1:release=40,aresample=48000','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-t',str(DUR),out]).returncode)
if __name__=='__main__':
    limb(np.array([[0.,0.],[1.,1.]]),1.,3,4,4,0.,0.,1.)
    if sys.argv[1]=='still':
        ts=[0,.5,1.1,1.5,2.3,2.93,3.5,4.3,4.93,5.0,5.07,5.2,5.5,5.9,6.4,7.0,8.7,9.9]; w,h=300,533
        with Pool(4) as p: R=p.map(frame,[int(round(q*FPS)) for q in ts],chunksize=1)
        c=Image.new('RGB',(6*w+50,3*h+20),'#888')
        for i,b in enumerate(R): c.paste(Image.frombytes('RGB',(W,H),b).resize((w,h),1),((i%6)*(w+10),(i//6)*(h+10)))
        c.save('spiky-sheet.png'); Image.frombytes('RGB',(W,H),R[-1]).save('spiky-last.png')
    elif sys.argv[1]=='audio': audio('spiky.wav')
    elif sys.argv[1]=='mix': mix('spiky-silent.mp4',sys.argv[2])
    else:
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','spiky-silent.mp4'],stdin=subprocess.PIPE)
        with Pool(4) as p:
            for b in p.imap(frame,range(N),chunksize=4): ff.stdin.write(b)
        ff.stdin.close(); print('ffmpeg',ff.wait())
