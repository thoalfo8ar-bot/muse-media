#!/usr/bin/env python3
"""Fast-cut EDITORIAL 'viral' reel v2 (MUSE / Elham) — image-backed, heavy motion.
Reference style (kit/REEL_LESSONS.md): real imagery + big kinetic words, fast cuts, Ken Burns,
persistent hook caption, motion-graphic accents pulsing on the beat, upbeat beat music,
2-layer end CTA + QR. Safe zones per kit/SAFE_ZONES.md.

Card types (auto): 'statement' (no image) · 'product' (packshot on white -> cutout on brand bg)
· 'photo' (full-bleed lifestyle/AI scene + scrim). Force with card "type".

usage: python3 viral_reel.py spec.json out.mp4
"""
import sys, os, json, subprocess, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import muse as M

W, H, FPS = 1080, 1920, 30
TOP_DEAD, BOT_DEAD, SIDE = 270, 400, 90
HOOK_Y = 300
BOT_SAFE = H - BOT_DEAD

def palette(kit):
    if kit == 'elham':
        return dict(ink=(0,0,200), accent=(40,70,255), dark=(0,0,110), cream=(238,240,251),
                    link='ART-INSPIRATION.COM/APP', url='https://art-inspiration.com/app',
                    cta=('اطلب الآن','توصلك لباب محلك'))
    return dict(ink=M.PLUM, accent=M.ROSE, dark=M.PLUM_D, cream=(250,244,242),
                link='MUSESTORE.BEAUTY/APP', url='https://musestore.beauty/app',
                cta=('حمّلي تطبيق ميوز','كل الأصلي يوصلچ لباب البيت'))

# Daily design variants — the task picks variant = day-of-year % len so each day differs.
VARIANTS=[
 dict(name='stripes', motion='stripes', trans='flash', textpos='mid'),
 dict(name='rings',   motion='rings',   trans='zoom',  textpos='lower'),
 dict(name='bars',    motion='bars',    trans='slide', textpos='upper'),
 dict(name='blobs',   motion='blobs',   trans='wipe',  textpos='mid'),
 dict(name='grid',    motion='grid',    trans='flash', textpos='lower'),
 dict(name='wave',    motion='wave',    trans='zoom',  textpos='mid'),
]

def motion_layer(style, p, f, acol):
    """animated motion-graphic overlay for statement cards."""
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    if style=='stripes':
        off=int((p*2-1)*W)
        for k in range(-2,5):
            x0=off+k*240; d.polygon([(x0,0),(x0+120,0),(x0-H*0.4+120,H),(x0-H*0.4,H)],fill=acol+(20,))
    elif style=='bars':
        off=int((f*6)%180)
        for x in range(-180,W+180,180):
            d.rectangle((x+off,0,x+off+60,H),fill=acol+(16,))
    elif style=='rings':
        for k in range(5):
            r=int(((p+k*0.2)%1)*900); a=int(40*(1-((p+k*0.2)%1)))
            d.ellipse((W//2-r,H//2-r,W//2+r,H//2+r),outline=acol+(a,),width=8)
    elif style=='blobs':
        for k in range(4):
            cx=W*(0.2+0.2*k)+math.sin(f*0.04+k)*70; cy=H*(0.3+0.15*k)+math.cos(f*0.05+k)*70
            d.ellipse((cx-180,cy-180,cx+180,cy+180),fill=acol+(14,))
    elif style=='grid':
        off=int((f*3)%120)
        for x in range(-120,W+120,120): d.line((x+off,0,x+off,H),fill=acol+(14,),width=3)
        for y in range(-120,H+120,120): d.line((0,y+off,W,y+off),fill=acol+(14,),width=3)
    elif style=='wave':
        for x in range(0,W,14):
            yy=H*0.5+math.sin(x*0.012+f*0.18)*120; d.ellipse((x-4,yy-4,x+4,yy+4),fill=acol+(30,))
    return lay

def trans_frames(style,P,n):
    ac=P['accent']
    for f in range(n):
        im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); q=f/max(1,n-1)
        if style=='slide':
            x=int(q*W); d.rectangle((x-W,0,x,H),fill=ac+(255,))
        elif style=='wipe':
            r=int(q*H*1.2); d.ellipse((W//2-r,H//2-r,W//2+r,H//2+r),fill=ac+(255,))
        elif style=='zoom':
            r=int((1-q)*H*1.2); d.ellipse((W//2-r,H//2-r,W//2+r,H//2+r),fill=ac+(230,))
        else:  # flash
            im=Image.new('RGBA',(W,H),ac+(max(40,220-f*50),))
        yield im

ease = lambda t: 1-(1-max(0.,min(1.,t)))**3
def spring(t):
    t=max(0.,min(1.,t)); return 1-math.exp(-7*t)*math.cos(9*t)

def grad(top, bot):
    a=np.array(top,float); b=np.array(bot,float); r=np.linspace(0,1,H)[:,None]
    return np.repeat((a[None,:]*(1-r)+b[None,:]*r)[:,None,:],W,1).astype('uint8')

def cover(im, zoom=1.0, ox=0.0, oy=0.0):
    iw,ih=im.size; s=max(W/iw,H/ih)*zoom; nw,nh=int(iw*s+1),int(ih*s+1)
    im=im.resize((nw,nh), Image.LANCZOS)
    x=int((nw-W)/2+ox*(nw-W)/2); y=int((nh-H)/2+oy*(nh-H)/2)
    x=max(0,min(nw-W,x)); y=max(0,min(nh-H,y)); return im.crop((x,y,x+W,y+H))

def scrim(strength=1.0):
    yy=np.linspace(0,1,H)[:,None]
    arr=np.clip((np.clip((yy-0.42)/0.58,0,1)**1.3*175 + np.clip((0.30-yy)/0.30,0,1)*95)*strength,0,225).astype('uint8')
    arr=np.repeat(arr,W,1)
    return Image.fromarray(np.repeat(arr[:,:,None],3,2),'RGB')

def is_packshot(im):
    a=np.asarray(im.convert('RGB')); c=np.concatenate([a[:8].reshape(-1,3),a[-8:].reshape(-1,3),a[:,:8].reshape(-1,3),a[:,-8:].reshape(-1,3)])
    return c.mean()>225

def txt_block(text,size,color,weight=900,maxw=None):
    maxw=maxw or (W-2*SIDE-20); im=M.ttext(text,size,color,weight=weight,maxw=maxw)
    if im.width>maxw: im=im.resize((maxw,int(im.height*maxw/im.width)),Image.LANCZOS)
    return im

def soft_shadow(im,rad=9,mul=.6,pad=40):
    sh=Image.new('RGBA',(im.width+pad*2,im.height+pad*2),(0,0,0,0)); sh.alpha_composite(im,(pad,pad))
    sh=sh.filter(ImageFilter.GaussianBlur(rad)); sh.putalpha(sh.split()[3].point(lambda v:int(v*mul))); return sh

def main():
    spec=json.load(open(sys.argv[1],encoding='utf-8')); out=sys.argv[2]
    kit=spec.get('kit','muse'); P=palette(kit)
    hook=spec.get('hook','').strip(); cards=spec['cards']; end=spec.get('end') or {}
    bpm=spec.get('bpm',125); beat=60.0/bpm
    CF=max(int(round(2*beat*FPS)),int(1.05*FPS)); FLASH=4; END_F=int(3.8*FPS)
    acol=P['accent']
    V=VARIANTS[int(spec.get('variant',0))%len(VARIANTS)]
    MOTION=V['motion']; TRANS=V['trans']; TEXTPOS=V['textpos']

    prepared=[]
    for c in cards:
        img=None
        if c.get('image') and os.path.exists(c['image']):
            try: img=Image.open(c['image']).convert('RGB')
            except Exception: img=None
        typ=c.get('type') or ('product' if (img is not None and is_packshot(img)) else ('photo' if img is not None else 'statement'))
        bgname=c.get('bg','plum')
        if bgname=='cream': base=np.full((H,W,3),P['cream'],'uint8')
        elif bgname=='rose': base=np.full((H,W,3),P['accent'],'uint8')
        elif bgname=='dark': base=grad(P['dark'],tuple(max(0,x-22) for x in P['dark']))
        else: base=grad(P['ink'],P['dark'])
        tc=P['ink'] if (typ=='statement' and bgname=='cream') else (255,255,255)
        sz=148 if len(c['text'])<=13 else (116 if len(c['text'])<=24 else 92)
        prepared.append(dict(img=img,typ=typ,base=base,tim=txt_block(c['text'],sz,tc,900),tc=tc,bgname=bgname))

    SC=scrim().convert('RGBA')
    hook_pill=hook_sh=None
    if hook:
        hp=M.tpill(hook,38,P['ink'],(255,255,255),w=800)
        if hp.width>W-2*SIDE: hp=hp.resize((W-2*SIDE,int(hp.height*(W-2*SIDE)/hp.width)))
        hook_sh=soft_shadow(hp,10,.55,30); hook_pill=hp
    rng=random.Random(7)
    dots=[(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(6,15),rng.uniform(0,6.28)) for _ in range(24)]
    qr=M.qr_card(285,label=False,url=P['url'],color=P['ink'])
    try: logo=M.logo((255,255,255),420) if kit=='muse' else M.elham_mark((255,255,255),230)
    except Exception: logo=None

    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),
                         '-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',out+'.silent.mp4'],
                        stdin=subprocess.PIPE)
    starts=[]; tsec=[0.0]
    def emit(c): ff.stdin.write(c.convert('RGB').tobytes())
    def draw_hook(cv):
        if hook_pill:
            cv.alpha_composite(hook_sh,((W-hook_sh.width)//2,HOOK_Y-16)); cv.alpha_composite(hook_pill,((W-hook_pill.width)//2,HOOK_Y))
    def draw_dots(cv,f,col):
        d=ImageDraw.Draw(cv)
        for (x,y,r,ph) in dots:
            yy=(y-f*1.4)%(H+40)-20; xx=x+math.sin(ph+f*0.05)*18
            d.ellipse((xx-r,yy-r,xx+r,yy+r),fill=col+(34,))
    def pulse(fsec): ph=(fsec%beat)/beat; return max(0.,1-ph*2.4)

    # product cutouts (white removed) prepared lazily
    for idx,pc in enumerate(prepared):
        starts.append(tsec[0])
        cutout=None
        if pc['typ']=='product' and pc['img'] is not None:
            try: cutout=M._white_cut(pc['img'])
            except Exception: cutout=pc['img'].convert('RGBA')
        for f in range(CF):
            p=f/CF; fsec=tsec[0]+f/FPS
            if pc['typ']=='photo' and pc['img'] is not None:
                z=1.12-0.12*ease(p); ox=(0.16*math.sin(idx)+0.12*p)*(1 if idx%2 else -1)
                bg=cover(pc['img'],zoom=z,ox=ox,oy=-0.08).convert('RGBA'); bg=Image.alpha_composite(bg,SC)
                text_ty=None
            else:
                bg=Image.fromarray(pc['base'],'RGB').convert('RGBA')
                bg=Image.alpha_composite(bg,motion_layer(MOTION,p,f,acol))
                text_ty=None
            dotcol=(255,255,255) if (pc['typ']!='statement' or pc['tc']==(255,255,255)) else P['ink']
            draw_dots(bg,f+idx*40,dotcol)
            pu=pulse(fsec); rr=int(250+pu*70)
            ring=Image.new('RGBA',(W,H),(0,0,0,0))
            ImageDraw.Draw(ring).ellipse((W//2-rr,760-rr,W//2+rr,760+rr),outline=acol+(int(60*pu)+25,),width=6)
            bg=Image.alpha_composite(bg,ring)
            # product cutout (with floor shadow), grounded in upper-mid
            if pc['typ']=='product' and cutout is not None:
                cw=int(W*0.56); ch=int(cutout.height*cw/cutout.width)
                ci=cutout.resize((cw,ch),Image.LANCZOS)
                ps=0.82+0.18*spring(min(1,(f/FPS)/0.5)); ci=ci.resize((int(cw*ps),int(ch*ps)),Image.LANCZOS)
                px=(W-ci.width)//2; py=TOP_DEAD+120
                try:
                    fsh=M.floor_shadow(ci); bg.alpha_composite(fsh,(px,py+ci.height-fsh.height+10))
                except Exception: pass
                bg.alpha_composite(soft_shadow(ci,12,.4),((W-soft_shadow(ci,12,.4).width)//2,py-40))
                bg.alpha_composite(ci,(px,py))
                text_ty=py+ci.height+40
            # kinetic text
            tim=pc['tim']; rp=min(1,(f/FPS)/0.42); s=0.72+0.28*spring(rp)
            ti=tim.resize((max(1,int(tim.width*s)),max(1,int(tim.height*s))),Image.LANCZOS)
            if text_ty is None:
                top=TOP_DEAD+150
                if TEXTPOS=='upper': text_ty=top+40
                elif TEXTPOS=='lower': text_ty=BOT_SAFE-ti.height-90
                else: text_ty=top+((BOT_SAFE-top-ti.height)//2)
            text_ty=min(text_ty, BOT_SAFE-ti.height-40)+int((1-ease(min(1,p*1.4)))*-14)
            bw=int(ti.width*ease(min(1,rp*1.3)))
            bar=Image.new('RGBA',(W,H),(0,0,0,0))
            ImageDraw.Draw(bar).rounded_rectangle(((W-ti.width)//2-6,text_ty+ti.height+12,(W-ti.width)//2-6+bw+12,text_ty+ti.height+26),7,fill=acol+(235,))
            bg=Image.alpha_composite(bg,bar)
            bg.alpha_composite(soft_shadow(ti,9,.6),((W-ti.width-80)//2,text_ty-20))
            bg.alpha_composite(ti,((W-ti.width)//2,text_ty))
            draw_hook(bg); emit(bg)
        tsec[0]+=CF/FPS
        if idx<len(prepared)-1:
            for fr in trans_frames(TRANS,P,FLASH): emit(fr)
            tsec[0]+=FLASH/FPS

    # end card
    starts.append(tsec[0])
    ebg=None
    if end.get('image') and os.path.exists(end['image']):
        try: ebg=Image.open(end['image']).convert('RGB')
        except Exception: ebg=None
    l1=txt_block(end.get('l1',P['cta'][0]),100,(255,255,255),900); l2=txt_block(end.get('l2',P['cta'][1]),52,P['cream'],600)
    linkp=M.tpill(P['link'],38,P['ink'],(255,255,255),w=800)
    for f in range(END_F):
        rp=ease(min(1,(f/FPS)/0.5)); pop=spring(min(1,(f/FPS)/0.6))
        if ebg is not None and not is_packshot(ebg):
            cv=cover(ebg,zoom=1.1-0.08*rp,oy=-0.08).convert('RGBA'); cv=Image.alpha_composite(cv,scrim(1.3).convert('RGBA'))
        else:
            cv=Image.fromarray(grad(P['ink'],P['dark']),'RGB').convert('RGBA')
        draw_dots(cv,f+300,(255,255,255)); y=470
        if logo is not None:
            s=0.6+0.4*pop; lg=logo.resize((int(logo.width*s),int(logo.height*s))); cv.alpha_composite(lg,((W-lg.width)//2,y)); y+=logo.height+34
        cv.alpha_composite(l1,((W-l1.width)//2,y)); y+=l1.height+22
        cv.alpha_composite(l2,((W-l2.width)//2,y)); y+=l2.height+42
        qy=min(y+6,BOT_SAFE-qr.height-linkp.height-34); sq=0.7+0.3*pop; q=qr.resize((int(qr.width*sq),int(qr.height*sq)))
        cv.alpha_composite(q,((W-q.width)//2,qy)); cv.alpha_composite(linkp,((W-linkp.width)//2,qy+q.height+18))
        base=Image.new('RGBA',(W,H),(0,0,0,255)); f2=cv.copy(); f2.putalpha(int(255*rp)); base.alpha_composite(f2); emit(base)
    tsec[0]+=END_F/FPS
    ff.stdin.close(); ff.wait()
    try:
        beat_music(out+'.mus.wav',tsec[0],bpm)
        subprocess.run(['ffmpeg','-y','-v','error','-i',out+'.silent.mp4','-i',out+'.mus.wav','-map','0:v','-map','1:a',
                        '-c:v','copy','-c:a','aac','-b:a','192k','-shortest',out],check=True); os.remove(out+'.mus.wav')
    except Exception:
        os.replace(out+'.silent.mp4',out)
    if os.path.exists(out+'.silent.mp4'): os.remove(out+'.silent.mp4')
    print('wrote',out,f'({tsec[0]:.1f}s)')

def beat_music(path,dur,bpm=125):
    from scipy.io import wavfile
    SR=44100; N=int(SR*dur); out=np.zeros(N); beat=60.0/bpm; nb=int(dur/beat)+1
    notes=[220.0,261.63,329.63,392.0,329.63,261.63]
    for i in range(nb):
        s=int(i*beat*SR)
        L=int(0.16*SR); env=np.exp(-np.arange(L)/(0.05*SR)); f0=np.linspace(120,45,L)
        _add(out,np.sin(2*np.pi*np.cumsum(f0)/SR)*env*0.9,s)
        Lb=int(beat*SR*0.9); eb=np.minimum(1,np.arange(Lb)/(0.02*SR))*np.exp(-np.arange(Lb)/(beat*SR))
        _add(out,np.sin(2*np.pi*(notes[i%len(notes)]/2)*np.arange(Lb)/SR)*eb*0.18,s)
        La=int(beat*SR*0.5); ea=np.exp(-np.arange(La)/(0.12*SR)); fr=notes[i%len(notes)]
        _add(out,(np.sin(2*np.pi*fr*np.arange(La)/SR)+0.4*np.sin(2*np.pi*fr*2*np.arange(La)/SR))*ea*0.12,s)
        so=int((i+0.5)*beat*SR); Lh=int(0.05*SR)
        _add(out,(np.random.rand(Lh)*2-1)*np.exp(-np.arange(Lh)/(0.012*SR))*0.10,so)
    out=out/(np.max(np.abs(out))+1e-6)*0.9; wavfile.write(path,SR,(out*32767).astype('int16'))

def _add(buf,seg,at):
    e=min(len(buf),at+len(seg))
    if at<len(buf) and e>at: buf[at:e]+=seg[:e-at]

if __name__=='__main__':
    main()
