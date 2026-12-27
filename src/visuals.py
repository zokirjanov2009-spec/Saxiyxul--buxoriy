import math, random
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
W,H,FPS=1080,1920,30
GOLD=(226,188,104); CREAM=(246,242,230)
I=None; 
def font(pattern):
    p=subprocess.run(['fc-match','-f','%{family}|%{file}',pattern],capture_output=True,text=True,check=True).stdout.split('|')
    if pattern.split(':')[0].lower() not in p[0].lower(): raise SystemExit('Shrift topilmadi: '+pattern)
    return p[1]
def F(w,s): return ImageFont.truetype(font('Inter:style='+w),s)
def AR(s): return ImageFont.truetype(font("Amiri:style=Regular"),s)
R=random.Random(4)
def new(c=(0,0,0,0)): return Image.new('RGBA',(W,H),c)
def grad(a,b,c):
    y=np.linspace(0,1,H)[:,None]
    col=np.where(y<.55,np.array(a)+(np.array(b)-np.array(a))*(y/.55),np.array(b)+(np.array(c)-np.array(b))*((y-.55)/.45))
    return Image.fromarray(np.repeat(col[:,None,:],W,1).astype(np.uint8)).convert('RGBA')
yy,xx=np.mgrid[0:480,0:270]
def glow(cx,cy,r,col,a):
    d=((xx*4-cx)**2+(yy*4-cy)**2)/(r*r)
    al=Image.fromarray((np.exp(-d*2.5)*a).astype(np.uint8)).resize((W,H))
    im=new(col+(0,)); im.putalpha(al); return im
def zoom(im,s,dx=0,dy=0):
    w,h=W/s,H/s; x=(W-w)/2+dx; y=(H-h)/2+dy
    return im.transform((W,H),Image.AFFINE,(1/s,0,x,0,1/s,y),Image.BILINEAR)
def fade(im,k):
    if k>=1: return im
    im=im.copy(); im.putalpha(im.getchannel('A').point(lambda v:int(v*max(k,0)))); return im
def ease(x): x=min(max(x,0),1); return 1-(1-x)**3
def star8(d,cx,cy,r,col,w=2,rot=0):
    pts=[(cx+(r if i%2==0 else r*.76)*math.cos(math.radians(rot+i*22.5)),cy+(r if i%2==0 else r*.76)*math.sin(math.radians(rot+i*22.5))) for i in range(16)]
    d.line(pts+pts[:2],fill=col,width=w,joint='curve')
def rosette(cx,cy,r,rot,a):
    im=new(); d=ImageDraw.Draw(im)
    for k,m in enumerate((1,.78,.56,.34)): star8(d,cx,cy,r*m,GOLD+(int(a*(1-k*.12)),),3,rot*(1 if k%2==0 else -1.6))
    for i in range(16):
        g=math.radians(rot+i*22.5); d.line((cx+r*.34*math.cos(g),cy+r*.34*math.sin(g),cx+r*math.cos(g),cy+r*math.sin(g)),fill=GOLD+(a//3,),width=1)
    d.ellipse((cx-r*1.08,cy-r*1.08,cx+r*1.08,cy+r*1.08),outline=GOLD+(a//2,),width=2)
    return im
def mosque(col,rim,base,sc=1.0):
    im=new(); d=ImageDraw.Draw(im); c=540
    X=lambda v:c+v*sc; Y=lambda v:base-v*sc
    def dome(x,y,r):
        pts=[]
        for i in range(61):
            t=math.pi*i/60
            pts.append((X(x-r*math.cos(t)),Y(y+r*math.sin(t)*1.05+(r*.28*max(0,1-abs(i-30)/9)))))
        d.polygon(pts,fill=col); d.line(pts,fill=rim,width=3)
        d.line((X(x),Y(y+r*1.33),X(x),Y(y+r*1.33+45)),fill=rim,width=4)
    d.rectangle((X(-380),Y(170),X(380),H),fill=col)
    dome(0,170,190); dome(-260,170,100); dome(260,170,100)
    for x in (-450,450):
        d.rectangle((X(x-24),Y(520),X(x+24),H),fill=col)
        d.rectangle((X(x-38),Y(390),X(x+38),Y(366)),fill=col,outline=rim)
        d.polygon([(X(x-32),Y(520)),(X(x),Y(640)),(X(x+32),Y(520))],fill=col,outline=rim)
    for x in range(-330,331,110):
        d.rounded_rectangle((X(x-22),Y(105),X(x+22),Y(15)),int(22*sc),fill=(255,205,110,235))
    return im
# assets
sky=grad((1,12,14),(6,58,44),(1,10,7))
stars=[(R.uniform(0,W),R.uniform(0,1100),R.uniform(1,3.2),R.uniform(0,6.3)) for _ in range(130)]
dust=[(R.uniform(0,W),R.uniform(0,H),R.uniform(1.5,4.5),R.uniform(18,60),R.uniform(0,6.3)) for _ in range(75)]
MB=mosque((3,34,26,255),(150,128,72,255),1650,.9)
MF=mosque((1,17,13,255),GOLD+(255,),1860,1.12)
moon=new(); d=ImageDraw.Draw(moon); d.ellipse((760,230,900,370),fill=(250,224,160,255)); m=moon.getchannel('A'); d2=ImageDraw.Draw(m); d2.ellipse((722,205,862,345),fill=0); moon.putalpha(m)
g_moon=glow(830,300,300,(240,200,120),90); g_mid=glow(540,900,700,(40,150,105),110)
g_book=glow(540,1340,520,(255,210,120),150); g_gold=glow(540,1500,560,(230,180,80),110)
def rays(t):
    im=Image.new('L',(270,480),0); d=ImageDraw.Draw(im)
    for i in range(7):
        a=math.radians(-90+(i-3)*17+5*math.sin(t*.7+i))
        d.polygon([(135,345),(135+420*math.cos(a-.045),345+420*math.sin(a-.045)),(135+420*math.cos(a+.045),345+420*math.sin(a+.045))],fill=42)
    r=new((255,214,130,0)); r.putalpha(im.filter(ImageFilter.GaussianBlur(5)).resize((W,H))); return r
def book(t):
    im=new(); d=ImageDraw.Draw(im); cx,y=540,1450
    def page(tipx,lift,fill):
        top=[(cx+tipx*i/20,y-200-lift*math.sin(math.pi*i/20)-55*math.sin(math.pi*min(1,i/14))) for i in range(21)]
        bot=[(px,py+270) for px,py in top]
        d.polygon(top+bot[::-1],fill=fill); d.line(top+bot[::-1]+top[:1],fill=GOLD+(255,),width=3)
    d.polygon([(95,1330),(540,1420),(985,1330),(985,1600),(540,1700),(95,1600)],fill=(9,70,50,255),outline=GOLD+(255,))
    for s in (-1,1):
        page(s*410,0,(233,224,196,255))
        for k in range(7):
            if t<.01 and s<0: pass
            pts=[(cx+s*(45+i*30),y-160+k*30-55*math.sin(math.pi*min(1,(45+i*30)/290))) for i in range(12)]
            d.line(pts,fill=(120,100,60,170),width=5)
    p=ease((t-.25)/1.5); a=math.pi*p
    if 0<p<1: page(410*math.cos(a),190*math.sin(a),(248,240,214,255))
    d.line((cx,y-200,cx,y+70),fill=(140,110,50,255),width=5)
    return im
def dunes(t,p):
    im=new(); d=ImageDraw.Draw(im)
    for k,(base,col) in enumerate(((1480,(14,72,48,255)),(1590,(8,50,34,255)),(1710,(3,30,21,255)))):
        pts=[(x,base+60*math.sin(x/190+k*2.1+t*.05*(k+1))) for x in range(0,W+21,20)]
        d.polygon(pts+[(W,H),(0,H)],fill=col); d.line(pts,fill=GOLD+(110,),width=2)
    for i in range(int(p*16)):
        x=150+i*52+(14 if i%2 else -6); yy_=1840-i*19
        d.ellipse((x,yy_,x+20-i*.6,yy_+30-i),fill=GOLD+(210,))
    return im
def paths(p):
    im=new(); d=ImageDraw.Draw(im)
    def bez(a,b,c,n): return [tuple((1-u)**2*a[j]+2*(1-u)*u*b[j]+u*u*c[j] for j in (0,1)) for u in (i/60*n for i in range(61))]
    trunk=bez((540,1900),(540,1700),(540,1560),min(1,p*2.5))
    d.line(trunk,fill=CREAM+(220,),width=14)
    if p>.4:
        q=min(1,(p-.4)/.6)
        d.line(bez((540,1560),(540,1420),(230,1320),q),fill=(120,130,125,170),width=10)
        pts=bez((540,1560),(540,1400),(830,1250),q); d.line(pts,fill=GOLD+(255,),width=16)
        x,y=pts[-1]; star8(d,x,y,46,GOLD+(255,),4,p*60)
    return im
def wrap(d,text,font,mw,**kw):
    out=[];cur=''
    for w in text.split():
        t=(cur+' '+w).strip()
        if cur and d.textlength(t,font=font,**kw)>mw: out.append(cur);cur=w
        else: cur=t
    return out+[cur]
def text(y,s,font,col,lh,mw=900,**kw):
    im=new(); d=ImageDraw.Draw(im); sh=new(); ds=ImageDraw.Draw(sh)
    for l in wrap(d,s,font,mw,**kw):
        ds.text((540,y+4),l,font=font,fill=(0,0,0,230),anchor='ma',**kw)
        d.text((540,y),l,font=font,fill=col,anchor='ma',**kw); y+=lh
    sh=sh.filter(ImageFilter.GaussianBlur(9)); sh.alpha_composite(im); return sh
def put(im,layer,t,start,end,pop=True):
    if not start<=t<end: return
    k=min(1,(t-start)/.3 if start>0 else 1,(end-t)/.22 if end<20 else 1)
    l=layer
    if pop: l=zoom(layer,.93+.07*ease((t-start)/.45),0,0) if t-start<.45 else layer
    im.alpha_composite(fade(l,k))
