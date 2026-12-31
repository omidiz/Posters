import sys, os, subprocess, json, types, numpy as np
os.environ['NUMBA_NUM_THREADS']='1'
from math import sin,cos,exp,pi,radians
from multiprocessing import Pool
from PIL import Image, ImageDraw
import art
from teaser_ha_ha import text,left,right,F,hx,clamp,ease,W,H,FPS,DUR,N,K,Y,T,C,P
WH,M,GR=hx('#ffffff'),hx('#9fe3c4'),hx('#0b6b42'); ML=lambda s,n='modak':F(n,1000).getlength(s)/1000
LAND=(1.0,2.0,3.0,3.9,4.8); FALL=.25; PRESS=.20; HEAD,INFO,FREE,MORE=6.35,6.65,7.1,7.9; S=.96; FLOOR=1490.
CAPS=((0.,'Just one.'),(1.28,'Or two.'),(2.28,'Three is fine.'),(3.22,'Last one.'),(4.12,'Promise.'))
#  key: width, height, colour, x, words, size, ink of the words      (bottom of the pile first)
SP=((1023,190,M,50,'Forty small presses',92,K,4),(1000,352,Y,64,'fair',380,K,3),(900,196,P,150,'Swap a novel',92,K,2),(1023,330,T,38,'Book',362,WH,1),(960,172,WH,104,'Poems on the hour',78,K,0),(640,150,C,240,'One more?',92,WH,5))
TOPS=[]; _y=FLOOR
for b in SP[:5]: _y-=b[1]*S; TOPS.append(_y)
_b={}
def art_of(i):
    """tone, bands and lettering of one spine, flat; it is posed and screened live"""
    if i not in _b:
        w,h,_,_,t,s,_,k=SP[i]; a3=_b.get('a3')
        if a3 is None: src='\n'.join(l for l in open('art3.py').read().split('\n') if 'sys.argv' not in l); a3=types.ModuleType('a3'); exec(src,a3.__dict__); _b['a3']=a3
        yy,xx=np.mgrid[0:h,0:w]*1.0; v=(yy/h)*2-1; lum=a3.lit(0*v,v*.97,np.sqrt(np.clip(1-(v*.97)**2,0,1)),a=.55,d=.62,s=0); lum-=.75*a3.smooth(.80,1.,v); lum+=.05*a3.noise(h,w,3,k)*(v>.1); lum-=.35*np.exp(-xx/9)+.6*np.exp(-(w-xx)/16); lum=np.where(lum>.93,1,lum)
        pad=lambda im,f:Image.fromarray(np.pad(np.asarray(im,np.float32),8,mode='edge' if f else 'constant'),'F'); q=2
        bd=Image.new('L',(w*q,h*q)); d=ImageDraw.Draw(bd)
        for o,ww in ((34,14),(58,6)): d.rectangle((o*q,0,(o+ww)*q-1,h*q),fill=255); d.rectangle(((w-o-ww)*q,0,(w-o)*q-1,h*q),fill=255)
        tx=Image.new('L',(w*q,h*q)); base=(h-s)/2+round(.109*s)-round(h*.035)+.741*s; ImageDraw.Draw(tx).text((w*q/2-ML(t)*s*q/2,base*q),t,fill=255,font=F('modak',s*q),anchor='ls')
        g=lambda im:np.asarray(im,np.float32)/255; _b[i]=(pad(1-np.clip(lum,0,1),True),pad(g(bd),False),pad(g(tx),False),pad(np.ones((h*q,w*q)),False))
    return _b[i]
def book(fr,i,cx,cy,ang=0.,sx=1.,sy=1.):
    w,h,col=SP[i][:3]; a=radians(ang); c,s=cos(a),sin(a); R=(abs(c)*w*sx+abs(s)*h*sy)*S/2+8; Q=(abs(s)*w*sx+abs(c)*h*sy)*S/2+8; x0,x1,y0,y1=max(0,int(cx-R)),min(W,int(cx+R)),max(0,int(cy-Q)),min(H,int(cy+Q))
    if x1-x0<4 or y1-y0<4: return
    def pose(im,q): u,v=q/(S*sx),q/(S*sy); return np.asarray(im.transform((x1-x0,y1-y0),Image.AFFINE,(c*u,s*u,w*q/2+8-u*(c*(cx-x0)+s*(cy-y0)),-s*v,c*v,h*q/2+8-v*(-s*(cx-x0)+c*(cy-y0))),Image.BILINEAR))
    dk,bd,tx,m=[pose(im,q) for im,q in zip(art_of(i),(1,2,2,2))]; reg=fr[y0:y1,x0:x1]; m=np.clip(m,0,1); lay=lambda a,cl:reg.__iadd__((cl-reg)*a[...,None])
    lay(m,col); lay(np.clip(bd,0,1),K); lay(art.screen(np.clip(dk,0,1).astype(np.float32),(m>.5).astype(np.float32),6.72,radians(20+SP[i][7]),.76,.9)*m,K); lay(np.clip(tx,0,1),SP[i][6])
def sway(t):
    """lean of the pile at the top, in px"""
    a=0.
    for j,l in enumerate(LAND):
        z=t-l
        if z>0: a+=(8+5*j)*(-1)**j*exp(-z/.35)*sin(z*9) if j<4 else 118*exp(-max(0,z-.35)/.52)*sin(z*4.7)*min(1,z/.25)
    z=t-MORE-.45
    if 0<z<1.0: a+=5*sin(z*34)*sin(pi*z)
    return a
def squash(t,j):
    s=0.
    for k,l in enumerate(LAND):
        z=t-l-.012*(k-j)
        if k>j and z>0: s+=.075*exp(-z/.06)*cos(z*26)
    return s
def pile(t):
    """resting centre, lean and squash of every landed book, bottom up, on a pile that bends"""
    out=[]; top=FLOOR; A=sway(t)
    for j,l in enumerate(LAND):
        if t<l-1e-6: break
        w,h,_,x=SP[j][:4]; sq=squash(t,j); hh=h*S*(1-sq); f=((j+.6)/4.6)**1.7; cx=.96+(x+w/2)*S+A*f; an=A*.034*((j+.6)/4.6); z=t-l; ro=0.
        ro=(5.5 if j%2 else -5.5)*exp(-z/.11)*abs(cos(z*15)); ld=abs(sin(radians(ro)))*w*S/2
        out.append((j,cx,top-hh/2-ld*.85,an+ro,1+sq*.35,1-sq)); top-=hh
    return out,top
def frame(i):
    t=i/FPS; fr=np.empty((H,W,3),np.float32); z5=t-LAND[4]; fr[:]=GR if z5>=-1e-6 else C
    ps,top=pile(t); n=len(ps)
    if n<5:                                                     # the next temptation, waiting overhead, then falling
        w,h,_,x=SP[n][:4]; l=LAND[n]; st=(LAND[n-1]+.30) if n else -9; hv=-h*S*.5-75+(h*S*.62+75)*ease((t-st)/.25)+7*sin(t*7); cx=.96+(x+w/2)*S; an=(3 if n%2 else -3)*sin(t*5); q=(t-(l-FALL-PRESS))/FALL; yl=top-h*S/2; an0=5.5 if n%2 else -5.5
        if q>-.45: k=clamp((q+.45)/.45); hv-=26*sin(pi*k/2)*(q<0); an=an+(an0-an)*k
        j=max(k for k in range(5) if t>=CAPS[k][0]-1e-6) if t>=CAPS[0][0] else None
        sz=int(min((330,330,330,250,215)[n],(940,900,850,860,800)[n]/ML(CAPS[n][1]))); yc=yl-.72*sz-14; v=clamp((t-(l-PRESS))/PRESS)
        y=hv if q<0 else (hv-26)+(yc-hv+26)*q*q if q<1 else yc+(yl-yc)*(.16*sin(pi*min(1,v*2.2)/2)+.84*v**2.6); bot=y+h*S/2      # fall, meet the words, strain, crush
        if j is not None and j==n:                              # the promise stands on the pile until the book arrives
            wd=CAPS[j][1]; e=t-CAPS[j][0]; pop=1+(.30*exp(-e/.05)*cos(e*24) if j else 0); hc=.72*sz; gap=top-bot-6; sy=min(1.,max(.03,gap/hc)); ex=.96+(SP[max(n-1,0)][3]+SP[max(n-1,0)][0]/2)*S+sway(t)*((n-.4)/4.6)**1.7 if n else 540; ex+=4*sin(t*95)*(0<v<1); desc=.17*sz if any(c in wd for c in'gpyj') else .03*sz
            text(fr,wd,sz,ex,top-desc*sy-8-.741*sz,WH,sx=pop*(1+.14*(1-sy)),sy=pop*sy,py=.741)
        for p in ps: book(fr,*p)
        book(fr,n,cx,y,an,1-.03*(q>0),1+.04*(q>0))
    else:
        z=t-MORE
        if 0<z<1.30:                                            # one more?
            h=SP[5][1]*S; y=-h/2-60+(h+112)*ease(z/.35)*(1-ease((z-1.05)/.22))+5*sin(z*9); book(fr,5,540+12*sin(z*4),y,3.5*sin(z*6))
        for p in ps: book(fr,*p)
    te=t-HEAD
    if te>0:
        q=ease(te/.25); left(fr,'Tallow Street Hall',48,48,262,WH,'modak',q,-16*(1-q)); right(fr,'Saturday 20 May',42,1032,262,WH,'asap7',q,-16*(1-q))
        for l,s,b,fo,t0 in (('Spring book fair, 10 to 5',54,1562,'asap7',INFO),('New, second-hand, handmade.',39,1616,'asap5',INFO+.18)):
            q=ease((t-t0)/.25)
            if q>0: left(fr,l,s,48,b,WH,fo,q,20*(1-q))
        if t>=FREE-1e-6: right(fr,'Free',128,1032,1607,WH,'modak',1.,0,1+.4*exp(-(t-FREE)/.06))
    k=sum(a*exp(-(t-l)/.07)*cos((t-l)*80) for a,l in zip((9,15,10,16,20),LAND) if t>=l-1e-6)
    if abs(k)>.6: fr=fr[np.clip(np.arange(H)-int(k),0,H-1)]
    return np.uint8(np.clip(fr,0,255)).tobytes()
def audio(path,sr=48000):
    from scipy.signal import butter,sosfilt,fftconvolve
    import scipy.io.wavfile as wv
    n=int(sr*DUR); x=np.arange(n)/sr; dry=np.zeros(n); wet=np.zeros(n); g=np.random.default_rng(4); fl=lambda k,c,s:sosfilt(butter(2,c,k,fs=sr,output='sos'),s); tt=lambda d:np.arange(int(d*sr))/sr; m=lambda k:440*2**((k-69)/12)
    def add(s,at,v,w=.2): i=int(at*sr); q=min(len(s),n-i); dry[i:i+q]+=v*s[:q]; wet[i:i+q]+=v*w*s[:q]
    def pizz(k,d=.6): q=tt(d); f=m(k); return np.tanh(1.5*(np.sin(2*np.pi*f*q)+.6*np.sin(4*np.pi*f*q)*np.exp(-q/.1)+.35*np.sin(6*np.pi*f*q)*np.exp(-q/.05)))*np.exp(-q/.17)*np.minimum(1,q/.003)
    def xyl(k,d=.7): q=tt(d); f=m(k); return (np.sin(2*np.pi*f*q)+.35*np.sin(2*np.pi*f*3.93*q)*np.exp(-q/.02))*np.exp(-q/.15)*np.minimum(1,q/.001)
    def reed(k,d,b=0.): q=tt(d); f=m(k)*2**(b*q/d/12)*(1+.006*np.sin(2*np.pi*5.5*q)); p=np.cumsum(f)/sr; return fl('low',2600,sum(np.sin(2*np.pi*h*p)/h**1.1 for h in (1,3,5,7)))*np.minimum(1,q/.02)*np.minimum(1,(d-q)/.04)
    def thud(f,v): q=tt(.5); return v*(np.tanh(2.4*np.sin(2*np.pi*(f*q+2.6*(1-np.exp(-q/.022))))*np.exp(-q/.10))+.8*fl('band',[250,2600],g.standard_normal(len(q)))*np.exp(-q/.022)+.25*fl('high',2500,g.standard_normal(len(q)))*np.exp(-np.maximum(q-.012,0)/.05)*(q>.012))
    def whoosh(d): q=tt(d); return fl('band',[500,2400],g.standard_normal(len(q)))*(q/d)**2*np.minimum(1,(d-q)/.01)
    for l,f,v in zip(LAND,(78,58,74,56,66),(.8,1.,.85,1.05,1.1)): add(whoosh(FALL),l-FALL-PRESS,.45); add(thud(f*1.7,1.),l-PRESS,.28); add(reed(86,PRESS,-15),l-PRESS+.01,.34); add(thud(f,1.),l,v)
    bass=(43,50,47,50,43,50,45,50,43,50,47,50,42,50,45,50,43,50)            # a strolling waltz-free oom-pah in G
    for j,k in enumerate(bass): add(pizz(k-0),.0+j*.25+.005,.42) if .0+j*.25<4.6 else None
    for (at,_),ns in zip(CAPS,((67,71,74),(69,72,76),(71,74,79),(72,76,81),(74,78,84))):
        for i,k in enumerate(ns): add(reed(k,.15 if i<2 else .30),at+.02+i*.13,.20); add(xyl(k+12),at+.02+i*.13,.16)
    z=tt(1.5); sw=np.exp(-np.maximum(0,z-.35)/.52)*np.sin(z*4.7); f=330*2**(7*sw/12); add(np.sin(2*np.pi*np.cumsum(f*(1+.012*np.sin(2*np.pi*6*z)))/sr)*np.minimum(1,z/.1)*np.minimum(1,(1.5-z)/.3)*(.25+.75*np.abs(sw)),LAND[4]+.1,.42)   # whoa...
    for at in (5.2,5.75,6.2): q=tt(.16); add(np.exp(-((q*70%1)/.2))*np.sin(2*np.pi*540*q)*np.minimum(1,(.16-q)/.05),at,.28)                     # the pile creaks
    for at,k in ((HEAD,67),(INFO,71),(INFO+.18,74),(FREE,79)): add(xyl(k+12),at,.42); add(pizz(k-24),at,.5)
    add(reed(74,.16),MORE+.12,.26); add(reed(79,.42,1.2),MORE+.32,.26); add(reed(76,.12),MORE+1.05,.2); add(reed(69,.2,-2),MORE+1.18,.2)
    for k in (43,55,62,67,71,79): add(xyl(k+(12 if k>60 else 0),1.),9.25,.22,.5); add(pizz(43,.7),9.25,.6) if k==43 else None
    k=tt(1.); out=[]
    for _ in 'LR': ir=fl('low',6000,g.standard_normal(len(k)))*np.exp(-k/.17); ir/=np.sqrt((ir**2).sum()); out.append(dry+fftconvolve(wet,ir)[:n])
    o=np.tanh(np.stack(out,1)*.9)*np.minimum(1,(DUR-x)/.25)[:,None]; wv.write(path,sr,np.int16(o/np.abs(o).max()*.7*32000))
def mix(video,out):
    o=subprocess.run(['ffmpeg','-hide_banner','-i','book_fair.wav','-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr
    q=json.loads(o[o.rindex('{'):o.rindex('}')+1]); gain=min(-14-float(q['input_i']),6); print('measured',q['input_i'],'gain',round(gain,1))
    print('mix',subprocess.run(['ffmpeg','-y','-loglevel','error','-i',video,'-i','book_fair.wav','-map','0:v','-map','1:a','-c:v','copy','-af',f'volume={gain}dB,alimiter=limit=0.66:level=false:attack=1:release=40','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-t',str(DUR),out]).returncode)
if __name__=='__main__':
    if sys.argv[1]=='still':
        ts=[0,.87,1.03,1.5,1.9,2.03,2.6,2.93,3.5,3.83,4.3,4.7,4.8,5.13,5.6,7.0,8.5,9.9]; w,h=300,533
        with Pool(4) as p: R=p.map(frame,[int(round(q*FPS)) for q in ts],chunksize=1)
        c=Image.new('RGB',(6*w+50,3*h+20),'#888')
        for i,b in enumerate(R): c.paste(Image.frombytes('RGB',(W,H),b).resize((w,h),1),((i%6)*(w+10),(i//6)*(h+10)))
        c.save('book_fair-sheet.png'); Image.frombytes('RGB',(W,H),R[-1]).save('book_fair-last.png')
    elif sys.argv[1]=='audio': audio('book_fair.wav')
    elif sys.argv[1]=='mix': mix('book_fair-silent.mp4',sys.argv[2])
    else:
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','book_fair-silent.mp4'],stdin=subprocess.PIPE)
        with Pool(4) as p:
            for b in p.imap(frame,range(N),chunksize=4): ff.stdin.write(b)
        ff.stdin.close(); print('ffmpeg',ff.wait())
