import sys, os, subprocess, json, numpy as np
os.environ['NUMBA_NUM_THREADS']='1'
from math import sin,cos,exp,pi,radians,sqrt
from numba import njit
from multiprocessing import Pool
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.interpolate import PchipInterpolator as Pch
import art
from teaser_ha_ha import text,left,right,F,hx,clamp,ease,W,H,FPS,DUR,N,K,Y,T,C,P
WH,M=hx('#ffffff'),hx('#9fe3c4'); ML=lambda s,n='modak':F(n,1000).getlength(s)/1000
T0=5.236; X1,X2,X3,DONE,SLAM=2.0,2.75,3.4,4.0,5.0; INFO,PRICE,TUG=6.75,7.25,8.15; CX,CY,U,G=536.,719.,145.5,.6
CAPS=((0.,'It’s easy.',0),(X1-.12,'Under,',-1),(X2-.12,'over,',1),(X3-.12,'under,',-1),(DONE,'done!',0))
_a=.12; ROT=np.array([[cos(_a),-sin(_a),0],[sin(_a),cos(_a),0],[0,0,1]])
f=lambda t:np.c_[np.sin(t)+2*np.sin(2*t),np.cos(t)-2*np.cos(2*t),-1.05*np.sin(3*t)]@ROT
HEAD=Pch([-.05,.35,1.0,X1,X2,X3,DONE,99],[-.95,.25,1.55,3.41,4.96,5.52,2*pi,2*pi])
def curve(t):
    """centre line of the rope: a straight lead-in from off the page, then along the knot; always one knot long"""
    s=np.linspace(-2*pi,0,1300)+float(HEAD(t)); p0=f(np.array([T0]))[0]; d=(f(np.array([T0+.01]))[0]-f(np.array([T0-.01]))[0])/.02; Q=f(T0+np.maximum(s,0)); u=np.minimum(s,0)[:,None]
    Q=Q+np.concatenate([u*d[:2],u*d[2]*np.exp(3*u)],1); w=.13*clamp((4.3-t)/1.5); Q[:,0]+=w*np.sin(2.3*s+3.1*t); Q[:,1]+=w*np.cos(1.9*s+2.3*t); return Q,s
@njit(cache=True)
def rope(w,h,cx,cy,k,Q,rad,cap):
    """tube through Q seen from the front: height map by splatting spheres, then light with real soft shadows"""
    z=np.full((h,w),-99.); id_=np.zeros((h,w),np.int32); n=Q.shape[0]; L=(-.5015,.6219,.6018)
    for q in range(n):
        x0=cx+Q[q,0]*k; y0=cy-Q[q,1]*k; R=rad*k
        for j in range(max(0,int(y0-R)),min(h,int(y0+R)+2)):
            for i in range(max(0,int(x0-R)),min(w,int(x0+R)+2)):
                d=R*R-(i-x0)**2-(j-y0)**2
                if d>0:
                    v=Q[q,2]+sqrt(d)/k
                    if v>z[j,i]: z[j,i]=v; id_[j,i]=q
    lum=np.zeros((h,w),np.float32); mask=np.zeros((h,w),np.float32); tip=np.zeros((h,w),np.float32); st=9
    for j in range(h):
        for i in range(w):
            if z[j,i]<-50: continue
            q=id_[j,i]; x=(i-cx)/k; y=-(j-cy)/k; zz=z[j,i]; a=(x-Q[q,0])/rad; b=(y-Q[q,1])/rad; c=(zz-Q[q,2])/rad
            l=max(0.,a*L[0]+b*L[1]+c*L[2]); sh=1.
            if l>0:
                for m in range(0,n,st):
                    vx,vy,vz=Q[m,0]-x,Q[m,1]-y,Q[m,2]-zz; al=vx*L[0]+vy*L[1]+vz*L[2]
                    if al>.25:
                        pd=sqrt(max(0.,vx*vx+vy*vy+vz*vz-al*al))-rad; sh=min(sh,max(0.,7*pd/al))
            s=max(0.,(a*L[0]+b*L[1]+c*(L[2]+1))/1.79)**34
            lum[j,i]=.05+(.92*l+.55*s)*(.12+.88*sh)-.35*(1-c)**4; mask[j,i]=1
            if q<cap or q>=n-cap: tip[j,i]=1
    return lum,mask,tip
def pose(t):
    """turn about the upright axis, squash, thickness, tremble"""
    ry=0.; sx=sy=1.; rad=.43; tr=clamp((t-4.5)/.45)*(t<SLAM); rad-=.05*tr; sx=sy=1-.05*tr; dx=5*tr*sin(t*88)
    if t>=SLAM:
        z=t-SLAM; rad=.62*(1+.16*exp(-z/.10)*cos(z*24)); q=min(1,z/1.5); ry=2*pi*(1-(1-q)**3); b=.10*exp(-z/.13)*cos(z*22); sx=1+b; sy=1-b
        g=t-TUG
        if g>0:                                   # somebody pulls; it only gets tighter
            if g<.38: e=ease(g/.38); sy+=.075*e; sx-=.075*e; rad*=1-.09*e; ry+=.42*e; dx=2.5*sin(t*95)*e
            else: g-=.38; e=exp(-g/.17)*cos(g*21); sy+=.075*e; sx-=.075*e; rad*=1-.09*e; ry+=.42*e
    return ry,sx,sy,rad,dx
Yb0,Yb1=0,1340
def knot(fr,t):
    Q,s=curve(t); ry,sx,sy,rad,dx=pose(t); c,s_=cos(ry),sin(ry); Q=np.c_[(Q[:,0]*c+Q[:,2]*s_)*sx,Q[:,1]*sy,-Q[:,0]*s_+Q[:,2]*c]; w,h=int(W*G),int((Yb1-Yb0)*G)
    lum,m,tip=rope(w,h,(CX+dx)*G,(CY-Yb0)*G,U*G,np.ascontiguousarray(Q),rad,95); up=lambda a:np.asarray(Image.fromarray(a.astype(np.float32)).resize((W,Yb1-Yb0),Image.BICUBIC))
    lum=np.where(m>0,lum,1); mm=up(gaussian_filter(m,.8)); k=up(lum); reg=fr[Yb0:Yb1]
    b=np.zeros((Yb1-Yb0,W),np.float32); b[5:,6:]=np.clip((mm-.5)*4+.5,0,1)[:-5,:-6]; reg+=(P-reg)*b[...,None]
    if t<SLAM+.3:                                 # red whipped ends, until they are pulled into the knot
        a=np.zeros_like(b); a[5:,6:]=np.clip((up(gaussian_filter(tip,.8))-.5)*4+.5,0,1)[:-5,:-6]; reg+=(T-reg)*(a*b*clamp((SLAM+.3-t)/.3))[...,None]
    reg+=(C-reg)*art.screen(np.clip(1-k,0,1).astype(np.float32),(mm>.5).astype(np.float32),9.1,radians(22),.76,.68)[...,None]
def frame(i):
    t=i/FPS; fr=np.empty((H,W,3),np.float32); z=t-SLAM; fr[:]=Y if z>=-1e-6 else M
    if z<0:
        j=max(k for k in range(len(CAPS)) if t>=CAPS[k][0]-1e-6); t0,w,d=CAPS[j]; q=t-t0; e=(1-ease(q/.14)) if d else 0; sz=min(314,int(984/ML(w))); tr=clamp((t-4.5)/.45); sc=1+(.18*exp(-q/.05) if not d and j else 0)
        if j: p=CAPS[j-1]; o=ease(q/.12); s2=min(314,int(984/ML(p[1]))); text(fr,p[1],s2,540,1488-.741*s2,C,dy=(620*o if d>0 else -120*o if d<0 else 0),alpha=(1-o) if d<=0 else 1) if o<1 and d else None
        text(fr,w,sz,540+4*tr*sin(t*80),1488-.741*sz,C,dy=-e*d*560,sx=sc*(1-.04*tr),sy=sc*(1-.04*tr),ang=2*tr*sin(t*57))
    if z>=-1e-6:
        x=50.; tg=t-TUG-.38
        for j,ch in enumerate('Knotty'):
            v=z-j*.045; w=ML('Knotty'[:j+1])*314-ML(ch)*314/2
            if v>=-1e-6: sq=.55*exp(-v/.055); jl=(16*exp(-(tg-j*.03)/.09)*cos((tg-j*.03)*28) if tg>j*.03 else 0); text(fr,ch,314,x+w,1428-.741*314,C,sx=1+sq,sy=1+sq,dy=-jl,ang=(12 if j%2 else -12)*exp(-v/.09)*cos(v*25))
    knot(fr,t)
    te=t-6.45
    if te>0:
        q=ease(te/.25); left(fr,'Tallow Street Hall',48,48,262,C,'modak',q,-20*(1-q)); right(fr,'9 and 10 March',42,1032,262,C,'asap7',q,-20*(1-q))
        for l,s,b,fo,t0 in (('A conference on hard problems',54,1562,'asap7',INFO),('Two days of talks and actual rope.',39,1616,'asap5',INFO+.2)):
            q=ease((t-t0)/.25)
            if q>0: left(fr,l,s,48,b,C,fo,q,20*(1-q))
        if t>=PRICE-1e-6: right(fr,'$75',128,1032,1607,C,'modak',1.,0,1+.4*exp(-(t-PRICE)/.06))
    k=(18*exp(-z/.09)*cos(z*75) if z>=-1e-6 else 0)+(7*exp(-(t-TUG-.38)/.08)*cos((t-TUG-.38)*80) if t>=TUG+.38 else 0)
    if abs(k)>.6: fr=fr[np.clip(np.arange(H)-int(k),0,H-1)]
    return np.uint8(np.clip(fr,0,255)).tobytes()
def audio(path,sr=48000):
    from scipy.signal import butter,sosfilt,fftconvolve,lfilter
    import scipy.io.wavfile as wv
    n=int(sr*DUR); x=np.arange(n)/sr; dry=np.zeros(n); wet=np.zeros(n); g=np.random.default_rng(9); fl=lambda k,c,s:sosfilt(butter(2,c,k,fs=sr,output='sos'),s); tt=lambda d:np.arange(int(d*sr))/sr
    def add(s,at,v,w=.2):
        i=int(at*sr); m=min(len(s),n-i); dry[i:i+m]+=v*s[:m]; wet[i:i+m]+=v*w*s[:m]
    def banjo(f,d=.7,r=.985):
        P_=int(round(sr/f-.5)); e=np.zeros(int(d*sr)); b=g.uniform(-1,1,P_); e[:P_]=b-b.mean(); aa=np.zeros(P_+2); aa[0]=1; aa[P_]=aa[P_+1]=-r*.5; s=fl('high',180,lfilter([1],aa,e)); return s/np.abs(s).max()*np.minimum(1,(d-np.arange(len(s))/sr)/.05)
    def bass(f,d=.45): q=tt(d); return np.tanh(1.7*(np.sin(2*np.pi*f*q)+.5*np.sin(4*np.pi*f*q)*np.exp(-q/.08)))*np.exp(-q/.15)*np.minimum(1,q/.004)
    def slide(a,b,d): q=tt(d); return np.sin(2*np.pi*np.cumsum(a*(b/a)**(q/d))/sr)*np.minimum(1,q/.015)*np.minimum(1,(d-q)/.03)
    def click(f=1500): q=tt(.08); return (np.sin(2*np.pi*f*q)+.5*g.standard_normal(len(q)))*np.exp(-q/.008)
    m=lambda k:440*2**((k-69)/12)
    roll=(67,72,76,79,72,76,79,76)                                         # a bright banjo roll in C, then F and G
    for j in range(32):
        t=j*.125; o=(0,0,5,7)[min(3,j//8)]; o={0:0,1:0,2:5,3:7}[min(3,j//8)]; add(banjo(m(roll[j%8]+o-(12 if o>=5 else 0))),t+.005,.42)
    for j in range(8): o=(0,0,0,0,5,5,7,7)[j]; add(bass(m((36 if j%2==0 else 43)+o-(12 if o==7 and j%2 else 0))),j*.5,.6); add(click(),j*.5+.25,.12)
    for t,a,b in ((X1-.12,900,380),(X2-.12,420,980),(X3-.12,900,380)): add(slide(a,b,.24),t,.3)
    for t,ns in ((DONE,(60,64,67,72)),(DONE+.2,(60,67,72,76))): [add(banjo(m(k),1.,.99),t,.34) for k in ns]
    add(bass(m(36),.6),DONE,.7); add(bass(m(36),.6),DONE+.2,.7)
    def creak(d,f0,f1):                                                     # stick and slip of a rope under load
        q=tt(d); fr_=f0*(f1/f0)**(q/d)*(1+.12*np.sin(2*np.pi*7*q)); ph=np.cumsum(fr_)/sr; e=np.exp(-((ph%1)/.16)); s=e*(.6*np.sin(2*np.pi*620*q*(1+.25*q/d))+.5*np.sin(2*np.pi*1130*q)+.5*fl('band',[400,3000],g.standard_normal(len(q)))); return s*np.minimum(1,q/.05)*np.minimum(1,(d-q)/.02)*(.35+.65*q/d)
    add(creak(.52,22,75),4.46,2.6); add(creak(.38,35,90),TUG,2.4)
    q=tt(.6); th=np.tanh(2.4*np.sin(2*np.pi*(58*q+3.2*(1-np.exp(-q/.025))))*np.exp(-q/.13)); add(th,SLAM,1.0); add(th,TUG+.38,.6); q=tt(1.4); add(fl('high',4500,g.standard_normal(len(q)))*np.exp(-q/.33),SLAM,.3)
    q=tt(.6); bo=np.sin(2*np.pi*np.cumsum(170*(1+.25*np.exp(-q/.2)*np.sin(2*np.pi*14*q)))/sr)*np.exp(-q/.17); add(bo,TUG+.38,.6)
    for k in (48,54,60,63,66): add(banjo(m(k),1.2,.993),SLAM,.34)           # wrong chord, right moment
    run=(84,83,79,78,76,75,72,71,67,66,64,63,60)                            # tumbling down as the knot spins
    for j,k in enumerate(run): add(banjo(m(k),.5),SLAM+.17+1.3*(j/12)**1.25,.85)
    for j,k in enumerate((48,43,40,36)): add(bass(m(k)),SLAM+.4+j*.27,.6)
    for j,k in enumerate((36,43,36,43,36,43)): add(bass(m(k)),6.5+j*.25 if j<6 else 0,.5)
    for t,ns in ((6.5,(72,)),(INFO,(76,)),(INFO+.2,(79,)),(PRICE,(84,76))): [add(banjo(m(k),.9,.99),t,.42) for k in ns]
    for t,ns in ((9.0,(60,67,72,76)),(9.2,(48,60,67,72,84))): [add(banjo(m(k),1.,.991),t,.30) for k in ns]; add(bass(m(36),.6),t,.6)
    k=tt(1.); out=[]
    for _ in 'LR': ir=fl('low',6000,g.standard_normal(len(k)))*np.exp(-k/.17); ir/=np.sqrt((ir**2).sum()); out.append(dry+fftconvolve(wet,ir)[:n])
    o=np.tanh(np.stack(out,1)*.9)*np.minimum(1,(DUR-x)/.3)[:,None]; wv.write(path,sr,np.int16(o/np.abs(o).max()*.7*32000))
def mix(video,out):
    o=subprocess.run(['ffmpeg','-hide_banner','-i','knotty.wav','-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr
    q=json.loads(o[o.rindex('{'):o.rindex('}')+1]); gain=min(-14-float(q['input_i']),6); print('measured',q['input_i'],'gain',round(gain,1))
    print('mix',subprocess.run(['ffmpeg','-y','-loglevel','error','-i',video,'-i','knotty.wav','-map','0:v','-map','1:a','-c:v','copy','-af',f'volume={gain}dB,alimiter=limit=0.66:level=false:attack=1:release=40','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-t',str(DUR),out]).returncode)
if __name__=='__main__':
    rope(8,8,4.,4.,2.,np.zeros((20,3)),.5,2)
    if sys.argv[1]=='still':
        ts=[0,.5,1.2,1.93,2.2,2.7,3.1,3.35,3.8,4.1,4.8,5.0,5.13,5.4,5.7,7.0,8.5,9.9]; w,h=300,533
        with Pool(4) as p: R=p.map(frame,[int(round(q*FPS)) for q in ts],chunksize=1)
        c=Image.new('RGB',(6*w+50,3*h+20),'#888')
        for i,b in enumerate(R): c.paste(Image.frombytes('RGB',(W,H),b).resize((w,h),1),((i%6)*(w+10),(i//6)*(h+10)))
        c.save('knotty-sheet.png'); Image.frombytes('RGB',(W,H),R[-1]).save('knotty-last.png')
    elif sys.argv[1]=='audio': audio('knotty.wav')
    elif sys.argv[1]=='mix': mix('knotty-silent.mp4',sys.argv[2])
    else:
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','knotty-silent.mp4'],stdin=subprocess.PIPE)
        with Pool(4) as p:
            for b in p.imap(frame,range(N),chunksize=4): ff.stdin.write(b)
        ff.stdin.close(); print('ffmpeg',ff.wait())
