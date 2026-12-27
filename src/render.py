import math, subprocess, wave
import numpy as np
from visuals import *
def fit(y,s,mk,size,col,maxh,mw=900,**kw):
    d=ImageDraw.Draw(new())
    while size>30 and len(wrap(d,s,mk(size),mw,**kw))*size*1.6>maxh: size-=2
    return text(y,s,mk(size),col,int(size*1.6),mw,**kw)
def scene(kind,u,t):
    im=new()
    if kind=='hook':
        im.alpha_composite(g_moon); im.alpha_composite(moon); im.alpha_composite(zoom(MB,1+.09*u,0,60*u)); im.alpha_composite(zoom(MF,1.02+.2*ease(u),0,150*ease(u)-40))
    elif kind=='book':
        im.alpha_composite(rays(t)); im.alpha_composite(g_book); im.alpha_composite(zoom(book(u*2.5),1+.09*u,0,30*u))
    elif kind=='rosette':
        im.alpha_composite(zoom(rosette(540,1470,330+40*u,t*9,190),1+.05*u)); im.alpha_composite(rays(t))
    elif kind=='dunes':
        im.alpha_composite(g_gold); im.alpha_composite(zoom(dunes(t,min(1,u*1.15)),1+.08*u,30*u,40*u))
    elif kind=='paths':
        im.alpha_composite(g_gold); im.alpha_composite(zoom(paths(ease(u*1.1)),1+.05*u))
    else:
        im.alpha_composite(rosette(540,850,520,t*7,75)); im.alpha_composite(zoom(MF,1+.06*u,0,30))
    return im
def render(h,events,voice,dur,out,test=False,label=''):
    """events: [(start,end,scene_kind,[(role,text)])]"""
    rtl=dict(direction='rtl',language='ar')
    def layer(role,s):
        if role=='source':
            a,b=s.split('\n'); im=fit(1000,a,lambda z:F('SemiBold',z),50,GOLD,100); im.alpha_composite(fit(1090,b,lambda z:F('Medium',z),42,CREAM,100)); return im
        if role=='big': return fit(560,s,lambda z:F('ExtraBold',z),104,GOLD,480)
        if role=='body': return fit(520,s,lambda z:F('SemiBold',z),60,CREAM,460)
        if role=='ar': return fit(490,s,AR,76,CREAM,340,**rtl)
        if role=='uz': return fit(860,s,lambda z:F('SemiBold',z),56,CREAM,330,900)
        if role=='brand': return fit(1300,s,lambda z:F('ExtraBold',z),92,GOLD,200)
        return fit(1120,s,lambda z:F('SemiBold',z),48,GOLD,200)
    ev=[(a,b,k,[layer(*x) for x in texts],any(r=='ar' for r,_ in texts)) for a,b,k,texts in events]
    badge=new(); d=ImageDraw.Draw(badge)
    d.rounded_rectangle((300,170,780,300),65,fill=(2,28,20,215),outline=GOLD+(255,),width=3)
    d.text((540,213),'SAHIH AL-BUXORIY',font=F('SemiBold',30),fill=CREAM,anchor='mm')
    d.text((540,261),f"{h['number']}-HADIS",font=F('ExtraBold',44),fill=GOLD,anchor='mm')
    nar=text(345,'Roviy: '+h['narrator_uz'],F('Medium',38),CREAM,50,980)
    wav=out.with_suffix('.wav')
    with wave.open(str(wav),'wb') as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000);w.writeframes((np.clip(voice,-1,1)*32767).astype(np.int16).tobytes())
    af=[] if test else ['-af','loudnorm=I=-16:TP=-1.5']
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i',str(wav),*af,'-ar','48000','-ac','2',
        '-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t',f'{dur:.3f}','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
    for i in range(math.ceil(dur*30)):
        t=i/30; im=sky.copy(); im.alpha_composite(g_mid)
        cur=next((e for e in ev if e[0]<=t<e[1]),ev[-1]); a,b,k,layers,quiet=cur
        im.alpha_composite(scene(k,min(1,(t-a)/(b-a)),t))
        dr=ImageDraw.Draw(im,'RGBA')
        for x,y,r,v,ph in dust:
            yy_=(y-v*t)%H; xx_=x+22*math.sin(t*.8+ph)
            if quiet and 320<yy_<1150: continue
            dr.ellipse((xx_-r,yy_-r,xx_+r,yy_+r),fill=(245,205,120,110))
        im.alpha_composite(badge)
        if quiet: im.alpha_composite(nar)
        k_=1 if a==0 else min(1,(t-a)/.25)
        for l in layers: im.alpha_composite(fade(l,k_))
        if label: ImageDraw.Draw(im).text((540,1500),label,font=F('Bold',36),fill=(255,110,110),anchor='mm')
        p.stdin.write(im.convert('RGB').tobytes())
    p.stdin.close()
    if p.wait(): raise SystemExit('ffmpeg xatosi')
    wav.unlink()
