import sys, os, subprocess, json, re, types, numpy as np
os.environ['NUMBA_NUM_THREADS']='1'
from math import sin,cos,exp,pi,radians,hypot
from multiprocessing import Pool
from PIL import Image
import art
from teaser_ha_ha import text,left,right,F,hx,clamp,ease,W,H,FPS,DUR,N,K,Y,T,C,P
WH=hx('#ffffff'); ML=lambda s,n='modak':F(n,1000).getlength(s)/1000
HIT,PLAIN,TALK=3.9,5.2,5.7; COPY=(6.3,6.55,6.8); PRICE=7.25; PEEK,BOP=7.85,8.5
LINES=('Going forward,','we will leverage','best-in-class','plain language','synergies to','talk stakeholders','through key','learnings and','outcomes','at pace.')
def layout():
    out=[]; sz=[min(236,984/ML(l)) for l in LINES]; tot=sum(sz)*.80; k=1370/tot if tot>1370 else 1; y=262
    for l,s in zip(LINES,sz):
        y+=.80*s*k; x=48.; ws=l.split(' ')
        for j,w in enumerate(ws): out.append([w,int(s*min(1,k*1.0)),x+(984*(1-min(1,k)))*0,y]); x+=ML(w+' ')*int(s*min(1,k))
    n=len(out); t=np.cumsum(np.r_[0,np.linspace(.27,.095,n-1)]); t=t/t[-1]*3.15
    return [(*o,float(a)) for o,a in zip(out,t)]
WL=layout(); HEAD=(810.,1129.); PIV=(1384.,2208.)
r_=np.random.default_rng(8); FLY=[(r_.uniform(.8,1.25),r_.uniform(-260,260),r_.uniform(-.25,.25)) for _ in WL]
def model():
    if os.path.exists('mic.npz'): return
    src='\n'.join(l for l in open('art3.py').read().split('\n') if 'sys.argv' not in l); a3=types.ModuleType('a3'); exec(src,a3.__dict__)
    s=src[src.index('def mic'):]; s=s[:s.index('    H=1500; pad')]+"    np.savez('mic.npz',l=np.where(mask,lum,1).astype(np.float32),m=mask.astype(np.float32))\n"; exec(s,a3.__dict__); a3.mic()
_m=None
def mic(fr,dx,dy,da):
    """the poster's microphone, moved by (dx,dy) and swung by da degrees about the hand; the halftone screen stays put"""
    global _m
    if _m is None: z=np.load('mic.npz'); _m=[Image.fromarray(np.pad(z[q],((10,0),(20,20)),mode='edge' if q=='l' else 'constant')) for q in 'lm']
    d=radians(da); px,py=1041.6-PIV[0],1564.7-PIV[1]; cx=PIV[0]+px*cos(d)-py*sin(d)+dx; cy=PIV[1]+px*sin(d)+py*cos(d)+dy; a=radians(-28+da); c,s=cos(a)/.96,sin(a)/.96
    A=(c,s,300-(c*cx+s*cy),-s,c,760-(-s*cx+c*cy)); l,m=[np.asarray(q.transform((W,H),Image.AFFINE,A,Image.BILINEAR)) for q in _m]
    if m.max()<.5: return
    b=np.zeros_like(m); b[:,3:]=np.clip((m-.62)*3+.5,0,1)[:,:-3]; ink=art.screen(np.clip(1-l,0,1).astype(np.float32),(m>.5).astype(np.float32),7.7,radians(20),.76,.70)
    fr+=(WH-fr)*b[...,None]; fr+=(C-fr)*ink[...,None]
def pose(t):
    q=t-HIT
    if q<-.10: return None
    if q<0: u=1+q/.10; o=1100*(1-u)**1.3-150*u; da=10*(1-u)
    else: o=-150*exp(-q/.16)*cos(q*13); da=-5*exp(-q/.2)*sin(q*17)
    for b in (PLAIN,TALK):
        z=t-b
        if z>0: o+=16*exp(-z/.10)*cos(z*22)
    z=t-BOP                                         # one last tap: wind up, bop, back
    if -.28<z<=-.07: da+=7*sin(pi/2*(z+.28)/.21)
    elif -.07<z<=0: da+=7-22*(z+.07)/.07
    elif z>0: da+=-15*exp(-z/.16)*cos(z*9)
    return o*sin(radians(28)),o*cos(radians(28)),da
def word(fr,w,s,x,base,col,ang=0,sc=1.,dx=0,dy=0): text(fr,w,s,x+ML(w)*s/2+dx,base-.741*s,col,ang=ang,sx=sc,sy=sc,dy=dy)
def frame(i):
    t=i/FPS; fr=np.empty((H,W,3),np.float32); after=t>=HIT-1e-6; fr[:]=C if after else P
    dn=clamp((t-2.4)/1.4)*(not after); ps=pose(t)
    title=[]
    for j,(w,s,x,y,t0) in sorted(enumerate(WL),key=lambda e:e[1][0] in('plain','talk')):
        q=t-t0
        if q<-1e-6: continue
        key={'plain':('Plain',421,50,638,PLAIN,WH),'talk':('talk',421,48,958,TALK,P)}.get(w)
        if not after:
            sc=1+.11*exp(-q/.045); jx=dn*5*sin(t*61+j*2.1); jy=dn*5*cos(t*53+j*1.7); word(fr,w,s,x,y,C,sc=sc,dx=jx,dy=jy,ang=dn*1.3*sin(t*47+j))
        elif key:
            z=t-HIT; cap,S,X,B,tt,col=key; u=clamp((t-tt+.2)/.2); u=u*u*(3-2*u) if u<1 else 1; wob=10*exp(-z/.25)*sin(z*24); land=t-tt
            if u<=0: word(fr,w,s,x,y,col,ang=wob,dy=-14*exp(-z/.2)*abs(sin(z*12)))
            else: sq=.07*exp(-land/.07)*cos(land*30) if land>0 else 0; title.append((cap if u>.25 else w,int(round(s+(S-s)*u)),x+(X-x)*u,y+(B-y)*u,col,1+sq))
        else:
            z=t-HIT; cx,cy=x+ML(w)*s/2,y-.35*s; vx,vy=cx-HEAD[0],cy-HEAD[1]-60; d=hypot(vx,vy)+1; f,sp,e=FLY[j]; v=(2300+800*300/(d+200))*f; vx,vy=v*(vx/d+e),v*(vy/d)-350
            if z<1.15: word(fr,w,s,x,y,Y,ang=sp*z,sc=1+.35*z,dx=vx*z,dy=vy*z+350*z*z)
    # the word that will not give up
    z=t-PEEK
    if z>0:
        g=t-BOP; X=-470+500*ease(z/.3) if g<0 else 30-2900*g; word(fr,'synergy?',118,X,1392-(8*abs(sin(z*9)) if g<0 else 420*g),Y,ang=(-4+3*sin(z*7)) if g<0 else -4-330*g)
    for cap,S,X,B,col,sq in title: word(fr,cap,S,X,B,col,sc=sq)
    for l,b,t0 in zip(('A two-day','conference on','saying it clearly'),(1116,1174,1233),COPY):
        q=ease((t-t0)/.25)
        if t>t0: left(fr,l,54,48,b,WH,'asap7',q,20*(1-q))
    if t>PRICE-.15: q=ease((t-PRICE+.15)/.3); left(fr,'Both days, with lunch',39,48,1493,WH,'asap5',q,20*(1-q))
    if t>=PRICE-1e-6: q=t-PRICE; left(fr,'$60',128,48,1607,Y,'modak',1.,0,1+.5*exp(-q/.06))
    if t>PLAIN+.9: q=ease((t-PLAIN-.9)/.3); left(fr,'Tallow Street Hall',48,48,262,WH,'modak',q,-20*(1-q)); right(fr,'3 and 4 February',42,1032,262,WH,'asap7',q,-20*(1-q))
    if ps: mic(fr,*ps)
    k=sum(a*exp(-(t-b)/.08)*cos((t-b)*80) for a,b in ((20,HIT),(7,PLAIN),(7,TALK)) if t>=b-1e-6)
    if abs(k)>.6: fr=fr[np.clip(np.arange(H)-int(k),0,H-1)]
    return np.uint8(np.clip(fr,0,255)).tobytes()
def audio(path,sr=48000):
    from scipy.signal import butter,sosfilt,fftconvolve,lfilter,iirpeak
    import scipy.io.wavfile as wv
    n=int(sr*DUR); x=np.arange(n)/sr; dry=np.zeros(n); wet=np.zeros(n); g=np.random.default_rng(2); fl=lambda k,c,s:sosfilt(butter(2,c,k,fs=sr,output='sos'),s); tt=lambda d:np.arange(int(d*sr))/sr
    def add(bus,s,at,v): i=int(at*sr); m=min(len(s),n-i); bus[i:i+m]+=v*s[:m]
    form=lambda s,fs:sum(a*lfilter(*iirpeak(f,q,fs=sr),s) for f,q,a in fs)
    def wah(f0,f1,d):                                # one syllable of a muted-trombone voice
        q=tt(d); f=f0+(f1-f0)*q/d; p=np.cumsum(f*(1+.012*np.sin(2*np.pi*6*q)))/sr; s=fl('low',3200,((p%1)*2-1)+.5*((2*p%1)*2-1)); o=np.sin(np.pi*np.clip(q/d,0,1)**.8)**1.2
        return (form(s,((310,5,1),(760,7,.5)))*(1-o)+form(s,((680,4,1),(1180,6,.9),(2500,6,.25)))*o)*np.minimum(1,q/.012)*np.minimum(1,(d-q)/.02)*(.35+.65*o)
    syl=lambda w:max(1,len(re.findall('[aeiouy]+',w.lower().rstrip('.,').removesuffix('e') or w)))
    def babble(w,at,room,base,v):
        m=syl(w); d=min(room/m,.17)
        for k in range(m): b=base*2**(g.uniform(-3,3)/12); add(dry,wah(b,b*2**(g.uniform(-3,2.5)/12),d*.97),at+k*d,v)
    for j,(w,s,X,Y_,t0) in enumerate(WL): nx=WL[j+1][4] if j+1<len(WL) else t0+.42; babble(w,t0,nx-t0,150*2**(5*j/len(WL)/12),1.9)
    def thump(v=1.): q=tt(.5); return v*(np.tanh(2.6*np.sin(2*np.pi*(62*q+3.2*(1-np.exp(-q/.02))))*np.exp(-q/.10))+.7*fl('low',1500,g.standard_normal(len(q)))*np.exp(-q/.012))
    add(dry,thump(),HIT,1.1); add(wet,thump(),HIT,.7)
    q=tt(.9); add(wet,np.sin(2*np.pi*1975*q)*np.minimum(1,q/.12)*np.exp(-np.maximum(0,q-.12)/.16),HIT+.12,.10)                     # a touch of feedback
    q=tt(.5); add(dry,fl('band',[500,3500],g.standard_normal(len(q)))*np.exp(-q/.12),HIT,.22)
    def mar(f,d=1.2): q=tt(d); return (np.sin(2*np.pi*f*q)*np.exp(-q/.38)+.35*np.sin(2*np.pi*f*3.93*q)*np.exp(-q/.05)+.15*np.sin(2*np.pi*f*9.2*q)*np.exp(-q/.015))*np.minimum(1,q/.002)
    def low(f,d=1.): q=tt(d); return np.tanh(1.6*(np.sin(2*np.pi*f*q)+.4*np.sin(4*np.pi*f*q)))*np.exp(-q/.4)*np.minimum(1,q/.005)
    for at,f,b in ((PLAIN,392.,98.),(TALK,261.63,65.41*2)): add(dry,mar(f),at,.62); add(dry,mar(f*2),at,.2); add(dry,low(b),at,.5); add(wet,mar(f),at,.3); add(dry,thump(.5),at,.6)
    for at,f in zip((*COPY,PRICE),(329.63,349.23,392.,523.25)): add(dry,mar(f),at,.42); add(wet,mar(f),at,.25)
    add(dry,low(130.81),PRICE,.4)
    for k,(a,b) in enumerate(((175,150),(160,190),(185,265))): add(dry,wah(a,b,.15),PEEK+.05+k*.155,1.5)                          # "synergy?"
    add(dry,thump(),BOP,.8); add(wet,thump(),BOP,.5); add(dry,wah(300,120,.16),BOP+.01,.5)
    for f in (130.81,261.63,329.63,392.): add(dry,mar(f,1.3),9.,.3); add(wet,mar(f,1.3),9.,.25)
    k=tt(1.1); out=[]
    for _ in 'LR': ir=fl('low',5000,g.standard_normal(len(k)))*np.exp(-k/.22); ir/=np.sqrt((ir**2).sum()); out.append(dry+.5*fftconvolve(wet,ir)[:n]+.08*fftconvolve(dry,ir)[:n])
    o=np.tanh(np.stack(out,1)*.9)*np.minimum(1,(DUR-x)/.3)[:,None]; wv.write(path,sr,np.int16(o/np.abs(o).max()*.7*32000))
def mix(video,out):
    o=subprocess.run(['ffmpeg','-hide_banner','-i','plain_talk.wav','-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr
    q=json.loads(o[o.rindex('{'):o.rindex('}')+1]); gain=min(-14-float(q['input_i']),-1.8-float(q['input_tp'])); print('measured',q['input_i'],'gain',round(gain,1))
    print('mix',subprocess.run(['ffmpeg','-y','-loglevel','error','-i',video,'-i','plain_talk.wav','-map','0:v','-map','1:a','-c:v','copy','-af',f'volume={gain}dB','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-t',str(DUR),out]).returncode)
if __name__=='__main__':
    model()
    if sys.argv[1]=='still':
        ts=[0,1.0,2.0,2.8,3.6,3.87,3.9,4.0,4.13,4.3,4.8,5.13,5.3,5.8,7.0,8.2,8.53,9.9]; w,h=300,533
        with Pool(4) as p: R=p.map(frame,[int(round(q*FPS)) for q in ts],chunksize=1)
        c=Image.new('RGB',(6*w+50,3*h+20),'#888')
        for i,b in enumerate(R): c.paste(Image.frombytes('RGB',(W,H),b).resize((w,h),1),((i%6)*(w+10),(i//6)*(h+10)))
        c.save('plain_talk-sheet.png'); Image.frombytes('RGB',(W,H),R[-1]).save('plain_talk-last.png')
    elif sys.argv[1]=='audio': audio('plain_talk.wav')
    elif sys.argv[1]=='mix': mix('plain_talk-silent.mp4',sys.argv[2])
    else:
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','plain_talk-silent.mp4'],stdin=subprocess.PIPE)
        with Pool(4) as p:
            for b in p.imap(frame,range(N),chunksize=4): ff.stdin.write(b)
        ff.stdin.close(); print('ffmpeg',ff.wait())
