import sys, numpy as np
from art import *
def norm(v): v=np.array(v,float); return v/np.linalg.norm(v)
def rs(a,w,h): return np.array(Image.fromarray(a.astype(np.float32),'F').resize((w*S,h*S),3))
def out(lum,mask,w,h,cell,ang,ink_c,base,name,gam=.65,suffix=True):
    D=np.clip(rs(np.clip(1-lum,0,1),w,h),0,1).astype(np.float32); K=rs(gaussian_filter(mask.astype(np.float32),.7),w,h)
    ink(screen(D,K,cell*S,np.deg2rad(ang),.76,gam),ink_c,name+'-ink.png')
    if base: ink(np.clip((K-.5)*6+.5,0,1),base,name+'-base.png')
def egg():
    m=1000; yy,xx=np.mgrid[0:m,0:m]/m; x=(xx-.5)*2.12; y=(yy-.5)*2.12; t=np.arctan2(y,x); r=np.hypot(x,y)
    R=.80+.085*np.sin(2*t+.6)+.075*np.sin(3*t+2.1)+.05*np.sin(5*t+.4)+.022*np.sin(9*t+1.)
    q=r/R; mask=q<1
    n1=noise(m,m,26,4); n2=noise(m,m,9,8)
    lum=1.02-.10*smooth(.55,.9,q)-.55*smooth(.86,1.,q)*(1+.35*n1)-.10*np.clip(n1,0,2)*smooth(.4,.7,q)
    lum-= .30*np.exp(-((q-.80-.03*n1)/.022)**2)*(np.sin(t-.7)>-.3)            # raised rim shadow
    for bx,by,br in [(-.55,.38,.06),(-.42,.52,.04),(.52,-.42,.05),(.2,.66,.05),(-.62,-.1,.035),(.62,.12,.04),(-.2,-.68,.035),(.38,.56,.03)]:
        d=np.hypot(x-bx,y-by)/br; lum-=.8*np.exp(-((d-1)/.28)**2)*(.45+.55*((x-bx+y-by)/(br*1.4)))
    cx,cy,ry=-.05,-.06,.375; d=np.hypot(x-cx,y-cy)/ry
    sh=np.hypot(x-cx-.075,y-cy-.085)/ry; lum-=.85*(1-smooth(.9,1.28,sh))
    ym=d<1; z=np.sqrt(np.clip(1-d*d,0,1)); X,Y=(x-cx)/ry,(y-cy)/ry; L=norm([-.5,-.6,.65]); H=norm([-.5,-.6,1.65])
    l=np.clip(X*L[0]+Y*L[1]+z*L[2],0,1); yl=.22+.86*l**.8+.15*smooth(.75,1,d)*(X+Y>0)
    out(lum,mask&~ym,1180,1180,10,20,'#e8331a',None,'egg'); K=rs(gaussian_filter(mask.astype(np.float32),.7),1180,1180); ink(np.clip((K-.5)*6+.5,0,1),'#ffffff','egg-base.png')
    out(np.where(ym,yl,1),ym,1180,1180,10,20,'#e8331a','#ffd23f','yolk')
def cactus():
    w,h=760,1330; W,Hh=w,h; yy,xx=np.mgrid[0:Hh,0:W].astype(float); lum=np.zeros((Hh,W)); mask=np.zeros((Hh,W),bool); rng=np.random.default_rng(2)
    L=norm([-.6,-.35,.7])
    def limb(pts,wd,ribs):
        nonlocal lum,mask
        P=np.array(pts,float); seg=np.diff(P,axis=0); ln=np.hypot(*seg.T); cum=np.r_[0,np.cumsum(ln)]
        best=np.full((Hh,W),1e9); lat=np.zeros((Hh,W)); al=np.zeros((Hh,W)); nxl=np.zeros((Hh,W)); nyl=np.zeros((Hh,W))
        for i in range(len(seg)):
            u=seg[i]/ln[i]; dx,dy=xx-P[i,0],yy-P[i,1]; a=dx*u[0]+dy*u[1]; ac=np.clip(a,0,ln[i]); 
            dd=np.hypot(dx-ac*u[0],dy-ac*u[1]); sel=dd<best; best=np.where(sel,dd,best)
            lat=np.where(sel,-dx*u[1]+dy*u[0],lat); al=np.where(sel,cum[i]+a,al); nxl=np.where(sel,-u[1],nxl); nyl=np.where(sel,u[0],nyl)
        over=np.maximum(al-cum[-1],0); rad=wd*np.sqrt(np.clip(1-(over/wd)**2,1e-4,1)); m=(best<wd)
        q=np.clip(lat/rad,-1,1); th=np.arcsin(q); ph=th*ribs/np.pi; f=ph-np.round(ph)
        n_l=np.clip(q+ .70*np.sin(2*np.pi*f)*np.cos(th),-1,1); nz=np.sqrt(np.clip(1-n_l**2,0,1)); up=over/wd
        l=np.clip((n_l*nxl)*L[0]+(n_l*nyl)*L[1]-up*.5*L[1]*-1*-1+nz*L[2],0,1)
        s=.05+1.0*l**1.1-.55*np.exp(-((np.abs(f)-.5)/.10)**2)
        # areoles with spines on rib crests
        k=al/(wd*.42)+.5*(np.round(ph)%2); fa=(k-np.round(k))*wd*.42; fb=f*np.cos(th)*wd*np.pi/ribs
        st=(np.hypot(fa,fb)<4.2)|((np.abs(np.abs(fa)-np.abs(fb))<1.7)&(np.hypot(fa,fb)<15)); pass
        # contact shadow of this limb on what is behind
        sh=gaussian_filter(m.astype(float),9); lum=np.where(mask&~m,lum-1.0*np.roll(sh,(10,12),(0,1)),lum)
        lum=np.where(m,s,lum); mask|=m
    arc=lambda cx,cy,r,a,b,n=14:[(cx+r*np.cos(t),cy+r*np.sin(t)) for t in np.linspace(np.deg2rad(a),np.deg2rad(b),n)]
    limb([(380,700),(250,705)]+arc(205,620,86,80,180)+[(119,420)],66,5)
    limb([(380,560),(520,565)]+arc(560,480,86,100,0)+[(646,250)],66,5)
    limb([(380,1120),(380,175)],132,8)
    pot=yy>1060; lum=np.where(pot,1,lum); mask&=~pot
    out(lum,mask,w,h,7,18,'#0b6b42','#9fe3c4','cactus',.7)
    from scipy.ndimage import binary_erosion
    K=rs(gaussian_filter(binary_erosion(mask,iterations=5,border_value=1).astype(np.float32),.7),w,h); ink(np.clip((K-.5)*6+.5,0,1),'#9fe3c4','cactus-base.png')
    # pot
    top,rim,bot=1050,1130,1318; rr=np.where(yy<rim,222,np.interp(yy,[rim,bot],[196,146])); u=(xx-380)/rr; pm=(np.abs(u)<1)&(yy>top)&(yy<bot)
    pl=.10+1.0*np.clip(np.clip(u,-1,1)*L[0]+np.sqrt(np.clip(1-u*u,0,1))*L[2],0,1)**1.1; pl-=.75*np.exp(-np.maximum(yy-rim,0)/22)*(yy>=rim)
    out(pl,pm,w,h,8,18,'#e8331a','#ffd23f','pot',.7)
def pawn():
    from scipy.interpolate import PchipInterpolator as Pch
    w,h=280,370; k=3; W,Hh=w*k,h*k; yy,xx=np.mgrid[0:Hh,0:W]/k*1.0; y=yy; x=xx-140
    ys=np.array([128,134,142,150,156,162,170,200,240,275,288,292,298,304,308,316,330,340,350.]); r_=np.array([40,58,64,60,44,40,37,36,46,64,72,84,88,84,82,94,104,106,103.])
    prof=np.where((y>=128)&(y<=350),Pch(ys,r_)(np.clip(y,128,350)),0); hy,hr=84,53; hd=np.sqrt(np.clip(hr**2-(y-hy)**2,0,None)); R=np.where(y<128,hd,prof)
    head=(np.hypot(x,y-hy)<hr)&(y<131)
    R=np.maximum(R,1e-3); u=np.clip(x/R,-1,1); mask=(np.abs(x)<R)&(R>2)
    slope=np.gradient(R,1/k,axis=0); slope=np.clip(gaussian_filter(slope,2),-2.2,2.2)
    nz=np.sqrt(1-u*u); N=np.stack([u,-slope,nz],-1); hN=np.stack([x/hr,(y-hy)/hr,np.sqrt(np.clip(1-(x/hr)**2-((y-hy)/hr)**2,0,1))],-1)
    N=np.where(head[...,None],hN,N); N/=np.linalg.norm(N,axis=-1,keepdims=True)
    L=norm([-.6,-.5,.62]); H=norm([-.6,-.5,1.62]); lum=.02+.95*np.clip(N@L,0,1)**1.05+.6*np.clip(N@H,0,1)**40
    lum-=.75*np.exp(-np.maximum(y-160,0)/16)*(y>160)*(y<290)
    for c,n in (('#2337c8','pawn-blue'),('#e8331a','pawn-red')): out(lum,mask,w,h,5.6,20,c,'#ffffff' if 'blue' in n else '#ffd23f',n,.7)
def ball():
    m=1000; yy,xx=np.mgrid[0:m,0:m]; x=(xx-m/2)/(m*.485); y=(yy-m/2)/(m*.485); r=np.hypot(x,y); z=np.sqrt(np.clip(1-r*r,0,1))
    a=np.deg2rad(-20); Y=y*np.cos(a)-z*np.sin(a); Z=y*np.sin(a)+z*np.cos(a); 
    lat=np.arcsin(np.clip(Y,-1,1)); nr=19; li=np.floor((lat/np.pi+.5)*nr); lc=((li+.5)/nr-.5)*np.pi; nc=np.maximum(np.round(2*nr*np.cos(lc)),3)
    lon=np.arctan2(x,Z); lo=(lon/(2*np.pi)+.5)*nc+.37*li; oi=np.floor(lo); ln=((oi+.5-.37*li)/nc-.5)*2*np.pi
    rng=np.random.default_rng(9); T=rng.random((64,256)); rnd=T[li.astype(int)%64,oi.astype(int)%256]
    cx=np.cos(lc)*np.sin(ln); cY=np.sin(lc); cZ=np.cos(lc)*np.cos(ln); cy=cY*np.cos(-a)-cZ*np.sin(-a); cz=cY*np.sin(-a)+cZ*np.cos(-a)
    L=norm([-.5,-.6,.62]); l=np.clip(cx*L[0]+cy*L[1]+cz*L[2],0,1); fx=lo-oi; fy=(lat/np.pi+.5)*nr-li
    lum=.05+.62*l**1.3+(rnd-.5)*.62+.7*l**14+.22*(1-fx-fy+.5)*.6
    lum=np.where((rnd>.9)&(l>.15),1.05,lum); lum=np.where((fx<.085)|(fx>.915)|(fy<.085)|(fy>.915),-.1,lum)
    out(lum,r<1,900,900,7,24,'#17130f','#ffffff','ball',.7)
globals()[sys.argv[1]]()
