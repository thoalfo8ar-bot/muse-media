"""MUSE story-series part 5/5 (finale): 100% guarantee + after-sales + app CTA. usage: python3 story5.py out.mp4 [frame_times...]"""
import sys, math, subprocess
from PIL import Image, ImageDraw, ImageFilter
import muse as M
W,H,FPS=1080,1920,30
PL=(112,40,73); WHITE=(255,255,255); PINK=(243,198,216)
VO='out/story/p5_vo.mp3'; DUR=20.5
def make_bg():
    bg=Image.new('RGB',(W,H)); d=ImageDraw.Draw(bg)
    for y in range(H):
        t=y/H; c=tuple(int(a+(b-a)*t) for a,b in zip((138,58,94),(52,14,32)))
        d.line([(0,y),(W,y)],fill=c)
    glow=Image.new('L',(W,H),0); ImageDraw.Draw(glow).ellipse((140,520,940,1320),fill=90)
    glow=glow.filter(ImageFilter.GaussianBlur(160))
    bg=Image.composite(Image.new('RGB',(W,H),(190,110,150)),bg,glow)
    return bg.convert('RGBA')
BG=make_bg()
import random
random.seed(5); DOTS=[(random.uniform(0,W),random.uniform(0,H),random.uniform(2,5),random.uniform(.2,.6),random.uniform(8,30)) for _ in range(45)]
def txt(s,size,color=WHITE,w=800,maxw=940): return M.ttext(s,size,color,w,maxw=maxw)
_cache={}
def fade(img,a,key):
    a=max(0,min(1,a)); q=round(a*24)
    if q==0: return None
    if q==24: return img
    k=(key,q)
    if k not in _cache:
        im=img.copy(); al=im.getchannel('A').point(lambda v:int(v*q/24)); im.putalpha(al); _cache[k]=im
    return _cache[k]
def put(c,img,cx,cy,a=1,key=None):
    im=fade(img,a,key or id(img))
    if im is not None: c.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
ease=lambda x:1-(1-max(0,min(1,x)))**3
def win(t,a,b,fi=.35,fo=.35):
    if t<a or t>b: return 0
    return min(1,(t-a)/fi if fi else 1,(b-t)/fo if fo else 1)
def pill(s,size=56):
    t=txt(s,size,PL,800); pad=48
    im=Image.new('RGBA',(t.width+pad*2+70,t.height+44),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,im.width-1,im.height-1),im.height//2,fill=(255,255,255,245))
    cx=im.width-pad-22; cy=im.height//2
    d.ellipse((cx-22,cy-22,cx+22,cy+22),fill=PL); d.line([(cx-10,cy+1),(cx-3,cy+9),(cx+11,cy-8)],fill=WHITE,width=6,joint='curve')
    im.alpha_composite(t,(pad,(im.height-t.height)//2)); return im
def shield(sz=360):
    im=Image.new('RGBA',(sz,sz),(0,0,0,0)); d=ImageDraw.Draw(im); w=sz; h=sz
    pts=[(w*0.5,h*0.05),(w*0.9,h*0.2),(w*0.9,h*0.55),(w*0.5,h*0.95),(w*0.1,h*0.55),(w*0.1,h*0.2)]
    d.polygon(pts,fill=(255,255,255,255))
    cx,cy=w*0.5,h*0.46; r=w*0.17
    d.line([(cx-r,cy),(cx-r*0.2,cy+r*0.8),(cx+r,cy-r*0.7)],fill=PL,width=int(sz*0.06),joint='curve')
    return im
SHIELD=shield(360)
LOGO=Image.open('assets/muse.png').convert('RGBA'); LOGO=LOGO.resize((640,int(LOGO.height*640/LOGO.width)),Image.LANCZOS)
def heart(sz,col=WHITE):
    im=Image.new('RGBA',(sz,sz),(0,0,0,0)); d=ImageDraw.Draw(im); r=sz//4
    d.ellipse((0,0,2*r,2*r),fill=col); d.ellipse((2*r,0,4*r,2*r),fill=col); d.polygon([(4,r+8),(sz-4,r+8),(sz//2,sz-6)],fill=col)
    return im
HEART=heart(300,PINK)
TAG=pill('قصة ميوز · الجزء ٥ من ٥',40)
T={'a0':txt('الجزء الخامس',70,PINK,700),'a1':txt('والأخير',150,WHITE,800),
   'b1':txt('كل منتج من ميوز',96,WHITE,800),'b2':txt(['أصلي ومضمون','١٠٠٪'],120,WHITE,800),
   'c1':txt('خدمة ما بعد البيع',104,WHITE,800),'c2':txt('دائماً وياج',96,PINK,800),
   'd1':txt(['ثقتج أغلى','من أي بيعة'],104,WHITE,800),
   'e1':txt('حمّلي تطبيق ميوز',80,WHITE,800)}
APP=pill('musestore.beauty/app',48)
CAPS=[(0,3.3,'قصة ميوز، الجزء الخامس والأخير'),(3.36,9.36,'من أول يوم: كل منتج من ميوز أصلي ومضمون ١٠٠٪'),
      (9.4,14.16,'وإذا صار أي شي بطلبج، خدمة ما بعد البيع دائماً وياج'),(14.2,16.64,'لأن ثقتج أغلى من أي بيعة'),
      (16.72,20.3,'حمّلي تطبيق ميوز وخلّي عنايتج بإيدين تثق بيها')]
CAPIM=[(a,b,txt(s,44,WHITE,700,maxw=900)) for a,b,s in CAPS]
def frame(t):
    c=BG.copy(); d=ImageDraw.Draw(c)
    for x,y,r,a,sp in DOTS:
        yy=(y-t*sp)%H; al=int(255*a*(.6+.4*math.sin(t*1.3+x)))
        d.ellipse((x-r,yy-r,x+r,yy+r),fill=(255,220,235,al))
    put(c,TAG,W/2,150,ease(t/0.6))
    a=win(t,0,3.3,.3,.35)
    if a:
        put(c,T['a0'],W/2,760,a*ease(t/.5)); k=ease((t-.4)/.6)
        put(c,T['a1'],W/2,960+40*(1-k),a*k)
    a=win(t,3.36,9.37)
    if a:
        k=ease((t-3.5)/.5); put(c,SHIELD,W/2,620,a*k,key=('sh',round(k,2)))
        put(c,T['b1'],W/2,980,a*ease((t-4.0)/.5))
        a2=ease((t-5.3)/.5)
        if a2: put(c,T['b2'],W/2,1200,a*a2)
    a=win(t,9.4,14.17)
    if a:
        put(c,T['c1'],W/2,760,a*ease((t-9.5)/.5))
        k=ease((t-11.6)/.5)
        if k: put(c,T['c2'],W/2,1000,a*k)
    a=win(t,14.2,16.66)
    if a:
        put(c,T['d1'],W/2,760,a*ease((t-14.3)/.5))
        k=ease((t-15.0)/.5); hs=max(1,int(300*(.6+.4*k)))
        put(c,HEART.resize((hs,hs),Image.LANCZOS),W/2,1100,a*k,key=('h',hs))
    a=win(t,16.72,DUR,.4,.01)
    if a:
        k=ease((t-16.8)/.5); put(c,LOGO,W/2,820,a*k)
        put(c,T['e1'],W/2,1080,a*ease((t-17.2)/.5))
        put(c,APP,W/2,1240,a*ease((t-17.6)/.5))
    for s0,s1,im in CAPIM:
        al=win(t,s0,s1,.15,.15)
        if al:
            bx=Image.new('RGBA',(im.width+60,im.height+30),(30,8,20,150)); put(c,bx,W/2,1700,al,key=('bx',s0)); put(c,im,W/2,1700,al)
    return c.convert('RGB')
if __name__=='__main__':
    out=sys.argv[1]
    if len(sys.argv)>2:
        for ts in sys.argv[2:]: frame(float(ts)).save(f'out/story/f5_{ts}.jpg',quality=85)
        sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',VO,'-af','apad','-t',str(DUR),'-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-ar','44100',out],stdin=subprocess.PIPE)
    for i in range(int(DUR*FPS)): p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close(); p.wait(); print('ok',out)
