import subprocess, sys, os, math
import numpy as np, cv2
sys.path.insert(0, '/home/claude/build')
from ov import V
W, H, FPS = 1920, 1080, 30
TOTAL = 97.6
OUT = '/home/claude/work/out3'
os.makedirs(OUT, exist_ok=True)
CL = '/home/claude/work/Ch2/'
XF = 0.4

def clip(src, ss, dim, blur=0):
    return ('clip', src, ss, dim, blur)

# (kind, ..., video_start)   video_start = audio anchor + 1.5
SEGS = [
    (('black',), 0.0),
    (clip('036587456-hd_1280_720_50fps.mp4', 1.0, 0.30), 1.5),                    # office  (swap animation)
    (clip('038632602-hd_1280_720_25fps.mp4', 0.1, 0.27), V(8.3)),                 # costly problem + AI WORKSLOP
    (('bg',), V(15.3)),                                                           # document scene
    (clip('036963744-hd_1280_720_25fps.mp4', 2.0, 0.22), V(29.1)),                # 2026
    (clip('03854059-hd_1280_720_25fps.mp4', 1.0, 0.30, 10), V(34.5)),             # 53% card
    (('bg',), V(47.5)),                                                           # 40% card
    (clip('03mixkit-reflection-of-a-screen-in-glasses-221-hd-ready.mp4', 3.0, 0.30, 2), V(58.4)),   # 96% card
    (clip('037685210-hd_1280_720_24fps.mp4', 0.2, 0.30), V(66.9)),                # problem is bigger than code
    (clip('037989678-hd_1280_720_25fps.mp4', 0.3, 0.30, 4), V(70.3)),             # 82% card (1)
    (clip('036248629-hd_1280_720_25fps.mp4', 0.5, 0.30, 4), V(77.0)),             # 82% card (2)
    (('bg',), V(84.05)),                                                          # diagram
]

def seg_len(i):
    s = SEGS[i][-1]
    e = SEGS[i + 1][-1] + XF if i + 1 < len(SEGS) else TOTAL
    return e - s

def enc_cmd(path):
    return ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
            '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', path]

# navy background measured from the reference chapters (8x4 block medians, two moments of the loop)
G54 = [[(16,26,48),(21,32,59),(22,31,53),(24,27,43),(26,24,34),(25,20,27),(19,14,19),(10,8,12)],
       [(7,12,21),(15,20,34),(21,24,40),(28,28,41),(36,29,39),(39,29,36),(33,23,27),(18,13,16)],
       [(4,7,14),(11,14,23),(18,19,30),(28,25,35),(38,29,38),(41,29,35),(36,25,29),(20,15,17)],
       [(6,8,15),(9,12,20),(15,16,25),(24,21,30),(31,23,31),(32,23,27),(26,18,20),(16,11,14)]]
G87 = [[(12,20,36),(17,26,48),(19,27,47),(18,22,37),(18,17,27),(18,14,19),(13,10,13),(8,7,8)],
       [(12,20,36),(17,23,40),(21,28,45),(23,25,38),(27,23,32),(28,20,26),(22,15,18),(14,10,12)],
       [(8,12,22),(12,17,29),(17,20,32),(23,22,32),(29,22,30),(31,21,25),(26,16,18),(16,11,13)],
       [(4,6,12),(7,9,16),(11,11,20),(17,15,22),(22,16,22),(24,16,19),(20,14,15),(13,9,10)]]
G54 = np.array(G54, np.float32); G87 = np.array(G87, np.float32)

def bg_frame(t, gridimg):
    k = 0.5 + 0.5 * math.sin(2 * math.pi * t / 26.0)
    g = G54 * (1 - k) + G87 * k
    # pad by edge replicate so the cubic resize is smooth at borders
    big = cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC)
    big = cv2.GaussianBlur(big, (0, 0), 40)
    return np.clip(big + gridimg, 0, 255).astype(np.uint8)

def make_grid():
    gi = np.zeros((H, W, 3), np.float32)
    for x in range(15, W, 96): gi[:, x:x + 2] += (3.0, 4.5, 7.5)
    for y in range(24, H, 96): gi[y:y + 2, :] += (3.0, 4.5, 7.5)
    return gi

def gen_bg(path, dur, t0):
    n = int(round(dur * FPS))
    p = subprocess.Popen(enc_cmd(path), stdin=subprocess.PIPE)
    gi = make_grid()
    for i in range(n):
        fr = bg_frame(t0 + i / FPS, gi)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()

def gen_clip(path, spec, dur):
    _, src, ss, dim, blur = spec
    n = int(round(dur * FPS))
    vf = (f"fps={FPS},scale=2560:1440:force_original_aspect_ratio=increase,crop=2560:1440,"
          f"zoompan=z='1.0+0.07*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
          "eq=contrast=1.07:saturation=0.78,colorbalance=rs=-0.03:bs=0.05,"
          + (f"gblur=sigma={blur}," if blur else "")
          + f"lutrgb=r='val*{dim}':g='val*{dim}':b='val*{dim}',vignette=PI/5,format=yuv420p")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-t', str(dur + 0.5), '-i', CL + src, '-vf', vf,
                    '-frames:v', str(n), '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-an', path], check=True)

def gen_black(path, dur):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'color=c=black:s={W}x{H}:r={FPS}:d={dur}',
                    '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', path], check=True)

if __name__ == '__main__':
    parts = []
    for i, spec in enumerate(SEGS):
        L = seg_len(i); vs = spec[-1]
        path = f'{OUT}/seg{i}.mp4'
        if not os.path.exists(path):
            print('seg', i, spec[0], round(vs, 2), round(L, 2), flush=True)
            kind = spec[0][0]
            if kind == 'black': gen_black(path, L)
            elif kind == 'clip': gen_clip(path, spec[0], L)
            else: gen_bg(path, L, vs)
        parts.append(path)
    inputs = []
    for p in parts: inputs += ['-i', p]
    fc = []; prev = '[0:v]'
    for j in range(1, len(parts)):
        off = SEGS[j][-1]
        fc.append(f"{prev}[{j}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{j}]")
        prev = f'[x{j}]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + inputs + ['-filter_complex', ';'.join(fc), '-map', prev, '-c:v', 'libx264',
                    '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-t', str(TOTAL), f'{OUT}/base.mp4'], check=True)
    print('base done')
