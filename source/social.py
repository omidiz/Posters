exec(open('posters.py').read())
F={'Post':dict(H=1350,s=44,a=112,b=1172,i=1196),'Story':dict(H=1920,s=226,a=300,b=1490,i=1516)}
def page2(fn,title,bg,H,body):
    page(fn,title,bg,body); p=f'{R}/{fn}'; t=open(p).read()
    t=t.replace('width: 1123px; height: 1587px; overflow',f'width: 1080px; height: {H}px; overflow').replace('"width":1123,"height":1587','"width":1080,"height":%d'%H); open(p,'w').write(t)
def st(f,date,color,stack=False):
    d='flex-direction: column; gap: 6px' if stack else 'justify-content: space-between; align-items: baseline'
    return f'''<div style="position: absolute; left: 48px; top: {f['s']}px; width: 984px; display: flex; {d}; color: {color}">
<div style="{MOD}; font-size: 48px">Tallow Street Hall</div>
<div style="font-size: 42px; line-height: 1; font-weight: 700">{date}</div>
</div>'''
def nf(f,name,line,price,color,w=720):
    return f'''<div style="position: absolute; left: 48px; top: {f['i']}px; width: {w}px; display: flex; flex-direction: column; gap: 6px; color: {color}">
<p style="margin: 0; font-size: 54px; line-height: 1.05; font-weight: 700">{name}</p>
<p style="margin: 0; font-size: 39px; line-height: 1.2; font-weight: 500">{line}</p>
</div>
<div style="position: absolute; right: 48px; top: {f['i']-4}px; {MOD}; font-size: 128px; color: {color}">{price}</div>'''
def grp(x,y,s,h): return f'<div style="position: absolute; left: {x:g}px; top: {y:g}px; width: 1123px; height: 1587px; transform: scale({s:g}); transform-origin: 0 0">{h}</div>'
def svg2(H,b): return f'<svg aria-hidden="true" width="1080" height="{H}" viewBox="0 0 1080 {H}" style="position: absolute; left: 0; top: 0">{b}</svg>'
for k,f in F.items():
    H,a,b=f['H'],f['a'],f['b']; post=k=='Post'
    # Loud
    base=b-8; top=base-311; d=round(top+34-a); cy=a+d//2; r0=round(d/2+44)
    rg=''.join(f'<circle cx="540" cy="{cy}" r="{r}" fill="none" stroke="{T}" stroke-width="38"></circle>' for r in range(r0,1500,86)); z=round(d/.98)
    page2(f'Loud{k}.dc.html',f'Loud, {k.lower()}',K,H,N.join([svg2(H,rg+f'<rect x="0" y="{b+6}" width="1080" height="{H-b}" fill="{K}"></rect>'),
      img('speaker-base.png',540-z//2+6,cy-z//2+4,z),img('speaker-ink.png',540-z//2,cy-z//2,z,alt='Halftone loudspeaker'),word('Loud',442,base,Y,x=50,tag='h1'),
      st(f,'Friday 19 November',W),nf(f,'Three bands, doors at 8','Free earplugs. Over 16s.','$12',W)]))
    # Low notes
    base=b-8; s=.96
    page2(f'LowNotes{k}.dc.html',f'Low notes, {k.lower()}',M,H,N.join([grp(0,base-1384*s,s,c('base',5,'')+c('ink',0,'Halftone cello')),
      word('Low',288,round(base-286*s),C,x=45,tag='h1'),word('notes',376,base,C,x=43),st(f,'Sunday 28 November',C,True),nf(f,'Four cellos, 7.30','Bach, a tango, two new pieces.','$16',C)]))
    # Macbeth
    if post:
        t=[word('Macbeth',256,b-8,W,x=48,tag='h1')]; cw=1000; cyy=a+26
    else:
        t=[word('Mac',548,b-8-342,W,x=48,tag='h1'),word('beth',470,b-8,W,x=48)]; cw=690; cyy=a+2
    ch=round(cw*665/840); cxx=(1080-cw)//2-(0 if post else 20)
    page2(f'Macbeth{k}.dc.html',f'Macbeth, {k.lower()}',T,H,N.join(t+[rot(img('crown-base.png',cxx+6,cyy+5,cw,ch),13),rot(img('crown-ink.png',cxx,cyy,cw,ch,alt='Halftone crown, tilted'),13),
      st(f,'2 to 11 December',W),nf(f,'Ninety minutes, from 7.30','No interval, no mercy.','$14',W)]))
    # Ha ha
    e=0 if post else 40
    page2(f'HaHa{k}.dc.html',f'Ha ha, {k.lower()}',P,H,N.join([
      f'<h1 style="position: absolute; left: 0; top: 0; margin: 0; {MOD}; font-size: 415px; color: {C}"><span style="position: absolute; left: 46px; top: {a+18+e}px; transform: rotate(-9deg)">Ha</span><span style="position: absolute; left: 545px; top: {a+18+e}px; transform: rotate(9deg)">Ha</span></h1>',
      img('banana-base.png',45,b-645-e//2+5,1000,615),img('banana-ink.png',40,b-645-e//2,1000,615,alt='Halftone banana, curved like a smile'),
      st(f,'Friday 14 January',C),nf(f,'Comedy night, 8 to 10.30','Six stand-ups, one gong.','$8',C)]))
    # Plain talk
    p1=a+318+(0 if post else 20); p2=p1+320; s=.96
    page2(f'PlainTalk{k}.dc.html',f'Plain talk, {k.lower()}',C,H,N.join([word('Plain',421,p1,W,x=50,tag='h1'),word('talk',421,p2,P,x=48),
      grp(0,p2-778*s,s,img('mic-base.png',388,664,1400,1500)+img('mic-ink.png',385,660,1400,1500,alt='Halftone microphone')),st(f,'3 and 4 February',W),
      f'<p style="position: absolute; left: 48px; top: {p2+(66 if post else 110)}px; width: 480px; margin: 0; font-size: 54px; line-height: 1.08; font-weight: 700; color: {W}">A two-day<br>conference on<br>saying it clearly</p>',
      f'<p style="position: absolute; left: 48px; top: {f["i"]-(52 if post else 60)}px; width: 480px; margin: 0; font-size: 39px; line-height: 1.2; font-weight: 500; color: {W}">Both days, with lunch</p>',
      f'<div style="position: absolute; left: 48px; top: {f["i"]-4}px; {MOD}; font-size: 128px; color: {Y}">$60</div>']))
    # Knotty
    base=b-62; z=round((base-211+14-a)/.80)
    page2(f'Knotty{k}.dc.html',f'Knotty, {k.lower()}',Y,H,N.join([word('Knotty',314,base,C,x=50,tag='h1'),img('knot-base.png',540-z//2+2,round(a-.14*z)+5,z),img('knot-ink.png',540-z//2-4,round(a-.14*z),z,alt='Halftone trefoil knot'),
      st(f,'9 and 10 March',C),nf(f,'A conference on hard problems','Two days of talks and actual rope.','$75',C)]))
    # Look
    s=.85 if post else .985; base=b-6
    page2(f'Look{k}.dc.html',f'Look, {k.lower()}',W,H,N.join([grp(540-562*s,a+4-(104*s),s,sv(f'<path d="{lash}" fill="{C}"></path><path d="{lid}" fill="{P}"></path>')+img('eye-ink.png',-58,ey-380,1240,760,alt='Halftone eye looking down at the title')),
      word('Look',444,base,T,x=43,tag='h1'),st(f,'1 to 30 April',C),nf(f,'Forty photographs, one street','Tuesday to Sunday, 10 to 6.','Free',C,700)]))
    # Book fair
    s=.96; items=bk[:4] if post else bk
    page2(f'BookFair{k}.dc.html',f'Book fair, {k.lower()}',G,H,N.join([grp(540-561.5*s,b-1404*s,s,N.join(items)),st(f,'Saturday 20 May',W),nf(f,'Spring book fair, 10 to 5','New, second-hand, handmade.','Free',W)]))
