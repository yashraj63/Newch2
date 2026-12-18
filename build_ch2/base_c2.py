import subprocess, sys, os, hashlib
sys.path.insert(0,'/home/claude/build'); sys.path.insert(0,'/home/claude/build_c2')
import base3
from cfg_c2 import V, TOTAL
W,H,FPS=1920,1080,30
N='/home/claude/newch2/'; C1='/home/claude/ch1/'
OUT='/home/claude/work/outc2'; XF=0.4
def clip(src,ss,dim,blur=0): return ('clip',src,ss,dim,blur)
SEGS=[
 (('black',),0.0),
 (clip(C1+'mixkit-checking-an-item-on-a-sales-site-on-a-cell-42123-hd-ready.mp4',0.0,0.36,4),V(0.0)),
 (('bg',),V(7.05)),
 (clip(N+'4293550-hd_1280_720_50fps.mp4',0.0,0.34,4),V(27.0)),
 (('bg',),V(38.5)),
 (clip(N+'7701958-hd_1366_720_25fps.mp4',0.0,0.36,4),V(59.6)),
 (clip(N+'VID_20261217_201148.mp4',0.0,0.42,3),V(66.2)),
 (('bg',),V(76.4)),
 (clip(N+'6390323-hd_1280_720_25fps.mp4',0.5,0.34,4),V(85.6)),
 (('bg',),V(92.7)),
 (clip(N+'5614377-hd_1280_720_50fps.mp4',0.0,0.34,12),V(99.7)),
 (clip(N+'mixkit-delivery-man-looking-for-an-address-on-the-street-31136-hd-ready.mp4',0.0,0.36,4),V(103.2)),
 (clip(N+'mixkit-woman-at-the-door-of-her-house-receives-a-parcel-31297-hd-ready.mp4',0.0,0.34,4),V(116.0)),
 (('bg',),V(125.8)),
]
def seg_len(i):
    s=SEGS[i][-1]; e=SEGS[i+1][-1]+XF if i+1<len(SEGS) else TOTAL
    return e-s
def src_rem(spec):
    _,src,ss,dim,blur=spec
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src],capture_output=True,text=True).stdout.strip())
    return d-ss
def gen_clip(path,spec,dur):
    _,src,ss,dim,blur=spec; n=int(round(dur*FPS))
    rem=src_rem(spec); st=min(dur/rem,1.4) if rem<dur else 1.0
    vf=(f"setpts=PTS*{st:.4f},fps={FPS},tpad=stop_mode=clone:stop_duration=12,scale=2560:1440:force_original_aspect_ratio=increase,crop=2560:1440,"
        f"zoompan=z='1.0+0.07*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
        "eq=contrast=1.07:saturation=0.78,colorbalance=rs=-0.03:bs=0.05,"+(f"gblur=sigma={blur}," if blur else "")
        +f"lutrgb=r='val*{dim}':g='val*{dim}':b='val*{dim}',vignette=PI/5,format=yuv420p")
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-i',src,'-vf',vf,'-frames:v',str(n),'-c:v','libx264','-crf','16','-preset','veryfast','-pix_fmt','yuv420p','-an',path],check=True)
if __name__=='__main__':
    parts=[]
    for i,spec in enumerate(SEGS):
        L=seg_len(i); vs_=spec[-1]
        stk='s' if (spec[0][0]=='clip' and src_rem(spec[0])<L) else ''
        path=f'{OUT}/seg_'+hashlib.md5((repr(spec[0])+str(round(L,2))+stk+('b' if spec[0][0]=='black' else '')).encode()).hexdigest()[:10]+'.mp4'
        if not os.path.exists(path):
            print('seg',i,spec[0][0],round(vs_,2),round(L,2),flush=True)
            if spec[0][0]=='black': subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i',f'color=c=black:s={W}x{H}:r={FPS}:d={L}','-c:v','libx264','-crf','16','-preset','veryfast','-pix_fmt','yuv420p',path+'.tmp.mp4'],check=True)
            elif spec[0][0]=='bg': base3.gen_bg(path+'.tmp.mp4',L,vs_)
            else: gen_clip(path+'.tmp.mp4',spec[0],L)
            os.rename(path+'.tmp.mp4',path)
        parts.append(path)
    inputs=[]
    for p in parts: inputs+=['-i',p]
    fc=[];prev='[0:v]'
    for j in range(1,len(parts)):
        fc.append(f"{prev}[{j}:v]xfade=transition=fade:duration={XF}:offset={SEGS[j][-1]:.3f}[x{j}]"); prev=f'[x{j}]'
    subprocess.run(['ffmpeg','-v','error','-y']+inputs+['-filter_complex',';'.join(fc),'-map',prev,'-c:v','libx264','-crf','16','-preset','veryfast','-pix_fmt','yuv420p','-t',str(TOTAL),f'{OUT}/base.mp4'],check=True)
    print('base done')
