import sys, os, subprocess, numpy as np
os.environ['NUMBA_NUM_THREADS']='1'
from functools import lru_cache
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter1d
import art
W,H,FPS,B=1080,1920,30,.5; DUR=10.0; N=int(FPS*DUR); BOOM=1.5
hx=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],np.float32)
K,Y,P,C,T,WH=[hx(c) for c in ('#17130f','#ffd23f','#ff9ccb','#2337c8','#e8331a','#ffffff')]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
L=np.array([-.55,-.55,.62]); L/=np.linalg.norm(L); HV=L+[0,0,1]; HV/=np.linalg.norm(HV)
clamp=lambda x:max(0.,min(1.,x))
def beat(t):                       # cone excursion: kick on every beat after the drop
    if t<BOOM: return 0.
    n=int((t-BOOM)/B+1e-6); tau=(t-BOOM)-n*B
    if n>=16: return 0.
    amp=1.5 if n==0 else (1. if n%2==0 else .78)
    return amp*np.exp(-tau/.10)*np.cos(tau*22)
def speaker(t,d,cx,cy):
    """halftone the loudspeaker for this instant: the screen stays put, the cone moves"""
    e=beat(t); R=d/2; q=np.linspace(0,1.05,2000); E=.15*e
    cap=.27+.018*e; h=np.zeros_like(q)
    h=np.where(q<cap,-.34+E+.17*np.sqrt(np.clip(1-(q/(cap+.02))**2,0,1))*(1+.25*e),h)
    h=np.where((q>=cap)&(q<.74),(-.36+E)*(1-((np.clip(q,cap,.74)-cap)/(.74-cap))**.8),h)
    h=np.where((q>=.74)&(q<.90),.10*np.sqrt(np.clip(1-((q-.82)/.08)**2,0,1))*(1+.3*e),h)
    h=np.where((q>=.90)&(q<.985),.045,h); h=gaussian_filter1d(h,7)
    for c in (.36,.44,.52,.60,.68): h+=.007*np.exp(-((q-c)/.008)**2)
    dh=np.gradient(h,q)*1.25
    x0,x1,y0,y1=[int(v) for v in (max(0,cx-R-12),min(W,cx+R+12),max(0,cy-R-12),min(H,cy+R+12))]
    x=(xx[y0:y1,x0:x1]-cx)/R; y=(yy[y0:y1,x0:x1]-cy)/R; r=np.hypot(x,y); g=np.interp(r,q,dh); rr=np.maximum(r,1e-4)
    nx,ny=-g*x/rr,-g*y/rr; m=np.sqrt(nx*nx+ny*ny+1); lum=1.0*np.clip((nx*L[0]+ny*L[1]+L[2])/m,0,1)**1.1+.45*np.clip((nx*HV[0]+ny*HV[1]+HV[2])/m,0,1)**26
    lum-=.8*np.exp(-((r-cap-.005)/.014)**2)+.75*np.exp(-((r-.742)/.010)**2)+.75*np.exp(-((r-.902)/.008)**2)
    for i in range(8):
        a=i*np.pi/4+.39; lum-=.9*np.exp(-((np.hypot(x-.943*np.cos(a),y-.943*np.sin(a))/.026-1.12)/.16)**2)
    dark=np.clip(1-lum,0,1).astype(np.float32); mask=(r<.99).astype(np.float32)
    ink=art.screen(dark,mask,9.*max(.75,d/1000),np.deg2rad(22),.76,.68)
    return (slice(y0,y1),slice(x0,x1)),np.clip((.985-np.hypot(x-5/R,y-4/R))*R+.5,0,1),ink
F=lru_cache(None)(lambda n,s:ImageFont.truetype(f'fonts/{n}.ttf',s))
@lru_cache(None)
def glyph(txt,size,font='modak'):
    f=F(font,size*2); b=f.getbbox(txt,anchor='ls'); im=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8)); ImageDraw.Draw(im).text((4-b[0],4-b[1]),txt,fill=255,font=f,anchor='ls'); return im,b
def put(fr,txt,size,x,base,col,sc=1.,font='modak',alpha=1.,anchor='l'):
    """x, base = resting left edge and baseline; scales about the word's middle"""
    im,b=glyph(txt,size,font); w,h=im.width/2,im.height/2; w0=(b[2])/2
    X=x if anchor=='l' else (x-w0 if anchor=='r' else x-w0/2)
    cx,cy=X+b[0]/2+w/2-2,base+b[1]/2+h/2-2; nw,nh=max(1,round(w*sc)),max(1,round(h*sc)); a=np.asarray(im.resize((nw,nh),Image.LANCZOS),np.float32)/255*alpha
    x0,y0=round(cx-nw/2),round(cy-nh/2); sx,sy=max(0,-x0),max(0,-y0); a=a[sy:sy+H-max(0,y0),sx:sx+W-max(0,x0)]
    if a.size==0: return
    s=fr[max(0,y0):max(0,y0)+a.shape[0],max(0,x0):max(0,x0)+a.shape[1]]; s+=(col-s)*a[...,None]
fit=lru_cache(None)(lambda t,mx=440,w=984:min(mx,int(w/(F('modak',1000).getbbox(t,anchor='ls')[2]/1000))))
def lay(fr,a,col): fr+=(col-fr)*a[...,None]
def rings(fr,t,cx,cy,r0,col):
    b=(t-BOOM)/B; n=np.floor(b); f=b-n; ph=n+1-(1-f)**3; r=np.hypot(xx-cx,yy-cy)
    g=86.; u=(r-r0-ph*g)%g; a=np.clip(19-np.abs(u-g/2)+.5,0,1)*(r>r0-20); lay(fr,a,col)
CARDS=[('Three','bands',K,T,P,K,Y),('One','hall',T,K,Y,K,WH),('Free','earplugs',C,K,P,K,WH),('You’ll','need them',P,T,Y,K,K)]
def slam(tau,k=.35,d=.055): return 1+k*np.exp(-tau/d) if tau>=0 else 0
def frame(i):
    t=i/FPS; fr=np.empty((H,W,3),np.float32); fr[:]=K; e=beat(t)
    if t<BOOM:                                         # hush
        if t<1.0: put(fr,'quiet',120,540,990,Y,anchor='c')
        elif t<1.17: put(fr,'quiet',120,540,990,Y,sc=1-.93*((t-1)/.17)**2,anchor='c')
        if t>=1.15:
            r=17*(1+.25*np.sin((t-1.15)*34)); lay(fr,np.clip(r-np.hypot(xx-540,yy-962)+.5,0,1),P)
        return np.uint8(np.clip(fr,0,255)).tobytes()
    tb=t-BOOM; ci=int(tb/(2*B)+1e-6)
    if ci<4:
        a,b,bg,rc,base,ink,tx=CARDS[ci]; tau=tb-ci*2*B; fr[:]=bg; cx,cy=540,952
        grow=1+(1.4*np.exp(-tau/.06) if ci==0 else .18*np.exp(-tau/.07)); d=800*grow*(1+.045*e)
        rings(fr,t,cx,cy,d/2+20,rc); lay(fr,np.clip(d/2+26-np.hypot(xx-cx,yy-cy),0,1),bg if ci!=3 else P)
        s,m,k=speaker(t,d,cx,cy); lay(fr[s],m,base); lay(fr[s],k,ink)
        put(fr,a,fit(a),540,565,tx,sc=slam(tau)*(1+.02*e),anchor='c')
        t2=tau-B
        if t2>=-1e-6: put(fr,b,fit(b),540,1640 if fit(b)>300 else 1580,tx,sc=slam(max(t2,0))*(1+.02*e),anchor='c')
    else:                                              # the poster assembles
        cx,cy,d0=540,752,905; tau=tb-8*B; d=d0*(1+.16*np.exp(-tau/.07))*(1+.03*e)
        rings(fr,t,cx,cy,d0/2+25,T); lay(fr,np.clip(d0/2+34-np.hypot(xx-cx,yy-cy),0,1),K); fr[1496:]=K
        s,m,k=speaker(t,d,cx,cy); m=m.copy(); lay(fr[s],m,P); lay(fr[s],k,K); fr[1496:]=K
        fnt=F('modak',442); 
        for j,ch in enumerate('Loud'):
            tj=tau-j*B/2
            if tj>=-1e-6: put(fr,ch,442,50+fnt.getlength('Loud'[:j+1])-fnt.getlength(ch),1482,Y,sc=slam(max(tj,0),.7,.05)*(1+(.012*e if tau>1.1 else 0)))
        te=tau-2*B
        def rise(dl): 
            q=clamp((te-dl)/.22); q=1-(1-q)**3; return q
        if te>0:
            q=rise(0); put(fr,'Tallow Street Hall',48,48,226+36-(1-q)*50,WH,alpha=q); put(fr,'Friday 19 November',42,1032,226+36-(1-q)*50,WH,font='asap7',alpha=q,anchor='r')
            q=rise(.12); put(fr,'Three bands, doors at 8',54,48,1565+(1-q)*50,WH,font='asap7',alpha=q)
            q=rise(.22); put(fr,'Free earplugs. Over 16s.',39,48,1620+(1-q)*50,WH,font='asap5',alpha=q)
            tp=te-B
            if tp>=0: put(fr,'$12',128,1032,1607,WH,sc=slam(tp,.8,.06),anchor='r')
    # a short knock of the camera on the drop
    k=11*np.exp(-(tb)/.09)+7*np.exp(-max(tb-8*B,0)/.08)*(tb>=8*B)
    if k>.6: fr=fr[np.clip(np.arange(H)-int(k*np.sin(t*190)),0,H-1)][:,np.clip(np.arange(W)-int(k*np.cos(t*150)),0,W-1)]
    return np.uint8(np.clip(fr,0,255)).tobytes()

def audio(path,sr=48000):
    from scipy.signal import butter,sosfilt
    n=int(sr*DUR); x=np.arange(n)/sr; mix=np.zeros(n); rng=np.random.default_rng(1); f_=lambda k,c,s:sosfilt(butter(2,c,k,fs=sr,output='sos'),s)
    def add(s,at,g=1.):
        i=int(at*sr); m=min(len(s),n-i); mix[i:i+m]+=g*s[:m]
    tt=np.arange(int(.42*sr))/sr; kick=np.tanh(2.2*np.sin(2*np.pi*(48*tt+ 7.5*(1-np.exp(-tt/.035))))*np.exp(-tt/.13))+.35*np.exp(-tt/.003)*rng.standard_normal(len(tt))
    ts=np.arange(int(.22*sr))/sr; snare=f_('high',900,rng.standard_normal(len(ts)))*np.exp(-ts/.06)*.7+.6*np.sin(2*np.pi*190*ts)*np.exp(-ts/.05)
    th=np.arange(int(.05*sr))/sr; hat=f_('high',7500,rng.standard_normal(len(th)))*np.exp(-th/.014)
    def chord(f,d):                                     # detuned saws through an amp
        q=np.arange(int(d*sr))/sr; s=sum(((q*f*r*(1+dt))%1)*2-1 for r in (1,1.498,2) for dt in (-.003,.0,.004)); s=np.tanh(1.6*s); s=f_('low',3400,f_('high',75,s)); return s*np.minimum(1,q/.004)*np.minimum(1,(d-q)/.03)*np.exp(-q/1.1)
    mix+=.004*f_('low',500,rng.standard_normal(n))*(x<1.17)          # room tone, then nothing
    for at in (.0,.5,1.0): add(hat,at+.0,.16)
    for b in range(int((DUR-BOOM)/B)):
        at=BOOM+b*B
        if b<16: add(kick,at,1.0 if b%2==0 else .85)
        if b<16 and b%2: add(snare,at,.55)
        if b<16: [add(hat,at+k*B/2,.22) for k in (0,1)]
    E=82.41
    for at,f,d in [(0,E,.95),(1,E*1.189,.45),(1.5,E*1.335,.45),(2,E,.95),(3,E*1.782/2,.45),(3.5,E*1.498/2*1.0,.45)]: add(chord(f,d),BOOM+at,.30)
    for j,f in enumerate((E,E*1.189,E*1.335,E*1.498)): add(chord(f,.24),BOOM+4+j*.25,.32); add(snare,BOOM+4+j*.25,.4)
    for at,f,d in [(5,E,.95),(6,E*1.189,.45),(6.5,E*1.335,.45),(7,E,1.45)]: add(chord(f,d),BOOM+at,.32)
    add(kick,BOOM+8,1.1); add(chord(E,.5),BOOM+8,.3)
    mix=np.tanh(mix*1.05); mix*=np.minimum(1,(DUR-x)/.12); mix*=.89/np.abs(mix).max()
    wide=np.r_[np.zeros(320),mix[:-320]]; st=np.stack([mix*.93+wide*.07,mix*.93-wide*.07],1)
    import scipy.io.wavfile as w; w.write(path,sr,np.int16(st*32000))
if __name__=='__main__':
    if sys.argv[1]=='still':
        ts=[.5,1.3,1.5,1.6,2.1,2.7,3.2,3.7,4.7,5.2,5.55,5.8,6.05,6.7,9.9]
        with Pool(4) as p: R=p.map(frame,[int(round(q*FPS)) for q in ts])
        w,h=300,533; c=Image.new('RGB',(5*w+40,3*h+20),'#888')
        for i,b in enumerate(R): c.paste(Image.frombytes('RGB',(W,H),b).resize((w,h),1),((i%5)*(w+10),(i//5)*(h+10)))
        c.save('loud-sheet.png')
    else:
        audio('loud.wav'); out=sys.argv[2]
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','loud.wav','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart','-t',str(DUR),out],stdin=subprocess.PIPE)
        with Pool(4) as p:
            for b in p.imap(frame,range(N),chunksize=4): ff.stdin.write(b)
        ff.stdin.close(); print('ffmpeg',ff.wait())
