import numpy as np, sys
from numba import njit, prange
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter, map_coordinates
S=3
def hexc(h): return tuple(int(h[i:i+2],16) for i in (1,3,5))
def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)

@njit(parallel=True)
def screen(dark,mask,cell,ang,gmax,gamma):
    H,W=dark.shape; out=np.zeros((H,W),np.float32)
    c,s=np.cos(ang),np.sin(ang)
    for y in prange(H):
        for x in range(W):
            u=(x*c+y*s)/cell; v=(-x*s+y*c)/cell
            iu=int(np.floor(u)); iv=int(np.floor(v)); best=1e9
            for a in range(-1,2):
                for b in range(-1,2):
                    cu=iu+a+.5; cv=iv+b+.5
                    px=(cu*c-cv*s)*cell; py=(cu*s+cv*c)*cell
                    ix=int(px); iy=int(py)
                    if ix<0 or iy<0 or ix>=W or iy>=H: 
                        ix=min(max(ix,0),W-1); iy=min(max(iy,0),H-1)
                    if mask[iy,ix]<.5: continue
                    d=dark[iy,ix]
                    if d<.035: continue
                    r=gmax*cell*d**gamma
                    q=np.sqrt((x-px)**2+(y-py)**2)-r
                    if q<best: best=q
            t=.5-best
            out[y,x]=0 if t<0 else (1 if t>1 else t)
    return out

def ink(alpha,color,name):
    # quantised alpha palette PNG: one flat ink
    a=np.clip(np.round(alpha*15),0,15).astype(np.uint8)
    im=Image.fromarray(a,'P'); im.putpalette(list(hexc(color))*16)
    im.save(name,transparency=bytes([int(i*17) for i in range(16)]),optimize=True); print(name,im.size)

def noise(h,w,sig,seed):
    r=np.random.default_rng(seed); n=gaussian_filter(r.standard_normal((h,w)),sig,mode='wrap'); return n/n.std()

def moon(px=1540,ink_c='#2337c8',base='#ff9ccb'):
    n=px*S; m=900
    yy,xx=np.mgrid[0:m,0:m]; R=m*.485; X=(xx-m/2)/R; Y=(yy-m/2)/R; rr=np.hypot(X,Y)
    Z=np.sqrt(np.clip(1-rr**2,0,1)); 
    r=np.random.default_rng(11); hgt=np.zeros((m,m)); alb=np.zeros((m,m))
    P=np.stack([X,Y,Z],-1)
    def crater(c,rad,dep):
        nonlocal hgt,alb
        c=np.array(c)/np.linalg.norm(c); d=np.arccos(np.clip(P@c,-1,1))/rad
        hgt+=.55*dep*rad*(np.where(d<1,(d**2-1)*1.0,0)+.5*np.exp(-((d-1)/.17)**2))
    for x,y,rad,dep in [(-.42,-.38,.27,.5),(.28,-.52,.17,.6),(.1,.12,.33,.42),(-.55,.22,.2,.6),(.62,.02,.18,.6),(-.18,.62,.24,.55),(.42,.55,.2,.6),(-.05,-.22,.11,.8),(-.78,-.1,.13,.7),(.5,-.24,.1,.8),(-.3,.05,.1,.8),(.03,-.78,.15,.7),(.72,.36,.11,.7),(-.62,.58,.12,.7)]:
        crater((x,y,np.sqrt(max(.02,1-x*x-y*y))),rad,dep)
    for _ in range(38):
        a=r.uniform(0,6.28); q=np.sqrt(r.uniform(0,.93)); x,y=q*np.cos(a),q*np.sin(a)
        crater((x,y,np.sqrt(1-q*q)),r.uniform(.025,.065),.7)
    hgt+=.0035*noise(m,m,14,1)+.0012*noise(m,m,5,2)
    gy,gx=np.gradient(hgt*R)
    N=np.stack([X-gx*1.0,Y-gy*1.0,Z+.0],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True)
    L=np.array([-.50,-.62,.62]); L/=np.linalg.norm(L)
    lam=np.clip(N@L,0,1)
    mare=smooth(.2,1.4,noise(m,m,70,5))
    lum=lam**.8*(1-.38*mare)*1.12
    dark=np.clip(1-lum,0,1); dark=np.clip((dark-.1)/.82,0,1)
    mask=(rr<1).astype(np.float32)
    up=lambda a:np.array(Image.fromarray(a.astype(np.float32),'F').resize((n,n),3))
    d=np.clip(up(dark),0,1).astype(np.float32); k=up(mask)
    ink(screen(d,k,11*S,np.deg2rad(22),.76,.62),ink_c,'moon-ink.png')
    ink(np.clip((up(gaussian_filter(mask,.6))-.5)*4+.5,0,1),base,'moon-base.png')

def vinyl(px=1180,ink_c='#17130f'):
    n=px*S; m=1180
    yy,xx=np.mgrid[0:m,0:m]; R=m*.49; X=(xx-m/2)/R; Y=(yy-m/2)/R; r=np.hypot(X,Y); t=np.arctan2(Y,X)
    def lobe(a,w): 
        d=np.abs((t-a+np.pi)%(2*np.pi)-np.pi); return np.exp(-(d/w)**2)
    rng=np.random.default_rng(3); g=gaussian_filter(rng.standard_normal(m),2.2); g/=g.std()
    gr=np.interp(r*m*.5,np.arange(m),g)
    hi=0
    for a,w,s in [(-2.25,.40,.98),(-2.25+np.pi,.40,.98),(-.95,.17,.62),(-.95+np.pi,.17,.62)]: hi=hi+s*lobe(a,w)
    lum=.03+hi*(.80+.17*gr)
    for q in (.47,.585,.70,.80,.905): lum+= (.10+.5*np.clip(hi,0,1))*np.exp(-((r-q)/.0065)**2)
    lum=np.where(r>.965,.06+.75*hi,lum)
    lum=np.where(r<.40,.04+.5*hi,lum)
    dark=np.clip(1-lum,0,1); mask=((r<1)&(r>.345)).astype(np.float32)
    up=lambda a:np.array(Image.fromarray(a.astype(np.float32),'F').resize((n,n),3))
    ink(screen(np.clip(up(dark),0,1).astype(np.float32),up(mask),9*S,np.deg2rad(15),.78,.7),ink_c,'vinyl-ink.png')

def fish(w=1060,h=300,ink_c='#2337c8',base='#ffffff',flip=False,seed=1,name='fish'):
    m=2; W,H=w*m,h*m; yy,xx=np.mgrid[0:H,0:W]; x=xx/W; cy=H*.5
    # body profile (head at left)
    kx=[0,.012,.05,.12,.2,.32,.45,.6,.72,.8,.86,.9]; 
    top=[.0,.10,.21,.31,.375,.415,.41,.345,.255,.17,.115,.10]; bot=[.0,.07,.19,.30,.37,.425,.42,.34,.24,.155,.11,.10]
    from scipy.interpolate import PchipInterpolator as Pch
    T=Pch(kx,top)(np.clip(x,0,.9))*H; B=Pch(kx,bot)(np.clip(x,0,.9))*H
    v=np.where(yy<cy,(yy-cy)/np.maximum(T,1),(yy-cy)/np.maximum(B,1))
    body=(np.abs(v)<1)&(x<.9)
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); P=lambda pts:[(a*W,b*H) for a,b in pts]
    d.polygon(P([(.865,.40),(.92,.30),(.995,.07),(.985,.25),(.955,.47),(.955,.53),(.985,.75),(.995,.93),(.92,.70),(.865,.60)]),fill=255)
    d.polygon(P([(.43,.12),(.47,.0),(.505,.02),(.56,.17),(.55,.2)]),fill=255)
    d.polygon(P([(.53,.88),(.57,.985),(.60,.975),(.625,.82)]),fill=255)
    d.polygon(P([(.72,.72),(.76,.82),(.80,.74),(.82,.66)]),fill=255)
    fins=np.array(im.filter(ImageFilter.GaussianBlur(3)))>127
    # tone
    lum=np.interp(v,[-1,-.72,-.42,-.25,-.05,.2,.5,.75,1],[.10,.10,.30,.72,.97,.93,.80,.52,.18])
    # scales
    sw=.0265*W; sh=.082*H; row=np.floor((yy-cy)/sh); sx=((xx/sw+.5*(row%2))%1)-.5; sy=((yy-cy)/sh)%1
    edge=np.abs(np.hypot(sx*1.15+.35,(sy-.5)*1.0)-.62)
    sc=np.exp(-(edge/.10)**2)*smooth(.215,.27,x)*(1-smooth(.80,.88,x))
    lum=lum-sc*np.where(lum>.5,.55,-.42)
    # spots along flank
    for i in range(9):
        cx=.27+i*.062; lum-=.9*np.exp(-(((x-cx)/.0105)**2+((v+.20)/.085)**2)**1.6)
    # head
    head=1-smooth(.195,.203,x-.028*(1-np.minimum(v*v,1)))
    hl=np.interp(v,[-1,-.5,-.2,.3,.7,1],[.08,.22,.7,.95,.7,.25]); lum=lum*(1-head)+hl*head
    gill=np.exp(-(((x-.028*(1-np.minimum(v*v,1)))-.2)/.0052)**2); lum-=1.1*gill
    g2=np.exp(-(((x-.02*(1-np.minimum(v*v,1)))-.155)/.0035)**2)*(v>-.35); lum-=.7*g2
    ex,ey=.082*W,cy-.055*H; rr=np.hypot(xx-ex,yy-ey)/(.062*H)
    lum=np.where(rr<1.35,.98,lum); lum=np.where((rr<1.35)&(rr>1.12),.05,lum); lum=np.where(rr<.62,0,lum); lum=np.where(np.hypot(xx-ex+.018*H,yy-ey+.018*H)<.016*H,1,lum)
    mouth=np.abs(yy-(cy+.03*H+(x*W)*.10))<.009*H; lum=np.where(mouth&(x<.052),0,lum)
    # fins rays
    ray=.5+.5*np.sin((yy-cy)*.16+0*xx); fl=.30+.45*ray
    a=np.arctan2(yy-cy,xx-.84*W); fl=np.where(x>.86,.30+.6*(.5+.5*np.sin(a*46)),.25+.6*(.5+.5*np.sin((xx+.5*yy)*.17)))
    pect=((x-.255)/.055)**2+((v-.45-(x-.2)*2.2)/.20)**2; 
    lum=np.where(pect<1,.35+.5*(.5+.5*np.sin((v-(x-.2)*2.2)*48)),lum); lum=np.where((pect<1.25)&(pect>.93),.05,lum)
    mask=body|fins; lum=np.where(body,lum,fl)
    dark=np.clip(1-lum,0,1).astype(np.float32); 
    if flip: dark=dark[:,::-1]; mask=mask[:,::-1]
    up=lambda a:np.array(Image.fromarray(a.astype(np.float32),'F').resize((w*S,h*S),3))
    pad=8*S; 
    D=np.pad(np.clip(up(dark),0,1).astype(np.float32),pad); K=np.pad(up(gaussian_filter(mask.astype(np.float32),2)),pad)
    A=screen(D,K,5.6*S,np.deg2rad(20+seed*4),.76,.75)
    yy2,xx2=np.mgrid[0:A.shape[0],0:A.shape[1]]; exx=.082*w; exx=(w-exx if flip else exx)*S+pad; eyy=(h*.5-.055*h)*S+pad; u=h*S
    c=lambda r,dx=0:np.clip(r*u-np.hypot(xx2-exx+dx*u,yy2-eyy+abs(dx)*u)+.5,0,1)
    A=np.maximum(A,c(.078)); A=A*(1-c(.060)); A=np.maximum(A,c(.036)); A=A*(1-c(.011,.013))
    ink(A,ink_c,name+'-ink.png')
    ink(np.clip((K-.5)*8+.5,0,1),base,name+'-base.png')

@njit(parallel=True)
def tom(m):
    lum=np.zeros((m,m),np.float32); mask=np.zeros((m,m),np.float32); ax=np.zeros((m,m),np.float32)
    tilt=.62; ct,st=np.cos(tilt),np.sin(tilt)
    ph=np.array([0.,.95,1.75,2.75,3.5,4.4,5.35]); 
    def f(x,y,z):
        # rotate so axis (0,1,0) tips to viewer
        Y=y*ct+z*st; Z=-y*st+z*ct; X=x
        r=np.sqrt(X*X+Y*Y+Z*Z)+1e-9; phi=np.arctan2(Z,X); s=np.sqrt(X*X+Z*Z)/r
        g=0.
        for p in ph:
            d=abs((phi-p+np.pi)%(2*np.pi)-np.pi); g+=np.exp(-(d/.17)**2)
        k=Y/r
        R=1.-.115*g*min(1.,s*1.6)*(1. if k>-.4 else .6)-.20*k*k
        if k>0: R-=.30*np.exp(-(s/.26)**2)
        return r-R
    L=np.array([-.55,.62,.56]); L/=np.sqrt((L**2).sum())
    for j in prange(m):
        for i in range(m):
            x=(i/m-.5)*2.3; y=-(j/m-.5)*2.3; z=1.6; hit=False
            for _ in range(140):
                d=f(x,y,z)
                if d<.0015: hit=True; break
                z-=max(d*.45,.0015)
                if z<-1.4: break
            if hit:
                e=.012
                nx=f(x+e,y,z)-f(x-e,y,z); ny=f(x,y+e,z)-f(x,y-e,z); nz=f(x,y,z+e)-f(x,y,z-e)
                q=np.sqrt(nx*nx+ny*ny+nz*nz); nx/=q; ny/=q; nz/=q
                l=max(0.,nx*L[0]+ny*L[1]+nz*L[2]); hx,hy,hz=L[0],L[1],L[2]+1; hq=np.sqrt(hx*hx+hy*hy+hz*hz)
                sp=max(0.,(nx*hx+ny*hy+nz*hz)/hq)**38
                rim=(1-max(0.,nz))**3
                lum[j,i]=.06+.72*l**1.15+.75*sp+.16*rim*(1 if nx>0 else 0); mask[j,i]=1
    return lum,mask
def tomato(px=1330,ink_c='#e8331a',base='#ffd23f'):
    n=px*S; lum,mask=tom(1000); yy=np.arange(1000)[:,None]/1000; lum=np.where(yy>.8,np.minimum(lum,.06),lum)
    up=lambda a:np.array(Image.fromarray(a.astype(np.float32),'F').resize((n,n),3))
    dark=np.clip(1-lum,0,1); dark=np.clip((dark-.06)/.8,0,1)
    ink(screen(np.clip(up(dark),0,1).astype(np.float32),up(mask),11*S,np.deg2rad(24),.76,.62),ink_c,'tomato-ink.png')
    ink(np.clip((up(gaussian_filter(mask,.6))-.5)*4+.5,0,1),base,'tomato-base.png')
if __name__=='__main__':
    A=sys.argv[1:] 
    if 'moon' in A: moon()
    if 'vinyl' in A: vinyl()
    if 'fish' in A: fish(name='fish-a',seed=0); fish(name='fish-b',seed=2,flip=True)
    if 'tomato' in A: tomato()
