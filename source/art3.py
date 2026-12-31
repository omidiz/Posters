import sys, numpy as np
from art import *
from scipy.interpolate import PchipInterpolator as Pch
from scipy.ndimage import distance_transform_edt as edt, rotate, binary_erosion
def norm(v): v=np.array(v,float); return v/np.linalg.norm(v)
LT=norm([-.55,-.55,.62]); HV=norm(LT+np.array([0,0,1]))
def out(lum,mask,w,h,cell,ang,ink_c,base,name,gam=.68,er=0):
    rs=lambda a:np.array(Image.fromarray(a.astype(np.float32),'F').resize((w*S,h*S),3))
    D=np.clip(rs(np.clip(1-lum,0,1)),0,1).astype(np.float32); K=rs(gaussian_filter(mask.astype(np.float32),.7))
    ink(screen(D,K,cell*S,np.deg2rad(ang),.76,gam),ink_c,name+'-ink.png')
    if base:
        if er: K=rs(gaussian_filter(binary_erosion(mask,iterations=er).astype(np.float32),.7))
        ink(np.clip((K-.5)*6+.5,0,1),base,name+'-base.png')
def lit(nx,ny,nz,a=.05,d=.9,s=.5,p=30):
    q=np.sqrt(nx*nx+ny*ny+nz*nz)+1e-9; nx,ny,nz=nx/q,ny/q,nz/q
    return a+d*np.clip(nx*LT[0]+ny*LT[1]+nz*LT[2],0,1)**1.1+s*np.clip(nx*HV[0]+ny*HV[1]+nz*HV[2],0,1)**p
def hshade(h,k=1.,**kw):
    gy,gx=np.gradient(h); return lit(-gx*k,-gy*k,np.ones_like(h),**kw)

def speaker():
    m=1100; yy,xx=np.mgrid[0:m,0:m]; x=(xx-m/2)/(m*.49); y=(yy-m/2)/(m*.49); r=np.hypot(x,y)
    q=np.linspace(0,1.05,2000); h=np.zeros_like(q)
    h=np.where(q<.27,-.34+.17*np.sqrt(np.clip(1-(q/.29)**2,0,1)),h)
    h=np.where((q>=.27)&(q<.74),-.36+.36*((q-.27)/.47)**.8,h)
    h=np.where((q>=.74)&(q<.90),.0+.10*np.sqrt(np.clip(1-((q-.82)/.08)**2,0,1)),h)
    h=np.where((q>=.90)&(q<.985),.045,h); h=gaussian_filter(h,7)
    for c in (.36,.44,.52,.60,.68): h+=.007*np.exp(-((q-c)/.008)**2)
    H=np.interp(r,q,h)*m*.49; lum=hshade(H,1.25,a=.0,d=1.0,s=.45,p=26)
    lum-=.8*np.exp(-((r-.275)/.014)**2)+.75*np.exp(-((r-.742)/.010)**2)+.75*np.exp(-((r-.902)/.008)**2)
    for i in range(8):
        a=i*np.pi/4+.39; d=np.hypot(x-.943*np.cos(a),y-.943*np.sin(a))/.026; lum=np.where(d<1,np.where(np.abs((x-.943*np.cos(a))*.8+(y-.943*np.sin(a))*.6)<.006,0,1),lum); lum-=.9*np.exp(-((d-1.12)/.16)**2)
    out(lum,r<.99,1080,1080,9,22,'#17130f','#ff9ccb','speaker')

def cello():
    w,h=620,1500; m=2; W,Hh=w*m,h*m; yy,xx=np.mgrid[0:Hh,0:W]/m*1.0; cx=310.; dx=np.abs(xx-cx)
    ky=[640,648,668,710,765,820,862,880,900,935,985,1035,1062,1078,1100,1150,1225,1300,1360,1400,1418,1424]
    kw=[20,88,140,176,184,168,158,172,136,116,110,126,150,192,186,212,232,218,168,104,50,8]
    HW=np.where((yy>=640)&(yy<=1424),Pch(ky,kw)(np.clip(yy,640,1424)),0); body=dx<HW
    d=edt(body)/m; hh=26*(1-np.exp(-d/24)); g=gaussian_filter(np.random.default_rng(3).standard_normal((Hh,W)),(60,1.6)); g/=g.std()
    lum=hshade(gaussian_filter(hh,2)*m,1.5,a=.10,d=.92,s=.3,p=20)+.075*g; lum-=.75*np.exp(-((d-11)/1.7)**2); lum-=.55*np.exp(-(d/3.2)**2)
    lum-=.45*smooth(-60,190,xx-cx)*(1-.25*smooth(900,700,yy))
    im=Image.new('L',(W,Hh),0); dr=ImageDraw.Draw(im); P=lambda p:[(a*m,b*m) for a,b in p]
    for s in (-1,1):
        pts=[]; 
        for t in np.linspace(0,1,60):
            pts.append((cx+s*(76+26*np.sin((t-.5)*np.pi)*1.0-0*t),945+175*t))
        for i,(a,b) in enumerate(pts):
            rr=(2.5+5.0*np.sin(np.pi*i/59))*m; dr.ellipse((a*m-rr,b*m-rr,a*m+rr,b*m+rr),fill=255)
        for a,b,rr in ((cx+s*62,952,10),(cx+s*92,1114,12)): dr.ellipse(((a-rr)*m,(b-rr)*m,(a+rr)*m,(b+rr)*m),fill=255)
        dr.rectangle(((cx+s*88-13)*m,1031*m,(cx+s*88+13)*m,1035*m),fill=255)
    lum=np.where(np.array(im)>127,-.1,lum)
    mask=body.copy()
    def part(poly,val):
        nonlocal lum,mask
        i=Image.new('L',(W,Hh),0); ImageDraw.Draw(i).polygon(P(poly),fill=255); M=np.array(i)>127; sh=gaussian_filter(M.astype(float),5*m); lum=np.where(body&~M,lum-.8*np.roll(sh,(8*m,9*m),(0,1)),lum)
        lum=np.where(M,val,lum); mask|=M
    u=(xx-cx)
    part([(cx-27,-20),(cx+27,-20),(cx+36,900),(cx-36,900)],.30+.55*np.exp(-((u+14)/7)**2)-.2*(u>12))
    part([(cx-30,1175),(cx-20,1165),(cx+20,1165),(cx+30,1175),(cx+15,1385),(cx-15,1385)],.22+.7*np.exp(-((u+9)/6)**2))
    part([(cx-52,1050),(cx-44,1012),(cx+44,1012),(cx+52,1050),(cx+30,1050),(cx+20,1036),(cx-20,1036),(cx-30,1050)],.95)
    part([(cx-5,1420),(cx+5,1420),(cx+3,1500),(cx-3,1500)],.1)
    for i in (-1.5,-.5,.5,1.5):
        sx=cx+i*np.interp(yy,[0,1012,1175],[12,20,11]); lum=np.where((np.abs(xx-sx)<1.9)&(yy<1178),1.0,lum); lum=np.where((np.abs(xx-sx-3.6)<1.7)&(yy<1178)&(yy>880),lum-.45,lum)
    out(lum[::1],mask,w,h,6.4,24,'#e8331a','#ffd23f','cello',.72,er=2)

def crown():
    w,h=960,760; m=1; yy,xx=np.mgrid[0:h,0:w]*1.0; x=xx-480; y=yy-560; s,c=.30,.954; n=8; rng=0
    amp,b0=250,170
    Hf=lambda p:b0+amp*np.abs(((p*n/(2*np.pi)+.5)%1)*2-1)**1.35 
    lum=np.ones((h,w)); mask=np.zeros((h,w),bool)
    def wall(sign):
        hh=np.full((h,w),100.)
        for _ in range(25):
            R=330+.17*hh; cp=np.sqrt(np.clip(1-(x/R)**2,0,1))*sign; hh=.5*hh+.5*np.clip((cp*R*s-y)/c,-50,600)
        R=330+.17*hh; ok=np.abs(x)<R; ph=np.arctan2(x/R,cp); return hh,ph,cp,ok,R
    def ball(p,front):
        nonlocal lum,mask
        R=330+.17*(b0+amp); X=R*np.sin(p); Y=np.cos(p)*R*s-(b0+amp+18)*c; r=30 if front else 25; q=((x-X)**2+(y-Y)**2)/r**2; M=q<1; z=np.sqrt(np.clip(1-q,0,1))
        v=lit((x-X)/r,(y-Y)/r,z,a=.0,d=1.,s=.6); 
        if not front: v=v*.75
        lum=np.where((q<1.35)&mask,lum-.6,lum); lum=np.where(M,v,lum); mask|=M
    P=[k*2*np.pi/n+np.pi/n*0+np.pi/n for k in range(n)]
    P=[(k+.0)*2*np.pi/n+np.pi/n*(1) for k in range(n)]
    # Hf peaks where frac=0 or 1 -> p*n/2pi+.5 integer
    hh,ph,cp,ok,R=wall(-1); M=ok&(hh>0)&(hh<Hf(ph)); v=.30-.25*(x/R)*-1*0+.35*np.clip(x/R,-1,1)-.30*smooth(200,20,hh); lum=np.where(M,v,lum); mask|=M
    for p in P:
        if np.cos(p)<0: ball(p,False)
    hh,ph,cp,ok,R=wall(1); M=ok&(hh>0)&(hh<Hf(ph)); v=lit(x/R,0*x+.10,cp,a=.14,d=1.0,s=.5,p=24)
    e=Hf(ph)-hh; v=v-.85*np.exp(-((e-20)/4.5)**2)
    band=(hh<112); 
    for e0 in (14,112): v-=.95*np.exp(-((hh-e0)/4.5)**2); v+=.35*np.exp(-((hh-e0+10)/5)**2)
    jj=np.round(ph*n/np.pi); a=(ph-jj*np.pi/n)*R*1.0; bh=hh-63; dia=(np.abs(a)/np.where(jj%2==0,34,18)+np.abs(bh)/np.where(jj%2==0,34,18)); 
    rd=np.hypot(a,bh)/np.where(jj%2==0,31,16); J=np.where(jj%2==0,dia,rd); v=np.where(band&(J<1),np.where(a+bh*-1<0,.05,.55)+.0,v); v=np.where(band&(J>=1)&(J<1.25),1.05,v); v=np.where(band&(J>=1.25)&(J<1.42),0,v)
    # rosette on each point
    a2=ph*n/(2*np.pi)+.5; a2=(a2-np.round(a2))*2*np.pi/n*R; r2=np.hypot(a2,hh-235)/24; v=np.where(r2<1,.02,v); v=np.where((r2>=1)&(r2<1.3),1.05,v)
    lum=np.where(M,v,lum); mask|=M
    for p in P:
        if np.cos(p)>0: ball(p,True)
    out(lum,mask,w,h,7.2,20,'#17130f','#ffd23f','crown',.72)

def banana():
    w,h=1040,640; yy,xx=np.mgrid[0:h,0:w]*1.0; t=np.linspace(0,1,400)
    A=np.deg2rad(168-156*t); px=520+430*np.cos(A); py=30+470*np.sin(A)*1.0
    wd=Pch([0,.04,.075,.16,.35,.55,.75,.9,.97,1],[23,20,27,70,102,108,96,56,24,17])(t)
    from scipy.spatial import cKDTree
    dd,ii=cKDTree(np.c_[px,py]).query(np.c_[xx.ravel(),yy.ravel()]); dd=dd.reshape(h,w); ii=ii.reshape(h,w)
    tx=np.gradient(px); ty=np.gradient(py); q=np.hypot(tx,ty); tx/=q; ty/=q
    lat=-(xx-px[ii])*ty[ii]+(yy-py[ii])*tx[ii]; u=lat/wd[ii]; T=t[ii]; mask=dd<wd[ii]
    # five flat-ish facets
    # u<0 is the inner (upper) side? decide by normal direction
    nxl,nyl=-ty[ii],tx[ii]; th=np.arcsin(np.clip(u,-1,1)); k=np.array([-1.25,-.62,.05,.72,1.3]); idx=np.abs(th[...,None]-k).argmin(-1); tf=.62*k[idx]+.38*th
    lum=lit(np.sin(tf)*nxl,np.sin(tf)*nyl,np.cos(tf),a=.10,d=1.0,s=.25,p=18)
    for b in (-.935,-.285,.385,1.01): lum-=.42*np.exp(-((th-b)/.032)**2)*smooth(.10,.2,T)*(1-smooth(.86,.94,T))
    lum=np.where(T<.085,lum*.55-.05,lum); lum-=1.3*smooth(.955,.985,T); lum-=1.2*(1-smooth(.004,.02,T))
    r=np.random.default_rng(5)
    for _ in range(26):
        c=r.integers(70,350); f=r.uniform(-.75,.75); X=px[c]-ty[c]*wd[c]*f; Y=py[c]+tx[c]*wd[c]*f; a=(xx-X)*tx[c]+(yy-Y)*ty[c]; b=-(xx-X)*ty[c]+(yy-Y)*tx[c]; lum-=1.1*np.exp(-((a/r.uniform(8,22))**2+(b/r.uniform(2.5,5))**2))
    out(lum,mask,w,h,7.6,20,'#e8331a','#ffd23f','banana',.72)

def mic():
    w,h=560,1500; yy,xx=np.mgrid[0:h,0:w]*1.0; x=xx-280
    y=yy; R0=208; cy=236
    prof=Pch([0,400,418,440,470,500,520,640,1000,1500],[1,150,158,158,150,120,112,108,92,74])(np.clip(y,0,1500))
    sphere=np.hypot(x,(y-cy)/1.06)<R0; head=sphere&(y<412); hr=np.sqrt(np.clip(R0**2-((y-cy)/1.06)**2,1,None))
    body=(np.abs(x)<prof)&(y>=405); mask=head|body
    u=np.clip(x/np.where(head,hr,prof),-1,1); z=np.sqrt(1-u*u); ny=np.where(head,(y-cy)/R0,0)
    nz=np.where(head,np.sqrt(np.clip(1-(x/R0)**2-((y-cy)/1.06/R0)**2,0,1)),z)
    lum=lit(np.where(head,x/R0,u),ny,nz,a=.02,d=1.02,s=.45,p=22)
    lon=np.arctan2(x/R0,np.maximum(nz,1e-3)); lat=np.arcsin(np.clip((y-cy)/1.06/R0,-1,1)); f=15
    A=(lon*np.cos(lat)**.6+lat)*f/np.pi*1.35; B=(lon*np.cos(lat)**.6-lat)*f/np.pi*1.35; g=np.minimum(np.abs(A-np.round(A)),np.abs(B-np.round(B)))
    lum=np.where(head,np.where(g<.17,lum*1.12+.12,lum*.42-.12),lum)
    bandm=head&(np.abs(y-cy-20)<24); lum=np.where(bandm,lit(x/R0,0*x,nz,a=.1,d=1.05,s=.5),lum); 
    for q in (cy-6,cy+46,410,470,520): lum-=.95*np.exp(-((y-q)/3.6)**2)
    lum=np.where((y>520),lum*.80-.05+.55*np.exp(-((u+.42)/.07)**2),lum)
    sw=((np.abs(x+8)<21)&(np.abs(y-690)<52)); lum=np.where(sw,1,lum); lum=np.where((np.abs(x+8)<13)&(np.abs(y-672)<24),0,lum); lum=np.where((np.abs(x+8)<27)&(np.abs(y-690)<58)&~sw,0,lum)
    H=1500; pad=520; a=28
    L=rotate(np.pad(np.where(mask,lum,1),((0,0),(pad,pad)),constant_values=1),a,reshape=False,order=1,cval=1); M=rotate(np.pad(mask,((0,0),(pad,pad))).astype(float),a,reshape=False,order=1)>.5
    print(L.shape,np.argwhere(M).min(0),np.argwhere(M).max(0)); L,M=L[:,100:1500],M[:,100:1500]
    out(L,M,1400,1500,8,20,'#2337c8','#ffffff','mic',.7,er=3)

@njit(parallel=True)
def kn(m,P):
    lum=np.zeros((m,m)); mask=np.zeros((m,m)); n=P.shape[0]; L=(-.5015,.6219,.6018); rad=.62
    def D(x,y,z):
        b=1e9
        for i in range(n):
            d=(x-P[i,0])**2+(y-P[i,1])**2+(z-P[i,2])**2
            if d<b: b=d
        return np.sqrt(b)-rad
    for j in prange(m):
        for i in range(m):
            x=(i/m-.5)*8.; y=-(j/m-.5)*8.; z=2.2; hit=False
            for _ in range(70):
                d=D(x,y,z)
                if d<.006: hit=True; break
                z-=d
                if z<-2.2: break
            if hit:
                e=.02; a=D(x+e,y,z)-D(x-e,y,z); b=D(x,y+e,z)-D(x,y-e,z); c=D(x,y,z+e)-D(x,y,z-e); q=np.sqrt(a*a+b*b+c*c); a/=q;b/=q;c/=q
                l=max(0.,a*L[0]+b*L[1]+c*L[2]); sh=1.; t=.12
                for _ in range(26):
                    d=D(x+L[0]*t,y+L[1]*t,z+L[2]*t); sh=min(sh,max(0.,7*d/t)); t+=max(d,.05)
                    if t>5 or sh<.01: break
                s=max(0.,(a*L[0]+b*L[1]+c*(L[2]+1))/1.79)**34
                lum[j,i]=.05+(.92*l+.55*s)*(.12+.88*sh)-.35*(1-c)**4; mask[j,i]=1
    return lum,mask
def knot():
    t=np.linspace(0,2*np.pi,260,endpoint=False)+.0; P=np.c_[np.sin(t)+2*np.sin(2*t),np.cos(t)-2*np.cos(2*t),-1.05*np.sin(3*t)]
    a=.12; P=P@np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]); l,k=kn(720,P); out(l,k>0,1100,1100,8.6,22,'#2337c8','#ff9ccb','knot',.68)

def eye():
    w,h=1240,760; yy,xx=np.mgrid[0:h,0:w]*1.0; x=(xx-620); y=(yy-380); u=x/600
    top=-330*np.clip(1-np.abs(u)**2.1,0,1)**.85; bot=290*np.clip(1-np.abs(u)**2.0,0,1)**.95; mask=(y>top)&(y<bot)&(np.abs(u)<1)
    lum=1.0-.55*np.abs(u)**2.6-.0*y; lum-=.85*np.exp(-np.maximum(y-top,0)/46); lum-=.30*np.exp(-np.maximum(bot-y,0)/22)
    ix,iy,R=30,78,248; dx,dy=x-ix,y-iy; r=np.hypot(dx,dy)/R; th=np.arctan2(dy,dx); rng=np.random.default_rng(6); f=gaussian_filter(rng.standard_normal(1440),2.2,mode='wrap'); f/=f.std(); f2=gaussian_filter(rng.standard_normal(1440),5,mode='wrap'); f2/=f2.std()
    a=((th/(2*np.pi)+.5)*1440).astype(int)%1440; fib=f[a]; 
    I=.40+.20*fib+.55*np.exp(-((r-.56)/.10)**2)*(1+.4*f2[a])+.42*np.clip(dy/R,-1,1); I-=.95*smooth(.84,.99,r); I-=.7*np.exp(-np.maximum(y-top,0)/70)
    P=.40+.018*f2[a]; I=np.where(r<P,-.1,I); lum=np.where(r<1,I,lum); lum-=np.where(r>=1,.35*np.exp(-(r-1)/.05),0)
    hl=((np.hypot((dx+88)/62,(dy+96)/50)<1)|(np.hypot((dx-92)/24,(dy-100)/19)<1)); lum=np.where(hl,1.05,lum)
    for s,yy0,k in ((-1,60,.10),(-1,-10,-.05),(1,30,-.08),(1,110,.06)):
        for j,(o,le) in enumerate(((0,210),(14,120))):
            X=s*x; b=y-yy0-o*2-k*(540-X)-9*np.sin((540-X)/19+j*2); lum-=.75*np.exp(-(b/2.6)**2)*(X>540-le)*(X<560)
    out(lum,mask,w,h,7.6,22,'#2337c8','#ffffff','eye',.7)
def spine():
    for i,(w,h) in enumerate(((960,172),(1023,330),(900,196),(1000,352),(1023,190))):
        yy,xx=np.mgrid[0:h,0:w]*1.0; v=(yy/h)*2-1; lum=lit(0*v,v*.97,np.sqrt(np.clip(1-(v*.97)**2,0,1)),a=.55,d=.62,s=0); lum-=.75*smooth(.80,1.,v); g=noise(h,w,3,i); lum+=.05*g*(v>.1)
        lum-=.35*np.exp(-xx/9)+.6*np.exp(-(w-xx)/16)
        lum=np.where(lum>.93,1,lum); out(lum,np.ones((h,w),bool),w,h,7,20+i,'#17130f',None,f'spine-{i}',.9)
globals()[sys.argv[1]]()
