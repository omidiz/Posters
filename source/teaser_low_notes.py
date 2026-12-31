import sys, os, subprocess, json, inspect, re, numpy as np
os.environ['NUMBA_NUM_THREADS']='1'
from math import sin,cos,exp,pi,log,radians
from multiprocessing import Pool
from PIL import Image
import art
from teaser_ha_ha import text,left,right,F,hx,clamp,ease,W,H,FPS,DUR,N,K,Y,T,C
WH,M=hx('#ffffff'),hx('#9fe3c4')
PL=(.3,1.0,1.7,2.4); SINK=3.05; BOW=3.74; S16=.17; TURN=BOW+8*S16; END=BOW+16*S16
def model():
    """the poster's cello, tone map only and without its strings (those are drawn live)"""
    if os.path.exists('cel.npz'): return
    v=sys.argv; sys.argv=v[:1]; src=open('art3.py').read().split('\n'); src='\n'.join(l for l in src if 'sys.argv' not in l); import types; art3=types.ModuleType('a3'); exec(src,art3.__dict__); sys.argv=v
    s=src[src.index('def cello'):]; s=s[:s.index('\ndef ',5)]; s=re.sub(r"\n    for i in \(-1\.5.*?\n(?=    out\()","\n",s,flags=re.S); assert '-1.5' not in s
    s=re.sub(r"    part\(\[\(cx-5,1420\).*\n","",s); g=dict(vars(art3)); g['out']=lambda lum,mask,*a,**k:np.savez('cel.npz',l=lum.astype(np.float32),m=mask.astype(np.float32)); exec(s,g); g['cello']()
_c=None
io=lambda u:u*u*u*(u*(6*u-15)+10)
def cam(t):
    u=io(clamp((t-BOW+.12)/1.95)); k=np.exp(log(11)*(1-u)+log(1.152)*u); v=(1/k-1/11)/(1/1.152-1/11); a=radians(-9)*u; return k,a,540+(807.8-540)*v,960+(849.7-960)*v,u      # page place of model point (310,930)
def tone(k,a,px,py):
    global _c
    if _c is None: z=np.load('cel.npz'); _c=[Image.fromarray(np.pad(z[q],((0,0),(40,40)),mode='edge' if q=='l' else 'constant')) for q in 'lm']
    c,s=cos(a)/k*2,sin(a)/k*2; A=(c,s,(310*2+40)-(c*px+s*py),-s,c,930*2-(-s*px+c*py)); return [np.asarray(q.transform((W,H),Image.AFFINE,A,Image.BILINEAR)) for q in _c]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
lay=lambda fr,a,col,s=slice(None):None
def over(fr,a,col): fr+=(col-fr)*a[...,None]
GA=(1.7,1.32,1.02,.78); FQ=(4.2,6.,8.,10.); IDX=(-1.5,-.5,.5,1.5)          # C G D A, left to right
BACH=[1,2,3,3,3,2,3,2, 1,2,3,3,3,2,3,2]
def swing(i,t):
    """how far string i is swinging (0..1) and its phase"""
    A,ph=0.,0.
    t0=PL[3-i]
    if t>=t0: A=exp(-(t-t0)/(1.0 if i==0 else .62)); ph=(t-t0)*FQ[i]*2*pi
    if t>=BOW: A*=exp(-(t-BOW)/.1)
    for j,s in enumerate(BACH):
        z=t-BOW-j*S16
        if s==i and z>=0: 
            q=.75*exp(-max(0,z-S16)/.12)
            if q>A: A,ph=q,z*FQ[i]*2*pi+pi/2
    z=t-END
    if z>=0: q=(1 if i==0 else .7)*exp(-max(0,z-1.7)/.7); A,ph=(q,z*FQ[i]*2*pi+pi/2) if q>A else (A,ph)
    return A,ph
def strings(fr,t,k,a,px,py,u):
    c,s=cos(a),sin(a); dx,dy=xx-px,yy-py; x=(c*dx+s*dy); y=(-s*dx+c*dy)/k+930        # x in page px, y in model units
    sp=np.interp(y,[0,1012,1175],[12,20,11]).astype(np.float32); top=843*(1-u)+-60*u; pr=np.sin(np.pi*np.clip((y-top)/(1012-top),0,1)); ok=(y<1178)
    for i in range(4):
        A,ph=swing(i,t); amp=A*((62+12*(3-i))*(1-u)+7*u); x0=x-IDX[i]*sp*k; hw=max(1.9*GA[i]*k,1.5); d=x0-amp*pr*np.sin(ph)
        if amp>1.2: over(fr,np.clip(amp*np.abs(pr)+hw*.6-np.abs(x0)+.5,0,1)*.38*ok,Y)
        o=max(1.6,.5*k)+1; over(fr,np.clip(hw+o*.55-np.abs(d-o*.5)+.5,0,1)*ok,T); over(fr,np.clip(hw-np.abs(d)+.5,0,1)*ok,Y)
def bow(t):
    if t<BOW-.22: return None
    z=t-BOW
    if z<0: return 60-520*(1-ease((z+.22)/.22)) if False else 70-(-z/.22)**2*160
    if t<TURN: return 70+560*io(z/(TURN-BOW))**.9
    if t<END: return 630-545*io((t-TURN)/(END-TURN))
    q=(t-END)/1.95; 
    return 85+575*q**.85 if q<1 else 660+2300*(t-END-1.95)**1.6+290*(t-END-1.95)
def draw_bow(fr,t,k,a,px,py):
    o=bow(t)
    if o is None or o>1700: return
    c,s=cos(a),sin(a); dx,dy=xx-px,yy-py; x=(c*dx+s*dy)/k+o; lift=max(0,t-END-1.95)*60; y=(-s*dx+c*dy)/k+2+lift; L=740       # along the bow, across the bow
    px_=lambda d:np.clip(.5-d*k,0,1)
    def rbox(x0,x1,y0,y1,r): qx=np.abs(x-(x0+x1)/2)-(x1-x0)/2+r; qy=np.abs(y-(y0+y1)/2)-(y1-y0)/2+r; return np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r
    st=-23+9*np.sin(np.pi*np.clip(x/L,0,1))                                                    # the stick curves in towards the hair
    over(fr,px_(rbox(14,L-20,-4.6,4.6,1)),WH); over(fr,px_(np.maximum(np.abs(y-st)-3.6,np.maximum(-x-0,x-(L-14)))),C)
    over(fr,px_(rbox(-6,16,-26,6,4)),C); over(fr,px_(rbox(L-78,L-20,-24,7,5)),C); over(fr,px_(rbox(L-14,L+8,-28,-17,3)),C); over(fr,px_(np.hypot(x-(L-49),y+8)-5.5),Y)
WORDS=(('low',270,0,470),('lower',290,1,760),('even lower',0,540,1020),('lowest',0,540,1395))
fit=lambda w,mx=984:int(mx/(F('modak',1000).getlength(w)/1000))
def frame(i):
    t=i/FPS; fr=np.empty((H,W,3),np.float32); fr[:]=M; k,a,px,py,u=cam(t); g=clamp((t-BOW+.05)/.75)
    if g>0:
        l,m=tone(k,a,px,py)
        if g<1: b=art.screen(np.full((H,W),io(g)**1.25,np.float32),(m>.5).astype(np.float32),30.,radians(12),.80,.72); over(fr,b*np.clip((m-.5)*3+.5,0,1),Y)
        else: b=np.zeros_like(m); o=5; b[o:,o:]=np.clip((m-.5)*max(3.,k)+.5,0,1)[:-o,:-o]; over(fr,b,Y)
        g2=clamp((t-BOW-.12)/.95); over(fr,art.screen(np.clip((1-l)*g2,0,1).astype(np.float32),(m>.5).astype(np.float32),7.4,radians(15),.76,.72),T)
    strings(fr,t,k,a,px,py,u); draw_bow(fr,t,k,a,px,py)
    for j,(w,s,cx,base) in enumerate(WORDS):
        q=t-PL[j]
        if q<-1e-6: continue
        s=s or fit(w); hw_=F('modak',1000).getlength(w)*s/2000; cx={0:1032-hw_,1:48+hw_}.get(cx,cx); drop=-300*(1-ease(q/.16)) if q<.16 else -26*exp(-(q-.16)/.09)*abs(sin((q-.16)*15)); z=t-SINK-(3-j)*.05; sink=5600*z*z*(1 if z>0 else 0)
        A,ph=swing(3-j,t); al=clamp((q+.03)/.06); e=exp(-q/.25)
        if sink<2000: text(fr,w,s,cx+(5+3*j)*A*e*sin(ph),base-.741*s,C,dy=drop+sink,alpha=al,sy=1-.10*exp(-abs(q-.16)/.05)*(q>.1)+min(.5,max(0,z)*.8),font='modak')
    for w,s,x,base,t0 in (('Low',288,45,1482-286*.96,BOW+12*S16),('notes',376,43,1482,END)):
        q=t-t0+.13
        if q>=0: v=min(1,q/.13); z=max(0,q-.13); left(fr,w,s,x,base,C,'modak',1.,-1500*(1-v)**1.4-(24*exp(-z/.09)*abs(sin(z*15)) if z else 0))
    te=t-END-.45
    if te>0:
        r=lambda d:ease((te-d)/.35); q=r(0); left(fr,'Tallow Street Hall',48,48,262,C,'modak',q,-24*(1-q)); q=r(.1); left(fr,'Sunday 28 November',42,48,316,C,'asap7',q,-24*(1-q))
        q=r(.25); left(fr,'Four cellos, 7.30',54,48,1562,C,'asap7',q,24*(1-q)); q=r(.4); left(fr,'Bach, a tango, two new pieces.',39,48,1616,C,'asap5',q,24*(1-q)); q=r(.55); right(fr,'$16',128,1032,1607,C,'modak',q,24*(1-q))
    sh=sum(A*exp(-(t-b)/.12)*sin((t-b)*70) for A,b in ((9,PL[3]),(6,END)) if t>=b)
    if abs(sh)>.6: fr=fr[np.clip(np.arange(H)-int(sh),0,H-1)]
    return np.uint8(np.clip(fr,0,255)).tobytes()
def audio(path,sr=48000):
    from scipy.signal import butter,sosfilt,fftconvolve,lfilter,iirpeak
    import scipy.io.wavfile as wv
    n=int(sr*DUR); x=np.arange(n)/sr; dry=np.zeros(n); g=np.random.default_rng(7); fl=lambda k,c,s:sosfilt(butter(2,c,k,fs=sr,output='sos'),s)
    def add(s,at,v): i=int(at*sr); m=min(len(s),n-i); dry[i:i+m]+=v*s[:m]
    def body(s): return .55*s+sum(a*lfilter(*iirpeak(f,q,fs=sr),s) for f,q,a in ((105,4,.6),(195,5,.7),(290,5,.5),(480,5,.6),(900,4,.4),(2300,3,.35)))
    def pluck(f,d):
        P=int(round(sr/f-.5)); e=np.zeros(int(d*sr)); b=g.uniform(-1,1,P); b=np.convolve(np.r_[b,b],np.ones(9)/9,'same')[:P]; e[:P]=b-b.mean(); aa=np.zeros(P+2); aa[0]=1; r=.9975 if f>90 else .9985; aa[P]=-r*.5; aa[P+1]=-r*.5
        s=lfilter([1],aa,e); s=body(fl('low',2600,s)); s*=np.minimum(1,(d-np.arange(len(s))/sr)/.06); return s/np.abs(s).max()
    def arco(f,d,att=.045,rel=.09,vib=.0,br=2600):
        q=np.arange(int((d+rel)*sr))/sr; ff=f*(1+vib*np.sin(2*np.pi*5.2*q+g.uniform(0,6))*np.clip((q-.25)/.5,0,1)); p=np.cumsum(ff)/sr; s=(p%1)*2-1; s=fl('low',br,s)+.05*fl('band',[900,4000],g.standard_normal(len(q)))
        return body(s)*np.minimum(1,q/att)*np.clip((d+rel-q)/rel,0,1)
    for t0,f,v in zip(PL[:3],(220.,146.83,98.),(1.05,.85,.75)): add(pluck(f,1.6),t0,v)
    c=pluck(65.41,3.2); q=np.arange(int(1.36*sr))/sr; rate=np.where(q<SINK-PL[3],1,1-.55*np.clip((q-(SINK-PL[3]))/.55,0,1)**1.3); pos=np.cumsum(rate); add(np.interp(pos,np.arange(len(c)),c)*np.clip((1.34-q)/.12,0,1),PL[3],1.0)      # the lowest note slides off the bottom
    A3,B3,D3,G2,E3,C4=220.,246.94,146.83,98.,164.81,261.63
    for j,f in enumerate((G2,D3,B3,A3,B3,D3,B3,D3,G2,E3,C4,B3,C4,E3,C4,E3)): add(arco(f,S16*(1.5 if f==G2 else 1.02),.02,.10,br=3000),BOW+j*S16,.40 if f==G2 else .30)
    for f,v,b in ((65.41,.62,1700),(98.,.36,2000),(164.81,.26,2400),(261.63,.20,2600)):
        for dt in (.997,1.003): add(arco(f*dt,2.05,.07,1.3,.0045,b),END,v*.6)
    add(pluck(65.41,3.),END,.35)
    k=np.arange(int(1.8*sr))/sr; out=[]
    for _ in 'LR': ir=fl('low',4200,g.standard_normal(len(k)))*np.exp(-k/.36); ir/=np.sqrt((ir**2).sum()); out.append(dry+.42*fftconvolve(dry,ir)[:n])
    fade=np.minimum(1,(DUR-x)/.5); o=np.tanh(np.stack(out,1)*.9)*fade[:,None]; wv.write(path,sr,np.int16(o/np.abs(o).max()*.7*32000))
def mix(video,out):
    """add the soundtrack at posting loudness without touching the picture"""
    o=subprocess.run(['ffmpeg','-hide_banner','-i','low_notes.wav','-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr
    q=json.loads(o[o.rindex('{'):o.rindex('}')+1]); gain=min(-14-float(q['input_i']),-1.8-float(q['input_tp'])); print('measured',q['input_i'],'gain',round(gain,1))
    print('mix',subprocess.run(['ffmpeg','-y','-loglevel','error','-i',video,'-i','low_notes.wav','-map','0:v','-map','1:a','-c:v','copy','-af',f'volume={gain}dB','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-t',str(DUR),out]).returncode)
if __name__=='__main__':
    model()
    if sys.argv[1]=='still':
        ts=[0,.4,1.13,1.9,2.6,3.0,3.4,3.7,3.9,4.1,4.4,4.8,5.3,5.8,6.6,7.5,8.45,9.9]; w,h=300,533
        with Pool(4) as p: R=p.map(frame,[int(round(q*FPS)) for q in ts],chunksize=1)
        c=Image.new('RGB',(6*w+50,3*h+20),'#888')
        for i,b in enumerate(R): c.paste(Image.frombytes('RGB',(W,H),b).resize((w,h),1),((i%6)*(w+10),(i//6)*(h+10)))
        c.save('low_notes-sheet.png'); Image.frombytes('RGB',(W,H),R[-1]).save('low_notes-last.png')
    elif sys.argv[1]=='audio': audio('low_notes.wav')
    elif sys.argv[1]=='mix': mix('low_notes-silent.mp4',sys.argv[2])
    else:
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','low_notes-silent.mp4'],stdin=subprocess.PIPE)
        with Pool(4) as p:
            for b in p.imap(frame,range(N),chunksize=4): ff.stdin.write(b)
        ff.stdin.close(); print('ffmpeg',ff.wait())
