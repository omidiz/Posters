import json,os,sys
R='pages'; os.makedirs(R,exist_ok=True)
U=lambda n:'../'+n
K,Y,P,C,M,G,T,W='#17130f','#ffd23f','#ff9ccb','#2337c8','#9fe3c4','#0b6b42','#e8331a','#ffffff'
def img(n,x,y,w,h=None,extra='',alt=''):
    a=f'alt="{alt}"' if alt else 'alt="" aria-hidden="true"'
    return f'<img src="{U(n)}" {a} style="position: absolute; left: {x}px; top: {y}px; width: {w}px; height: {h or w}px; {extra}">'
def word(t,size,base,color,x=50,tag='span'):
    return f'<{tag} style="position: absolute; left: {x}px; top: {round(base-.741*size)}px; margin: 0; font-family: Modak, system-ui, sans-serif; font-weight: 400; font-size: {size}px; line-height: 1; white-space: nowrap; color: {color}">{t}</{tag}>'
def strip(date,color):
    return f'''<div style="position: absolute; left: 50px; top: 44px; width: 1023px; display: flex; justify-content: space-between; align-items: baseline; color: {color}">
<div style="font-family: Modak, system-ui, sans-serif; font-size: 40px; line-height: 1">Tallow Street Hall</div>
<div style="font-size: 32px; line-height: 1; font-weight: 700">{date}</div>
</div>'''
def info(name,l1,l2,price,color,y=1424,w=760):
    return f'''<div style="position: absolute; left: 50px; top: {y}px; width: {w}px; display: flex; flex-direction: column; gap: 5px; color: {color}">
<p style="margin: 0; font-size: 44px; line-height: 1.05; font-weight: 700">{name}</p>
<p style="margin: 0; font-size: 27px; line-height: 1.2; font-weight: 500">{l1}</p>
<p style="margin: 0; font-size: 27px; line-height: 1.2; font-weight: 500">{l2}</p>
</div>
<div style="position: absolute; right: 50px; top: {y+4}px; font-family: Modak, system-ui, sans-serif; font-size: 124px; line-height: 1; color: {color}">{price}</div>'''
def page(fn,title,bg,body):
    open(f'{R}/{fn}','w').write(f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Asap+Condensed:wght@500;700&amp;family=Modak&amp;display=swap">
<style>
body{{margin:0}}
</style>
</helmet>
<div style="position: relative; width: 1123px; height: 1587px; overflow: hidden; background: {bg}; font-family: 'Asap Condensed', 'Arial Narrow', sans-serif">
{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1123,"height":1587}}}}'>
class Component extends DCLogic {{
renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
''')
N='\n'
page('Main.dc.html','Wax, record fair poster',Y,N.join([
 word('Wax',521,494,T,tag='h1'), img('vinyl-ink.png',236,362,1040,alt='Halftone vinyl record'),
 f'<div style="position: absolute; left: 571px; top: 697px; width: 370px; height: 370px; border-radius: 50%; background: {P}"></div>',
 f'<div style="position: absolute; left: 571px; top: 757px; width: 370px; text-align: center; font-family: Modak, system-ui, sans-serif; font-size: 76px; line-height: 1; color: {K}">Bring</div>',
 f'<div style="position: absolute; left: 571px; top: 934px; width: 370px; text-align: center; font-family: Modak, system-ui, sans-serif; font-size: 76px; line-height: 1; color: {K}">a bag</div>',
 f'<div style="position: absolute; left: 734px; top: 860px; width: 44px; height: 44px; border-radius: 50%; background: {Y}"></div>',
 strip('Saturday 15 May',K), info('Record fair, 10 to 4','Forty crates and two listening decks.','Come early for soul, late for bargains.','$3',K)]))
def fish(n,y,x): return img(f'fish-{n}-base.png',x+5,y+4,1040,305)+N+img(f'fish-{n}-ink.png',x,y,1040,305,alt='Halftone sardine')
page('Sardine.dc.html','Sardine supper poster',M,N.join([
 word('Sardine',285,612,T), word('supper',317,1086,T),
 fish('a',104,42), fish('b',604,42), fish('a',1112,42),
 strip('Saturday 12 June',C), info('Sardine supper, 6 until gone','Grilled over charcoal in the yard, with bread,','lemon and one long table.','$18',C,1432)]))
page('LateShow.dc.html','Late show poster',C,N.join([
 word('Late',509,602,W,x=42), word('show',420,908,W),
 img('moon-base.png',-209,858,1540), img('moon-ink.png',-209,858,1540,alt='Halftone full moon rising'),
 strip('Sunday 18 July',W), info('Two films under a full moon','Outdoors, from dusk. Blankets lent at the door.','If it rains, we move into the hall.','$9',W,118)]))
import math
def calyx(cx,cy):
    out=[]
    for a,l,b,wd in [(196,300,30,64),(248,225,-22,56),(322,255,26,58),(12,315,-28,64),(60,290,30,62),(118,300,-32,64)]:
        t=math.radians(a); ux,uy=math.cos(t),math.sin(t)*.72; px,py=-uy,ux
        pt=lambda f,s:(cx+ux*l*f+px*s,cy+uy*l*f+py*s)
        c1,c2,tip=pt(.35,wd),pt(.72,wd*.55+b),pt(1,b*1.9); d1,d2=pt(.72,-wd*.25+b),pt(.35,-wd)
        s0,s1=pt(.0,26),pt(.0,-26); q=lambda p:f'{p[0]:.0f} {p[1]:.0f}'
        out.append(f'M{q(s0)}C{q(c1)} {q(c2)} {q(tip)}C{q(d1)} {q(d2)} {q(s1)}Z')
    return f'''<svg aria-hidden="true" width="1123" height="1587" viewBox="0 0 1123 1587" style="position: absolute; left: 0; top: 0"><g fill="{G}"><path d="{' '.join(out)}"></path><ellipse cx="{cx}" cy="{cy}" rx="52" ry="40"></ellipse><path d="M{cx-26} {cy+4}C{cx-24} {cy-70} {cx-8} {cy-120} {cx+34} {cy-176}L{cx+86} {cy-150}C{cx+44} {cy-104} {cx+30} {cy-60} {cx+28} {cy+4}Z"></path></g><ellipse cx="{cx+60}" cy="{cy-163}" rx="29" ry="17" transform="rotate(27 {cx+60} {cy-163})" fill="{M}"></ellipse></svg>'''
page('Ripe.dc.html','Ripe, tomato day poster',P,N.join([
 word('Ripe',503,1396,G,x=42), img('tomato-base.png',-66,6,1240), img('tomato-ink.png',-59,0,1240,alt='Halftone beef tomato'), calyx(561,347),
 strip('Saturday 21 August',K), info('Tomato day, 11 to 5','Bring one you grew, taste forty','you didn’t. Salt provided.','Free',K,1424,480)]))

import math,random
# 5 Sunny
E=(-10,18,1330)
page('Sunny.dc.html','Sunny, big breakfast poster',T,N.join([
 img('egg-base.png',E[0]+6,E[1]+5,E[2]),img('egg-ink.png',*E,alt='Halftone fried egg'),img('yolk-base.png',E[0]+6,E[1]+5,E[2]),img('yolk-ink.png',*E),
 word('Sunny',357,1322,K,tag='h1'),strip('Sunday 5 September',W),info('Big breakfast, 8 until noon','Eggs any way you like, toast without limit.','Sit next to someone new.','$7',W,1424)]))
# 6 Spiky
cx,cy=0,0; CX,CY,CS=398,152,.935; cw,ch=round(760*CS),round(1330*CS)
def star(x,y,r,a): 
    return ''.join(f'M{x-r*math.cos(a+i*math.pi/3):.1f} {y-r*math.sin(a+i*math.pi/3):.1f}L{x+r*math.cos(a+i*math.pi/3):.1f} {y+r*math.sin(a+i*math.pi/3):.1f}' for i in range(3))
d='';random.seed(4)
for k in range(-3,3):
    sx=380+132*math.sin(k*math.pi/8)
    for j in range(15):
        y=150+abs(k)*14+j*64+(32 if k%2 else 0)
        if y<1030: d+=star(cx+sx,cy+y,10,random.random())
for ax,y0,y1 in ((119,420,620),(646,250,480)):
    for k in (-1,0,1):
        for j in range(5):
            y=y0-22+abs(k)*8+j*56+(28 if k else 0)
            if y<y1: d+=star(cx+ax+66*math.sin(k*math.pi/5),cy+y,9,random.random())
def flower(x,y,s): 
    p=''.join(f'<ellipse cx="0" cy="-34" rx="17" ry="34" transform="rotate({a})"></ellipse>' for a in (-78,-40,0,40,78))
    return f'<g transform="translate({x} {y}) scale({s})"><g fill="{P}" stroke="{G}" stroke-width="3">{p}</g><circle cx="0" cy="-6" r="13" fill="{Y}"></circle></g>'
svg=f'<svg aria-hidden="true" width="1123" height="1587" viewBox="0 0 1123 1587" style="position: absolute; left: 0; top: 0"><g transform="translate({CX} {CY}) scale({CS})"><path d="{d}" stroke="{W}" stroke-width="3" stroke-linecap="round" fill="none"></path>{flower(cx+380,cy+52,1.25)}{flower(cx+119,cy+360,.8)}{flower(cx+646,cy+190,.8)}</g></svg>'
fs=488
page('Spiky.dc.html','Spiky, cactus swap poster',G,N.join([
 f'<h1 style="position: absolute; left: {round(50+.734*fs-.741*fs)}px; top: 1392px; margin: 0; transform: rotate(-90deg); transform-origin: 0 0; font-family: Modak, system-ui, sans-serif; font-weight: 400; font-size: {fs}px; line-height: 1; white-space: nowrap; color: {P}">Spiky</h1>',
 img('cactus-base.png',CX,CY,cw,ch),img('cactus-ink.png',CX,CY,cw,ch,alt='Halftone cactus in a pot'),svg,img('pot-base.png',CX+5,CY+4,cw,ch),img('pot-ink.png',CX,CY,cw,ch),
 strip('Saturday 25 September',W),info('Cactus swap, 11 to 3','Bring a cutting, leave with another.','Gloves and newspaper at the table.','Free',W,1424)]))
# 7 Your move
q=1123/4; rows=[(108,281,'Your'),(389,370,None),(759,281,'move'),(1040,370,None)]; o=[]
for r,(y,h,t) in enumerate(rows):
    for c in range(4):
        dark=(r+c)%2==0; bg=C if dark else W; x=c*q
        if t: inner=f'<span style="position: absolute; left: 0; top: {round(224-.741*305)}px; width: 100%; text-align: center; font-family: Modak, system-ui, sans-serif; font-size: 305px; line-height: 1; color: {W if dark else C}">{t[c]}</span>'
        else:
            n='red' if (r,c)==(3,2) else 'blue'; inner=''
            inner=(img(f'pawn-{n}-base.png',3,2,280,370) if n=='red' else (img(f'pawn-{n}-base.png',0,0,280,370) if dark else ''))+img(f'pawn-{n}-ink.png',0,0,280,370,alt='' if n=='blue' else 'One red pawn among blue pawns')
        o.append(f'<div style="position: absolute; left: {x:g}px; top: {y}px; width: {q+.5:g}px; height: {h}px; background: {bg}">{inner}</div>')
page('YourMove.dc.html','Your move, chess night poster',W,N.join(o+[strip('Thursday 14 October',C),info('Chess night, 7 to 10','Twelve boards, all levels, no clocks.','Beginners get the comfy chairs.','$2',C,1432)]))
# 8 Dance till ten
bx,by=561,480; rays=''
for i in range(18):
    a=math.radians(i*20+4); b=a+math.radians(10); L=2000
    rays+=f'M{bx} {by}L{bx+L*math.cos(a):.0f} {by+L*math.sin(a):.0f}L{bx+L*math.cos(b):.0f} {by+L*math.sin(b):.0f}Z'
def spark(x,y,s): return f'M{x} {y-s}Q{x+s*.1:.1f} {y-s*.1:.1f} {x+s} {y}Q{x+s*.1:.1f} {y+s*.1:.1f} {x} {y+s}Q{x-s*.1:.1f} {y+s*.1:.1f} {x-s} {y}Q{x-s*.1:.1f} {y-s*.1:.1f} {x} {y-s}Z'
sv=lambda b:f'<svg aria-hidden="true" width="1123" height="1587" viewBox="0 0 1123 1587" style="position: absolute; left: 0; top: 0">{b}</svg>'
page('Dance.dc.html','Dance till ten, early disco poster',P,N.join([
 sv(f'<path d="{rays}" fill="{T}"></path><rect x="0" y="1402" width="1123" height="185" fill="{P}"></rect><rect x="555" y="0" width="12" height="120" fill="{K}"></rect>'),
 img('ball-base.png',bx-400+6,by-400+5,800),img('ball-ink.png',bx-400,by-400,800,alt='Halftone mirror ball'),sv(f'<path d="{spark(352,262,92)} {spark(842,338,60)} {spark(268,560,46)}" fill="{Y}"></path>'),
 word('Dance',365,1098,K,x=52,tag='h1'),word('till ten',326,1366,K),strip('Saturday 13 November',K),info('Early disco, 6 to 10','All ages, loud at seven, slow at half past nine.','Home in time for a proper sleep.','$5',K,1424)]))

rot=lambda s,deg,extra='':s.replace('style="',f'style="transform: rotate({deg}deg); {extra}',1)
MOD="font-family: Modak, system-ui, sans-serif; font-weight: 400; line-height: 1; white-space: nowrap"
# 9 Loud
cx0,cy0=561,592; ring=''.join(f'<circle cx="{cx0}" cy="{cy0}" r="{r}" fill="none" stroke="{T}" stroke-width="38"></circle>' for r in range(560,1200,86))
page('Loud.dc.html','Loud, gig poster',K,N.join([
 sv(f'<clipPath id="c"><rect width="1123" height="1406"></rect></clipPath><g clip-path="url(#c)">{ring}</g>'),
 img('speaker-base.png',cx0-504,cy0-506,1020),img('speaker-ink.png',cx0-510,cy0-510,1020,alt='Halftone loudspeaker'),
 word('Loud',461,1392,Y,x=50,tag='h1'),strip('Friday 19 November',W),info('Three bands, doors at 8','Loud guitars, louder drums, free earplugs.','Standing room, over 16s.','$12',W,1430)]))
# 10 Low notes
c=lambda n,d,o:rot(img(f'cello-{n}.png',436+d,-388+d,744,1800,alt=o),-9,'clip-path: inset(0 0 5.2% 0); ')
page('LowNotes.dc.html','Low notes, cello concert poster',M,N.join([
 c('base',5,''),c('ink',0,'Halftone cello'),
 word('Low',300,1098,C,x=46,tag='h1'),word('notes',392,1384,C,x=44),
 strip('Sunday 28 November',C),info('Four cellos, one evening, 7.30','Bach, a tango and two new pieces, played','in the round. Cushions on the floor.','$16',C,1424)]))
# 11 Macbeth
page('Macbeth.dc.html','Macbeth, theatre poster',T,N.join([
 word('Mac',570,1036,W,tag='h1'),word('beth',488,1392,W),
 rot(img('crown-base.png',132,104,840,665),13),rot(img('crown-ink.png',126,99,840,665,alt='Halftone crown, tilted'),13),
 strip('2 to 11 December',W),info('Shakespeare in ninety minutes','Curtain at 7.30, Sunday matinee at 2.','No interval, no mercy.','$14',W,1430)]))
# 12 Ha ha
page('HaHa.dc.html','Ha ha, comedy night poster',P,N.join([
 f'<h1 style="position: absolute; left: 0; top: 0; margin: 0; {MOD}; font-size: 430px; color: {C}"><span style="position: absolute; left: 48px; top: 240px; transform: rotate(-9deg)">Ha</span><span style="position: absolute; left: 568px; top: 240px; transform: rotate(9deg)">Ha</span></h1>',
 img('banana-base.png',47,653,1040,640),img('banana-ink.png',42,648,1040,640,alt='Halftone banana, curved like a smile'),
 strip('Friday 14 January',C),info('Comedy night, 8 to 10.30','Six stand-ups, ten minutes each, one gong.','The front row is braver than the acts.','$8',C,1430)]))
# 13 Plain talk
def day(d,items): 
    rows=''.join(f'<li style="display: flex; gap: 16px"><span style="flex: 0 0 62px; font-weight: 700">{t}</span><span>{x}</span></li>' for t,x in items)
    return f'<div><h2 style="margin: 0 0 4px; font-size: 32px; line-height: 1.15; font-weight: 700; color: {Y}">{d}</h2><ul style="margin: 0; padding: 0; list-style: none; font-size: 27px; line-height: 1.3; font-weight: 500">{rows}</ul></div>'
page('PlainTalk.dc.html','Plain talk, conference poster',C,N.join([
 word('Plain',437,446,W,x=52,tag='h1'),word('talk',437,778,P),
 img('mic-base.png',388,664,1400,1500),img('mic-ink.png',385,660,1400,1500,alt='Halftone microphone'),
 strip('3 and 4 February',W),
 f'<div style="position: absolute; left: 50px; top: 852px; width: 520px; display: flex; flex-direction: column; gap: 24px; color: {W}"><p style="margin: 0; font-size: 44px; line-height: 1.08; font-weight: 700">A two-day conference<br>on saying it clearly</p>'+day('Thursday',[('9.30','Say it in one sentence'),('11.00','Cut the second half'),('2.00','Slides without bullets')])+day('Friday',[('9.30','Hard news, kindly told'),('11.00','Numbers people remember'),('2.00','Open microphone')])+f'</div>',
 f'<div style="position: absolute; left: 50px; top: 1418px; {MOD}; font-size: 124px; color: {Y}">$60</div>',
 f'<p style="position: absolute; left: 330px; top: 1446px; width: 330px; margin: 0; font-size: 27px; line-height: 1.2; font-weight: 500; color: {W}">Both days, with lunch.<br>Students pay half.</p>']))
# 14 Knotty
page('Knotty.dc.html','Knotty, maths and design conference poster',Y,N.join([
 word('Knotty',327,1318,C,x=52,tag='h1'),img('knot-base.png',13,62,1100),img('knot-ink.png',8,56,1100,alt='Halftone trefoil knot'),
 strip('9 and 10 March',C),info('A conference on hard problems','Mathematicians, weavers and engineers compare notes.','Two days of talks, workshops and actual rope.','$75',C,1430,800)]))
# 15 Look
L0,Rr,ey=-38,1162,682
lash='';n=13
for i in range(n):
    f=(i+.5)/n; u=f*2-1; X=562+u*560; yt=ey+10-(330*max(0,1-abs(u)**2.1)**.85)-60*(1-u*u); a=-math.pi/2+u*.85; l=165-40*abs(u); w=22
    tx,ty=X+l*math.cos(a+u*.25),yt+l*math.sin(a+u*.25)
    lash+=f'M{X-w} {yt+26:.0f}Q{X-w*.4+l*.5*math.cos(a):.0f} {yt+l*.5*math.sin(a):.0f} {tx:.0f} {ty:.0f}Q{X+w*1.6+l*.5*math.cos(a):.0f} {yt+l*.5*math.sin(a):.0f} {X+w} {yt+26:.0f}Z'
lid=f'M{L0-40} {ey+6}C160 {ey-250} 340 {ey-405} 562 {ey-405}S964 {ey-250} {Rr+40} {ey+6}C964 {ey-190} 800 {ey-330} 562 {ey-330}S160 {ey-190} {L0-40} {ey+6}Z'
page('Look.dc.html','Look, exhibition poster',W,N.join([
 sv(f'<path d="{lash}" fill="{C}"></path><path d="{lid}" fill="{P}"></path>'),
 img('eye-ink.png',-58,ey-380,1240,760,alt='Halftone eye looking down at the title'),
 word('Look',463,1398,T,x=44,tag='h1'),strip('1 to 30 April',C),info('Forty photographs of one street','Tuesday to Sunday, 10 to 6.','Late opening on Fridays, until 9.','Free',C,1430)]))
# 16 Book fair
bk=[];y=1404
SP=[(4,1023,190,M,50,'<span style="font-size: 92px; {m}">Forty small presses</span>'),(3,1000,352,Y,64,'<span style="font-size: 380px; {m}">fair</span>'),(2,900,196,P,150,'<span style="font-size: 92px; {m}">Swap a novel</span>'),(1,1023,330,T,38,'<span style="font-size: 362px; {m}; color: #ffffff">Book</span>'),(0,960,172,W,104,'<span style="font-size: 78px; {m}">Poems on the hour</span>')]
for i,w,h,col,x,t in SP:
    y-=h; bands=''.join(f'<div style="position: absolute; {s}: {o}px; top: 0; width: {ww}px; height: {h}px; background: {K}"></div>' for s in('left','right') for o,ww in ((34,14),(58,6)))
    size=int(t.split('font-size: ')[1].split('px')[0]); asc=.70; up=round((.741-asc/2-.5)*-size)-round(h*.035) 
    tag='h1' if i==1 else 'div'
    bk.append(f'<div style="position: absolute; left: {x}px; top: {y}px; width: {w}px; height: {h}px; background: {col}; overflow: hidden">{bands}{img(f"spine-{i}-ink.png",0,0,w,h)}<div style="position: absolute; left: 0; top: {up}px; width: 100%; height: {h}px; display: flex; align-items: center; justify-content: center; color: {K}">{t.replace("{m}",MOD)}</div></div>')
page('BookFair.dc.html','Book fair poster',G,N.join(bk+[strip('Saturday 20 May',W),info('Spring book fair, 10 to 5','New, second-hand and handmade.','Bring a book you loved and trade it.','Free',W,1430)]))
