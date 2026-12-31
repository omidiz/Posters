import sys, os, subprocess, json, numpy as np
os.environ['NUMBA_NUM_THREADS']='1'
from math import sin,cos,exp,pi,radians,log
from multiprocessing import Pool
from PIL import Image
import art
from art import smooth,noise
from teaser_ha_ha import text,left,right,F,hx,clamp,ease,W,H,FPS,DUR,N,K,Y,T,C,P
WH=hx('#ffffff'); ML=lambda s,n='modak':F(n,1000).getlength(s)/1000
RISE,ZOOM,AND,TIP,SPLAT,FRY,TOAST=.45,2.2,2.72,3.12,3.75,3.85,5.0; HEAD,INFO,PRICE,FLIP,DOWN=6.2,6.5,6.95,7.75,8.42
EC=(580.,780.); EU=1240/2.12; YC=(EC[0]-.05*EU,EC[1]-.06*EU); YR=.375*EU
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); io=lambda u:u*u*(3-2*u); lerp=lambda a,b,u:a+(b-a)*u
norm=lambda v:np.array(v,float)/np.linalg.norm(v); LY=norm([-.5,-.6,.65])
def lay(fr,a,c,s=None): r=fr if s is None else fr[s]; r+=(c-r)*a[...,None]
def ball(fr,cx,cy,r,sy=1.,sx=1.):
    """sun and yolk are the same thing"""
    x0,x1,y0,y1=max(0,int(cx-r*sx-8)),min(W,int(cx+r*sx+9)),max(0,int(cy-r*sy-8)),min(H,int(cy+r*sy+9))
    if x1-x0<4 or y1-y0<4: return
    X,Y_=(xx[y0:y1,x0:x1]-cx)/r/sx,(yy[y0:y1,x0:x1]-cy)/r/sy; d=np.hypot(X,Y_); z=np.sqrt(np.clip(1-d*d,0,1)); l=np.clip(X*LY[0]+Y_*LY[1]+z*LY[2],0,1); yl=.22+.86*l**.8+.15*smooth(.75,1,d)*(X+Y_>0)
    b=np.clip((1-np.hypot(X-5/r,Y_-4/r))*r+.5,0,1); s=(slice(y0,y1),slice(x0,x1)); lay(fr,b,Y,s); lay(fr,art.screen(np.clip(1-yl,0,1).astype(np.float32),(d<1).astype(np.float32),9.4,radians(20),.76,.65),T,s)
# the rim: a mountain range when close, a broken shell when not
_r=np.random.default_rng(12); VX=np.r_[-1.05,np.sort(np.r_[np.linspace(-.92,.92,19)+_r.uniform(-.018,.018,19)]),1.05]; VY=np.where(np.arange(21)%2==0,_r.uniform(.03,.075,21),_r.uniform(-.105,-.03,21))
def shell(fr,cx,cy,R,ang,inkc):
    a=radians(ang); x0,x1,y0,y1=max(0,int(cx-R*1.25)),min(W,int(cx+R*1.25)),max(0,int(cy-R*1.3)),min(H,int(cy+R*1.3))
    if x1-x0<4 or y1-y0<4: return
    dx,dy=(xx[y0:y1,x0:x1]-cx)/R,(yy[y0:y1,x0:x1]-cy)/R; u,v=dx*cos(a)+dy*sin(a),-dx*sin(a)+dy*cos(a); rim=np.interp(u,VX,VY); d=np.hypot(u,v/1.22)
    m=np.clip((v-rim)*R*.7+.5,0,1)*np.clip((1-d)*R+.5,0,1); z=np.sqrt(np.clip(1-d*d,0,1)); nx,ny=u*cos(a)-v*sin(a),u*sin(a)+v*cos(a); l=np.clip(nx*LY[0]+ny*LY[1]+z*LY[2],0,1)
    near=np.sign(np.diff(VY))[np.clip(np.searchsorted(VX,u)-1,0,19)]; dep=v-rim
    lum=.42+.75*l-.62*(near>0)*np.exp(-dep/.075)-.10*np.exp(-dep/.02)
    s=(slice(y0,y1),slice(x0,x1)); lay(fr,m,WH,s); lay(fr,art.screen(np.clip(1-lum,0,1).astype(np.float32),(m>.5).astype(np.float32),8.4,radians(24),.76,.75),inkc,s)
_n=None
BUB=[(-.55,.38,.06),(-.42,.52,.04),(.52,-.42,.05),(.2,.66,.05),(-.62,-.1,.035),(.62,.12,.04),(-.2,-.68,.035),(.38,.56,.03)]
def egg(fr,t,g,cf,lift,wob,siz):
    """the fried egg: g spreads the white, cf is the cosine of the flip, wob wobbles, siz makes the edge fizz"""
    global _n
    if _n is None: _n=[np.asarray(Image.fromarray(noise(1000,1000,s,e).astype(np.float32)).resize((1240,1240),Image.BICUBIC)) for s,e in ((26,4),(9,8))]
    c=max(abs(cf),.10); cy=EC[1]-lift; y0,y1=max(0,int(cy-1.12*EU*c)),min(H,int(cy+1.12*EU*c)); X,Y_=(xx[y0:y1]-EC[0])/EU,(yy[y0:y1]-cy)/EU/c*(1 if cf>0 else -1)
    ox,oy=-.05,-.06; X=ox+(X-ox)*(1-.05*wob); Y_=oy+(Y_-oy)*(1+.05*wob); th=np.arctan2(Y_,X); r=np.hypot(X,Y_)
    Rr=.80+.085*np.sin(2*th+.6)+.075*np.sin(3*th+2.1)+.05*np.sin(5*th+.4)+.022*np.sin(9*th+1.); Rr=Rr*(g+(1-min(g,1))*.10*np.sin(4*th+1)*g)+siz*(.006*np.sin(17*th+t*31)+.006*np.sin(11*th-t*23))+.02*wob*np.sin(3*th+1); q=r/np.maximum(Rr,1e-3)
    ix=np.clip(((X/2.12+.5)*1240).astype(int),0,1239); iy=np.clip(((Y_/2.12+.5)*1240).astype(int),0,1239); n1,n2=_n[0][iy,ix],_n[1][iy,ix]
    lum=1.02-.10*smooth(.55,.9,q)-.55*smooth(.86,1.,q)*(1+.35*n1)-.10*np.clip(n1,0,2)*smooth(.4,.7,q)-.30*np.exp(-((q-.80-.03*n1)/.022)**2)*(np.sin(th-.7)>-.3)
    if cf>0:
        for j,(bx,by,br) in enumerate(BUB):
            br*=clamp((g-.8)*5)*(1+siz*.35*sin(t*(9+j*1.7)+j*2)); 
            if br<.006: continue
            d=np.hypot(X-bx,Y_-by)/br; lum-=.8*np.exp(-((d-1)/.28)**2)*(.45+.55*((X-bx+Y_-by)/(br*1.4)))
        lum-=.85*(1-smooth(.9,1.28,np.hypot(X-ox-.075,Y_-oy-.085)/.375))
    else: lum=.93-.42*np.clip(n1*.6+n2*.35,0,1.6)-.5*smooth(.84,1.,q)       # the underside is all lace and brown
    m=np.clip((1-q)*Rr*EU*min(1,c*1.6)+.5,0,1); s=(slice(y0,y1),slice(None)); b=np.zeros_like(m); b[4:,5:]=m[:-4,:-5]; lay(fr,b,WH,s); lay(fr,art.screen(np.clip(1-lum,0,1).astype(np.float32),(m>.5).astype(np.float32),9.4,radians(20),.76,.65),T,s)
    if cf>-.25: k=max(cf,.42); ball(fr,YC[0],cy-.06*EU*c-(1-k)*.12*EU,YR*(1+.0*wob),k*(1-.06*wob),1+.05*wob)
def frame(i):
    t=i/FPS; fr=np.empty((H,W,3),np.float32); z=t-SPLAT
    if z<0:
        day=io(clamp(t/2.3)); fr[:]=C; g=np.clip((yy-1180)/1000+1.42*day+.10,0,1); g=np.where(g>.97,1.3,g); lay(fr,art.screen((g**1.5*.98+.0).astype(np.float32),np.ones((H,W),np.float32),17.,radians(15),.80,.6),P)
        if day>.9: fr+=(P-fr)*((g-.6)/.4*clamp((day-.9)*10)).clip(0,1)[...,None]
        rs=1-(1-clamp(t/1.95))**2.2; u=io(clamp((t-ZOOM)/.62)); jig=.05*exp(-max(0,t-1.95)/.12)*sin((t-1.95)*30) if t>1.95 else 0; land=.09*exp(-max(0,t-ZOOM-.6)/.10)*cos((t-ZOOM-.6)*24) if t>ZOOM+.6 else 0
        sx_,sy_=540,lerp(1235,610,rs); R=exp(lerp(log(1560),log(345),u)); scx,scy=lerp(470,540,u),lerp(1290,905,u); p=clamp((t-TIP)/.40); wv=io(p); bx,by,br=lerp(sx_,540,u),lerp(sy_,832,u),lerp(238,196,u)
        an=0; 
        if t>TIP: scy-=430*wv; an=(8*sin(p*pi*2)*(1-p))+150*wv; by-=430*wv; scx+=70*wv
        fall=clamp((t-(TIP+.36))/(SPLAT-TIP-.36)); 
        if fall>0: bx,by,br=lerp(bx,YC[0],fall),lerp(by,YC[1],fall**1.8),lerp(br,YR,fall); scy-=1500*fall**1.4; an+=60*fall
        st=.22*sin(pi*fall)
        if fall>0: shell(fr,scx,scy,R,an,C); ball(fr,bx,by,br,1+st,1-st*.6)
        else: ball(fr,bx,by,br*(1+.12*land),1+jig-land,1-jig+land); shell(fr,scx,scy,R*(1+.12*land),an,C)
        if t>=RISE and t<ZOOM+.12: q=t-RISE; s=430; text(fr,'Rise',s,540,1660-.741*s+900*io(clamp((t-ZOOM)/.12))-(1-ease(q/.35))*-260,C,alpha=clamp(q/.05),sx=1+.05*jig*10)
        if AND<=t: q=t-AND; s=300; k=1+.3*exp(-q/.05); text(fr,'and…',s,540,1560-.741*s,C,sx=k,sy=k)
    else:
        rad=260+7500*z; fr[:]=T; day=None
        if rad<1700: fr[:]=P; lay(fr,np.clip(rad-np.hypot(xx-YC[0],yy-YC[1]),0,1),T)
        g=1+.13*exp(-(z-.16)/.10)*cos((z-.16)*22) if z>.16 else .42+.69*ease(z/.16); wob=.9*exp(-z/.28)*sin(z*21); siz=1.*exp(-max(0,z-1.5)/1.2)*.8+.2
        cf,lift=1.,0.; f=t-FLIP
        if -.22<f<0: lift=-34*sin(pi/2*(f+.22)/.22)
        elif 0<=f<DOWN-FLIP: u=f/(DOWN-FLIP); lift=330*4*u*(1-u)-34*(1-u)**3; cf=cos(2*pi*io(u)*1.0)
        elif f>=0: h=t-DOWN; wob+=1.5*exp(-h/.17)*cos(h*22); siz+=exp(-h/.4)
        if t>9.45: siz*=clamp((9.75-t)/.3)
        if FRY<=t<TOAST-.02:                                # last word of the caption
            q=t-FRY; s=440; k=1+.35*exp(-q/.05)*cos(q*20); jj=2.5*siz; egg(fr,t,g,cf,lift,wob,siz); text(fr,'fry.',s,540+jj*sin(t*77),1452-.741*s+(700*((t-TOAST+.14)/.12)**2 if t>TOAST-.14 else 0),K,sx=k,sy=k)
        elif t<TOAST: egg(fr,t,g,cf,lift,wob,siz)
        air=0<f<DOWN-FLIP
        te=t-HEAD
        if te>0:
            q=ease(te/.25); left(fr,'Tallow Street Hall',48,48,262,WH,'modak',q,-16*(1-q)); right(fr,'Sunday 5 September',42,1032,262,WH,'asap7',q,-16*(1-q))
        if t>=TOAST:
            egg(fr,t,g,cf,lift,wob,siz); sz=int(990/ML('Sunny')); x=46.
            for j,ch in enumerate('Sunny'):                  # up like toast
                q=t-TOAST-.055*j; w=ML('Sunny'[:j+1])*sz-ML(ch)*sz/2
                if q<0: continue
                dy=620*(1-ease(q/.13))-95*sin(pi*clamp((q-.07)/.27))*(q>.07)+(11*exp(-(q-.34)/.06)*cos((q-.34)*34) if q>.34 else 0); h=t-DOWN; dy-=(20*exp(-h/.08)*abs(cos(h*20-j*.5)) if h>0 else 0); text(fr,ch,sz,x+w,1428-.741*sz,K,dy=dy,ang=(5 if j%2 else -5)*sin(pi*clamp(q/.34)))
        if te>0:
            for l,s,b,fo,t0 in (('Big breakfast, 8 until noon',54,1562,'asap7',INFO),('Toast without limit.',39,1616,'asap5',INFO+.18)):
                q=ease((t-t0)/.25)
                if q>0: left(fr,l,s,48,b,WH,fo,q,20*(1-q))
            if t>=PRICE-1e-6: right(fr,'$7',128,1032,1607,WH,'modak',1.,0,1+.4*exp(-(t-PRICE)/.06))
    k=sum(a*exp(-(t-b)/.08)*cos((t-b)*78) for a,b in ((20,SPLAT),(9,TOAST),(15,DOWN)) if t>=b-1e-6)
    if abs(k)>.6: fr=fr[np.clip(np.arange(H)-int(k),0,H-1)]
    return np.uint8(np.clip(fr,0,255)).tobytes()
def audio(path,sr=48000):
    from scipy.signal import butter,sosfilt,fftconvolve
    import scipy.io.wavfile as wv
    n=int(sr*DUR); x=np.arange(n)/sr; dry=np.zeros(n); wet=np.zeros(n); g=np.random.default_rng(6); fl=lambda k,c,s:sosfilt(butter(2,c,k,fs=sr,output='sos'),s); tt=lambda d:np.arange(int(d*sr))/sr; m=lambda k:440*2**((k-69)/12)
    def add(s,at,v,w=.2): i=int(at*sr); q=min(len(s),n-i); dry[i:i+q]+=v*s[:q]; wet[i:i+q]+=v*w*s[:q]
    def flute(k,d): q=tt(d+.05); p=np.cumsum(m(k)*(1+.006*np.sin(2*np.pi*5.5*q)*np.clip(q/.15,0,1)))/sr; return (np.sin(2*np.pi*p)+.28*np.sin(4*np.pi*p)+.08*np.sin(6*np.pi*p)+.05*fl('band',[1500,5000],g.standard_normal(len(q))))*np.minimum(1,q/.03)*np.clip((d+.05-q)/.06,0,1)
    def pizz(k,d=.6): q=tt(d); f=m(k); return np.tanh(1.5*(np.sin(2*np.pi*f*q)+.6*np.sin(4*np.pi*f*q)*np.exp(-q/.1)+.35*np.sin(6*np.pi*f*q)*np.exp(-q/.05)))*np.exp(-q/.17)*np.minimum(1,q/.003)
    def xyl(k,d=.7): q=tt(d); f=m(k); return (np.sin(2*np.pi*f*q)+.35*np.sin(2*np.pi*f*3.93*q)*np.exp(-q/.02))*np.exp(-q/.15)*np.minimum(1,q/.001)
    def pad(ks,d,b=1500): q=tt(d); s=sum(sum(((m(k)*(1+e)*q)%1)*2-1 for e in (-.003,.003)) for k in ks); return fl('low',b,s)*np.minimum(1,q/.4)*np.minimum(1,(d-q)/.25)
    def slide(a,b,d): q=tt(d); p=np.cumsum(a*(b/a)**(q/d))/sr; return (np.sin(2*np.pi*p)+.3*np.sin(4*np.pi*p))*np.minimum(1,q/.012)*np.minimum(1,(d-q)/.025)
    def whoosh(d): q=tt(d); return fl('band',[500,2600],g.standard_normal(len(q)))*np.sin(np.pi*q/d)**2
    u=.172                                                                  # Grieg's sunrise, in a hurry
    for j,k in enumerate((79,76,74,72,74,76,79,76,74,72,74,76)): add(flute(k,u*.98),.06+j*u,.42,.5)
    add(pad((48,55,60,64),2.35),0.,.055,.5)
    for at,f0 in ((.35,3300),(.62,3900),(1.25,3500),(1.42,4200),(1.9,3700)):
        for i in range(3): q=tt(.055); add(np.sin(2*np.pi*np.cumsum(f0*(1+.18*np.sin(np.pi*q/.055)))/sr)*np.sin(np.pi*q/.055),at+i*.075,.07,.6)
    add(whoosh(.6),ZOOM,.5); add(slide(880,300,.55),ZOOM+.02,.22); add(pizz(43),ZOOM+.6,.8); [add(xyl(k),AND+i*.1,.3) for i,k in enumerate((67,71))]
    def crack(): q=tt(.12); return fl('high',1200,g.standard_normal(len(q)))*sum(np.where(q>a,np.exp(-np.maximum(q-a,0)/.004),0) for a in (0,.021,.034,.062))
    add(crack(),TIP,1.6); add(crack(),TIP+.2,1.1); add(slide(350,760,.32),TIP+.02,.24); add(slide(1300,360,.26),SPLAT-.27,.34)
    def splat(): q=tt(.4); return np.tanh(2*np.sin(2*np.pi*(62*q+3*(1-np.exp(-q/.03))))*np.exp(-q/.10))+.8*fl('band',[250,1800],g.standard_normal(len(q)))*np.exp(-q/.05)
    add(splat(),SPLAT,1.1); add(splat(),DOWN,.95)
    siz=fl('high',2600,g.standard_normal(n)); cr=np.zeros(n); ix=g.integers(int(SPLAT*sr),n-3000,900); cr[ix]=g.uniform(-1,1,900)*g.uniform(.2,1,900)**2; cr=fl('band',[1500,7500],cr)*9
    env=np.where(x<SPLAT,0,.16+.75*np.exp(-np.maximum(x-SPLAT-.1,0)/.9))*np.clip((x-SPLAT)/.05,0,1); env+=np.where(x>DOWN,.55*np.exp(-np.maximum(x-DOWN,0)/.45),0); env*=np.where((x>FLIP)&(x<DOWN),.12,1); dry+=(siz*.50+cr*1.5)*env
    add(xyl(60),FRY,.4); add(pizz(36),FRY,.7)
    q=tt(.2); add((np.sin(2*np.pi*230*q)+.7*g.standard_normal(len(q)))*np.exp(-q/.012)+.5*np.where(q>.05,np.sin(2*np.pi*1450*q)*np.exp(-(q-.05)/.02),0),TOAST-.05,.9)                # ka-chunk
    q=tt(.5); add(np.sin(2*np.pi*np.cumsum(260*(1+.3*np.exp(-q/.12)*np.sin(2*np.pi*22*q)))/sr)*np.exp(-q/.12),TOAST,.5); q=tt(1.2); add(np.sin(2*np.pi*2093*q)*np.exp(-q/.35)+.4*np.sin(2*np.pi*4190*q)*np.exp(-q/.15),TOAST+.28,.28,.4)
    for j,k in enumerate((72,76,79,84,88)): add(xyl(k),TOAST+.055*j,.36)
    for j,k in enumerate((48,55,53,55,48,55,53,55,48)):
        add(pizz(k-12),5.5+j*.25,.65); q=tt(.05); add(fl('high',6000,g.standard_normal(len(q)))*np.exp(-q/.012),5.625+j*.25,.18)
    for at,k in ((HEAD,72),(INFO,76),(INFO+.18,79),(PRICE,84)): add(xyl(k),at,.42)
    add(slide(330,1250,.36),FLIP,.32); add(slide(1250,420,.28),FLIP+.38,.30); add(whoosh(.3),FLIP,.4)
    for j,(at,ks) in enumerate(((8.95,(60,64,67)),(9.15,(48,60,67,72,76)))): [add(xyl(k) if k>50 else pizz(k,.8),at,.30,.5) for k in ks]; add(pizz(36 if j else 43,.7),at,.6)
    k=tt(1.2); out=[]
    for _ in 'LR': ir=fl('low',6000,g.standard_normal(len(k)))*np.exp(-k/.22); ir/=np.sqrt((ir**2).sum()); out.append(dry+fftconvolve(wet,ir)[:n])
    o=np.tanh(np.stack(out,1)*.9)*np.minimum(1,(DUR-x)/.25)[:,None]; wv.write(path,sr,np.int16(o/np.abs(o).max()*.7*32000))
def mix(video,out):
    o=subprocess.run(['ffmpeg','-hide_banner','-i','sunny.wav','-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr
    q=json.loads(o[o.rindex('{'):o.rindex('}')+1]); gain=min(-14-float(q['input_i']),7); print('measured',q['input_i'],'gain',round(gain,1))
    print('mix',subprocess.run(['ffmpeg','-y','-loglevel','error','-i',video,'-i','sunny.wav','-map','0:v','-map','1:a','-c:v','copy','-af',f'volume={gain}dB,aresample=192000,alimiter=limit=0.66:level=false:attack=1:release=40,aresample=48000','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-t',str(DUR),out]).returncode)
if __name__=='__main__':
    if sys.argv[1]=='still':
        ts=[0,.8,1.9,2.47,2.9,3.3,3.5,3.67,3.77,3.9,4.5,5.07,5.23,6.0,7.93,8.1,8.27,9.9]; w,h=300,533
        with Pool(4) as p: R=p.map(frame,[int(round(q*FPS)) for q in ts],chunksize=1)
        c=Image.new('RGB',(6*w+50,3*h+20),'#888')
        for i,b in enumerate(R): c.paste(Image.frombytes('RGB',(W,H),b).resize((w,h),1),((i%6)*(w+10),(i//6)*(h+10)))
        c.save('sunny-sheet.png'); Image.frombytes('RGB',(W,H),R[-1]).save('sunny-last.png')
    elif sys.argv[1]=='audio': audio('sunny.wav')
    elif sys.argv[1]=='mix': mix('sunny-silent.mp4',sys.argv[2])
    else:
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','sunny-silent.mp4'],stdin=subprocess.PIPE)
        with Pool(4) as p:
            for b in p.imap(frame,range(N),chunksize=4): ff.stdin.write(b)
        ff.stdin.close(); print('ffmpeg',ff.wait())
