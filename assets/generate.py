# Rebuilds the SVGs: run `python assets/generate.py` from the repo root (needs Pillow, macOS fonts).
import sys, os
from PIL import Image, ImageDraw, ImageFont
P=7; C=120; R=41; W=C*P; H=R*P; S=16; T=13
TH={'dark':dict(ink='#e6edf3',dim='#7d8590',heat=['#fff6d6','#ffc53d','#ff6a2b','#d3216f','#5b21b6'],acc='#ff8a3d'),
    'light':dict(ink='#1f2328',dim='#656d76',heat=['#ffb300','#ff8a00','#f0441f','#c2186b','#5b21b6'],acc='#d9480f')}
def font(sz):
    for p,i in (('/System/Library/Fonts/Avenir Next.ttc',2),('/System/Library/Fonts/HelveticaNeue.ttc',1)):
        if os.path.exists(p): return ImageFont.truetype(p,sz,index=i)
def dots():
    f=font(int(23.5*S)); im=Image.new('L',(C*S,R*S),0); d=ImageDraw.Draw(im)
    b=d.textbbox((0,0),'gianluigi',font=f)
    ox=round((C*S-(b[2]-b[0]))/2/S)*S-b[0]; oy=round((R*S-(b[3]-b[1]))/2/S)*S-b[1]+S
    d.text((ox,oy),'gianluigi',font=f,fill=255)
    s=im.resize((C,R),Image.BOX); out=[]
    for y in range(R):
        for x in range(C):
            c=s.getpixel((x,y))/255
            if c>.14: out.append((x,y,3.15*c**.5))
    return out
D=dots()
x0=min(d[0] for d in D)*P-14; x1=max(d[0] for d in D)*P+P+14
y0=min(d[1] for d in D)*P-14; y1=max(d[1] for d in D)*P+P+14
FIN=(x0,y0,x1,y1)
# student guesses: box, label, start%
G=[((x0+98,y0+4,x0+240,y1-28),'horse 0.21',14),((x0+228,y0-12,x0+484,y1-20),'espresso 0.38',27),
   ((x0-28,y0-14,x1-62,y1+10),'person 0.74',40),(FIN,'gianluigi 0.98',53)]
END=92
def kf(name,pts): return '@keyframes %s{%s}'%(name,''.join('%s%%{%s}'%p for p in pts))
def hero(t,dbg=None):
    c=TH[t]; css=[]; body=[]
    for n,(ix,iy) in {'tl':(0,1),'tr':(2,1),'bl':(0,3),'br':(2,3)}.items():
        tr=lambda b:'transform:translate(%.0fpx,%.0fpx)'%(b[ix]-FIN[ix],b[iy]-FIN[iy])
        pts=[(0,tr(G[0][0]))]
        for i,(b,_,s) in enumerate(G):
            if i: pts.append((s-1,tr(G[i-1][0])))
            pts.append((s+4 if i else s,tr(b)))
        pts.append((END+4,tr(FIN))); pts.append((100,tr(G[0][0])))
        css.append(kf(n,pts)+'.%s{animation-name:%s;animation-timing-function:cubic-bezier(.7,0,.15,1)}'%(n,n))
    css.append(kf('vis',[(0,'opacity:0'),(13,'opacity:0'),(15,'opacity:1'),(END,'opacity:1'),(END+3,'opacity:0'),(100,'opacity:0')])+'.vis{animation-name:vis}')
    css.append(kf('tea',[(0,'opacity:0'),(6,'opacity:0'),(10,'opacity:.75'),(56,'opacity:.75'),(60,'opacity:0'),(100,'opacity:0')])+'.tea{animation-name:tea;opacity:0}')
    for i,(_,l,s) in enumerate(G):
        e=G[i+1][2]+1 if i<3 else END+4; s2=s+1 if i else s
        css.append(kf('l%d'%i,[(0,'opacity:0'),(s2,'opacity:0'),(s2+.01,'opacity:1'),(e,'opacity:1'),(e+.01,'opacity:0'),(100,'opacity:0')])+'.l%d{animation-name:l%d;opacity:%d}'%(i,i,i==3))
    css.append(kf('mv',[(0,'transform:translate(-190px,40px)'),(4,'transform:translate(-190px,40px)'),(20,'transform:translate(%dpx,%dpx)'%(x0+165,y0+96)),(33,'transform:translate(%dpx,%dpx)'%(x0+360,y0+78)),(46,'transform:translate(%dpx,%dpx)'%(x0+500,y0+104)),(66,'transform:translate(1050px,120px)'),(100,'transform:translate(1050px,90px)')])+'.mv{animation-name:mv;animation-timing-function:cubic-bezier(.45,.05,.55,.95);transform:translate(-400px,0)}')
    css.append(kf('hot',[(0,'opacity:0'),(54,'opacity:0'),(59,'opacity:1'),(66,'opacity:1'),(88,'opacity:0'),(100,'opacity:0')])+'.hot{animation-name:hot;opacity:0}')
    h=c['heat']
    dd=''.join('<circle cx="%g" cy="%g" r="%.2g"/>'%(x*P+3.5,y*P+3.5,r) for x,y,r in D)
    L=16
    cor=[('tl',f'M{x0} {y0+L}V{y0}H{x0+L}'),('tr',f'M{x1-L} {y0}H{x1}V{y0+L}'),('bl',f'M{x0} {y1-L}V{y1}H{x0+L}'),('br',f'M{x1-L} {y1}H{x1}V{y1-L}')]
    body='<rect width="%d" height="%d" fill="url(#p)" opacity=".2" mask="url(#k)"/>'%(W,H)
    body+='<g mask="url(#f)"><circle class="a mv" r="150" fill="url(#h)" opacity=".8"/></g>'
    body+=f'<use href="#n" fill="{c["ink"]}"/>'
    body+=f'<g mask="url(#m)"><circle class="a mv" r="150" fill="url(#h)"/><rect class="a hot" x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="url(#g)"/></g>'
    body+=f'<g class="a tea"><rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="none" stroke="{c["dim"]}" stroke-dasharray="2 6"/><text x="{x1}" y="{y1+20}" text-anchor="end" fill="{c["dim"]}">teacher</text></g>'
    body+=f'<g class="a vis" fill="none" stroke="{c["acc"]}" stroke-width="2">'+''.join(f'<path class="a {n}" d="{p}"/>' for n,p in cor)+'</g>'
    body+=f'<g class="a vis"><g class="a tl" fill="{c["acc"]}">'+''.join(f'<text class="a l{i}" x="{x0}" y="{y0-9}">{l}</text>' for i,(_,l,_s) in enumerate(G))+'</g></g>'
    grad=lambda st:''.join('<stop offset="%g" stop-color="%s" stop-opacity="%g"/>'%s for s in st)
    defs=f'''<defs><pattern id="p" width="{P}" height="{P}" patternUnits="userSpaceOnUse"><circle cx="3.5" cy="3.5" r=".9" fill="{c['dim']}"/></pattern>
<pattern id="q" width="{P}" height="{P}" patternUnits="userSpaceOnUse"><circle cx="3.5" cy="3.5" r="1.1" fill="#fff"/></pattern>
<g id="n">{dd}</g><mask id="m" maskUnits="userSpaceOnUse" width="{W}" height="{H}"><use href="#n" fill="#fff"/></mask><mask id="f" maskUnits="userSpaceOnUse" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="url(#q)"/></mask><radialGradient id="e">{grad([(0,'#fff',1),(.55,'#fff',1),(1,'#fff',0)])}</radialGradient><mask id="k" maskUnits="userSpaceOnUse" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="url(#e)"/></mask>
<radialGradient id="h">{grad([(0,h[0],1),(.2,h[1],1),(.42,h[2],1),(.64,h[3],1),(.84,h[4],.85),(1,h[4],0)])}</radialGradient>
<linearGradient id="g">{grad([(0,h[4],1),(.22,h[3],1),(.45,h[2],1),(.72,h[1],1),(1,h[0],1)])}</linearGradient></defs>'''
    return wrap(W,H,css,defs+body,'gianluigi, seen by a thermal camera while a small detector learns to recognise him',T,dbg)
def wrap(w,h,css,body,title,dur,dbg):
    d=f'.a{{animation-play-state:paused!important;animation-delay:-{dbg*dur/100}s!important}}' if dbg is not None else ''
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{title}</title><style>text{{font:500 14px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}.a{{animation-duration:{dur}s;animation-iteration-count:infinite}}{"".join(css)}{d}@media(prefers-reduced-motion:reduce){{.a{{animation:none!important}}}}</style>{body}</svg>'
ST=[('Trento','AI Systems'),('Trondheim','NTNU'),('Montréal','ÉTS'),('Venice','Golden Goose')]
def route(t,dbg=None):
    c=TH[t]; h=c['heat']; X=[70,290,550,770]; Y=78; Q=[52,64,52]; css=[]; b=''
    hop=[(6,22),(30,48),(56,72)]
    for i in range(3):
        a,z=X[i],X[i+1]; m=(a+z)/2; d=f'M{a} {Y}Q{m} {Y-2*Q[i]} {z} {Y}'; s,e=hop[i]
        b+=f'<path d="{d}" fill="none" stroke="{c["dim"]}" stroke-opacity=".45" stroke-dasharray="1 6" stroke-linecap="round"/>'
        for j,(ln,w,col) in enumerate([(26,1.5,h[4]),(17,2,h[3]),(9,2.6,h[2]),(3,3.4,h[1])]):
            k=f'c{i}{j}'
            css.append(kf(k,[(0,f'stroke-dashoffset:{ln+2};opacity:0'),(s,f'stroke-dashoffset:{ln+2};opacity:0'),(s+.01,f'stroke-dashoffset:{ln};opacity:1'),(e,'stroke-dashoffset:-%d;opacity:1'%(100-ln)),(e+3,'stroke-dashoffset:-100;opacity:0'),(100,'stroke-dashoffset:-100;opacity:0')])+f'.{k}{{animation-name:{k};animation-timing-function:cubic-bezier(.5,0,.3,1);opacity:0}}')
            b+=f'<path class="a {k}" d="{d}" pathLength="100" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-dasharray="{ln} 300"/>'
    on=[(0,7),(21,31),(47,57),(71,96)]
    for i,(n,s) in enumerate(ST):
        o,f=on[i]; p=[(0,'opacity:%d'%(i==0))]
        if i: p+= [(o,'opacity:0'),(o+3,'opacity:1')]
        p+=[(f,'opacity:1'),(min(f+4,99.5),'opacity:0')]+([(96,'opacity:0')] if i==0 else [])+[(100,'opacity:%d'%(i==0))]
        css.append(kf(f's{i}',p)+f'.s{i}{{animation-name:s{i};opacity:{int(i==3)}}}')
        b+=f'<circle cx="{X[i]}" cy="{Y}" r="3" fill="{c["dim"]}"/><g class="a s{i}"><circle cx="{X[i]}" cy="{Y}" r="9" fill="{c["acc"]}" opacity=".22"/><circle cx="{X[i]}" cy="{Y}" r="4" fill="{c["acc"]}"/></g>'
        b+=f'<text x="{X[i]}" y="{Y+29}" text-anchor="middle" fill="{c["ink"]}">{n}</text><text x="{X[i]}" y="{Y+48}" text-anchor="middle" fill="{c["dim"]}" style="font-size:12px">{s}</text>'
    return wrap(W,136,css,b,'Trento, Trondheim, Montréal, Venice',11,dbg)
if __name__=='__main__':
    os.makedirs('assets',exist_ok=True)
    for t in TH:
        open(f'assets/hero-{t}.svg','w').write(hero(t)); open(f'assets/route-{t}.svg','w').write(route(t))
