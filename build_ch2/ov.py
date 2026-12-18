import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H, FPS = 1920, 1080, 30
OFF = 1.5            # voice starts 1.5 s into the video
TOTAL = 97.6
ACC = (226, 85, 43)
WHITE = (246, 247, 249)
GRAY = (178, 184, 194)
GREEN = (46, 160, 110)
RED = (232, 64, 52)
FD = '/usr/share/fonts/opentype/inter/Inter-'
_fc = {}
def F(w, s):
    k = (w, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(FD + w + '.otf', s)
    return _fc[k]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def prog(t, a, b): return clamp((t - a) / (b - a)) if b > a else (1.0 if t >= a else 0.0)
def eo(x): return 1 - (1 - clamp(x)) ** 3
def ei(x): return clamp(x) ** 3
def eio(x):
    x = clamp(x); return 3 * x * x - 2 * x ** 3
def back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def V(a): return a + OFF           # audio time -> video time
def win(t, a, b, fi=0.25, fo=0.3):  # alpha window
    return min(prog(t, a, a + fi), 1 - prog(t, b - fo, b))

def scale_alpha(im, a):
    if a >= 0.999: return im
    r, g, b, al = im.split()
    al = al.point(lambda v: int(v * a))
    return Image.merge('RGBA', (r, g, b, al))

def paste(cv, im, x, y, a=1.0):
    if a <= 0.003: return
    im = scale_alpha(im, a)
    x, y = int(round(x)), int(round(y))
    # clip to canvas
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + im.width), min(H, y + im.height)
    if x1 <= x0 or y1 <= y0: return
    crop = im.crop((x0 - x, y0 - y, x1 - x, y1 - y))
    base = cv.crop((x0, y0, x1, y1))
    base.alpha_composite(crop)
    cv.paste(base, (x0, y0))

def text_im(txt, font, fill, spacing=0, shadow=False):
    """RGBA image of text (optional letter spacing)."""
    d0 = ImageDraw.Draw(Image.new('RGBA', (4, 4)))
    if spacing:
        wd = sum(d0.textlength(c, font=font) + spacing for c in txt) - spacing
    else:
        wd = d0.textlength(txt, font=font)
    asc, desc = font.getmetrics()
    pad = 24 if shadow else 4
    im = Image.new('RGBA', (int(wd) + pad * 2 + 2, asc + desc + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if spacing:
        x = pad
        for c in txt:
            d.text((x, pad), c, font=font, fill=fill + (255,))
            x += d0.textlength(c, font=font) + spacing
    else:
        d.text((pad, pad), txt, font=font, fill=fill + (255,))
    if shadow:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        sh.paste((0, 0, 0, 175), mask=im.split()[3].filter(ImageFilter.GaussianBlur(9)))
        sh.alpha_composite(im)
        im = sh
    return im, pad, int(wd)

_tc = {}
def T(txt, wt, size, fill, sp=0, shadow=True):
    k = (txt, wt, size, fill, sp, shadow)
    if k not in _tc: _tc[k] = text_im(txt, F(wt, size), fill, sp, shadow)
    return _tc[k]

def draw_text(cv, txt, wt, size, fill, x, y, a=1.0, anchor='l', sp=0, shadow=True, dy=0):
    """x,y = anchor point (y = vertical center of text box)."""
    if a <= 0.003 or not txt: return
    im, pad, wd = T(txt, wt, size, fill, sp, shadow)
    if anchor == 'c': px = x - im.width / 2
    elif anchor == 'r': px = x - im.width + pad
    else: px = x - pad
    py = y - im.height / 2 + dy
    paste(cv, im, px, py, a)

def rrect(cv, box, r, fill=None, outline=None, width=0, a=1.0):
    x0, y0, x1, y1 = [int(v) for v in box]
    w, h = x1 - x0 + 8, y1 - y0 + 8
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=r, fill=(fill + (255,)) if fill else None,
                        outline=(outline + (255,)) if outline else None, width=width)
    paste(cv, im, x0 - 4, y0 - 4, a)

def line(cv, p0, p1, col, wd, a=1.0):
    x0, y0 = p0; x1, y1 = p1
    mnx, mny = int(min(x0, x1)) - wd - 4, int(min(y0, y1)) - wd - 4
    w, h = int(abs(x1 - x0)) + 2 * wd + 8, int(abs(y1 - y0)) + 2 * wd + 8
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line((x0 - mnx, y0 - mny, x1 - mnx, y1 - mny), fill=col + (255,), width=wd)
    paste(cv, im, mnx, mny, a)

def dim_band(cv, y0, y1, a):
    if a <= 0.01: return
    im = Image.new('RGBA', (W, y1 - y0), (0, 0, 0, int(255 * a)))
    paste(cv, im, 0, y0)

# ------------------------------------------------------------------ title card
def title_card(cv, t):
    # visible 0.0 -> 1.9 ; fade in 0.2-0.7, out 1.45-1.9
    a = min(prog(t, 0.15, 0.7), 1 - prog(t, 1.4, 1.9))
    if a <= 0: return
    sl = (1 - eo(prog(t, 0.15, 0.8))) * 14
    draw_text(cv, 'CHAPTER 2', 'SemiBold', 22, ACC, W / 2, 400 + sl, a, 'c', sp=9, shadow=False)
    draw_text(cv, 'THE ARRIVAL OF WORKSLOP', 'ExtraBold', 82, WHITE, W / 2, 490 + sl, a, 'c', shadow=False)
    lw = 340 * eo(prog(t, 0.45, 1.0))
    if lw > 1:
        rrect(cv, (W / 2 - lw / 2, 560, W / 2 + lw / 2, 564), 1, fill=ACC, a=a)
    draw_text(cv, 'THE TECH DEBT CRISIS', 'SemiBold', 26, GRAY, W / 2, 610 + sl, a * eo(prog(t, 0.6, 1.1)), 'c', sp=7, shadow=False)

# ------------------------------------------------------------------ S1: swap animation
def swap_anim(cv, t, A):
    t0, t1 = V(A['experienced']) - 0.05, V(8.3)
    if not (t0 <= t <= t1 + 0.4): return
    ga = win(t, t0, t1, 0.3, 0.35)
    dim_band(cv, 400, 700, 0.42 * ga)
    # COST-CUTTING label
    draw_text(cv, 'COST-CUTTING', 'SemiBold', 34, GRAY, W / 2, 450, ga, 'c', sp=12)
    ent = eo(prog(t, t0, t0 + 0.45))
    strike = prog(t, V(A['nikaal']) - 0.05, V(A['nikaal']) + 0.4)
    dead = eio(prog(t, V(A['nikaal']) + 0.1, V(A['nikaal']) + 0.5))
    lx0, lx1, cy = 150, 880, 560
    colL = tuple(int(WHITE[i] * (1 - 0.45 * dead) + 120 * 0.45 * dead) for i in range(3))
    rrect(cv, (lx0, cy - 62, lx1, cy + 62), 14, outline=colL, width=5, a=ga * ent * (1 - 0.35 * dead))
    draw_text(cv, 'EXPERIENCED DEVELOPERS', 'ExtraBold', 46, colL, (lx0 + lx1) / 2, cy, ga * ent * (1 - 0.35 * dead), 'c', shadow=False)
    if strike > 0:
        sx = lx0 + 24 + (lx1 - lx0 - 48) * eo(strike)
        line(cv, (lx0 + 24, cy + 4), (sx, cy + 4), ACC, 8, ga)
    # arrow
    ar = eo(prog(t, V(A['ai_prod']) - 0.3, V(A['ai_prod']) + 0.05))
    if ar > 0:
        ax0, ax1 = 910, 910 + 110 * ar
        line(cv, (ax0, cy), (ax1, cy), WHITE, 7, ga)
        if ar > 0.8:
            line(cv, (1020, cy - 22), (1050, cy), WHITE, 7, ga)
            line(cv, (1020, cy + 22), (1050, cy), WHITE, 7, ga)
    # AI IN PRODUCTION pill
    bp = back(prog(t, V(A['ai_prod']), V(A['ai_prod']) + 0.4))
    if bp > 0.02:
        pulse = 1 + 0.035 * math.sin(clamp((t - V(A['lagana'])) / 0.9) * math.pi) if t >= V(A['lagana']) else 1
        sc = bp * pulse
        pw, ph = 640, 124
        im = Image.new('RGBA', (pw + 8, ph + 8), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((4, 4, pw + 3, ph + 3), 14, fill=ACC + (255,))
        tx, pad, wd = T('AI IN PRODUCTION', 'ExtraBold', 46, WHITE, 0, False)
        im.alpha_composite(tx, (int(4 + pw / 2 - tx.width / 2), int(4 + ph / 2 - tx.height / 2)))
        im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
        paste(cv, im, 1070 + (pw / 2 + 4) - im.width / 2, cy - im.height / 2, ga)

# ------------------------------------------------------------------ S1: costly problem
def costly(cv, t, A):
    t0, t1 = V(A['nayi']) - 0.15, V(11.6)
    if not (t0 <= t <= t1 + 0.4): return
    ga = win(t, t0, t1, 0.2, 0.35)
    dim_band(cv, 560, 960, 0.38 * ga)
    x = 110
    def w(txt, wt, col, ta, y, size=112):
        a = eo(prog(t, ta, ta + 0.28)) * ga
        draw_text(cv, txt, wt, size, col, x, y, a, 'l', dy=(1 - eo(prog(t, ta, ta + 0.35))) * 26)
    w('A NEW', 'Black', WHITE, V(A['nayi']) - 0.1, 650)
    w('AND VERY', 'Black', WHITE, V(A['behad']) - 0.05, 650)  # placed right of 'A NEW'? handled below
    # (second word block drawn on next line instead)

def costly2(cv, t, A):
    t0, t1 = V(A['nayi']) - 0.15, V(11.6)
    if not (t0 <= t <= t1 + 0.4): return
    ga = win(t, t0, t1, 0.2, 0.35)
    dim_band(cv, 600, 990, 0.40 * ga)
    x = 110
    def w(txt, col, ta, y, size=116):
        a = eo(prog(t, ta, ta + 0.28)) * ga
        draw_text(cv, txt, 'Black', size, col, x, y, a, 'l', dy=(1 - eo(prog(t, ta, ta + 0.35))) * 28)
    w('A NEW', WHITE, V(A['nayi']) - 0.12, 690)
    # COSTLY then PROBLEM on line 2
    a2 = eo(prog(t, V(A['costly']) - 0.1, V(A['costly']) + 0.25)) * ga
    im, pad, wd = T('COSTLY', 'Black', 116, ACC, 0, True)
    draw_text(cv, 'COSTLY', 'Black', 116, ACC, x, 815, a2, 'l', dy=(1 - eo(prog(t, V(A['costly']) - 0.1, V(A['costly']) + 0.3))) * 28)
    a3 = eo(prog(t, V(A['problem']) - 0.08, V(A['problem']) + 0.25)) * ga
    draw_text(cv, 'PROBLEM', 'Black', 116, WHITE, x + wd + 36, 815, a3, 'l', dy=(1 - eo(prog(t, V(A['problem']) - 0.08, V(A['problem']) + 0.3))) * 28)
    ul = eo(prog(t, V(A['problem']) + 0.1, V(A['problem']) + 0.6))
    if ul > 0.01:
        rrect(cv, (x, 890, x + 760 * ul, 896), 2, fill=ACC, a=ga)

# ------------------------------------------------------------------ AI WORKSLOP title w/ glitch
def workslop(cv, t, A):
    t0, t1 = V(A['ai_w']) - 0.05, V(15.45)
    if not (t0 <= t <= t1 + 0.3): return
    ga = win(t, t0, t1, 0.12, 0.3)
    dim_band(cv, 330, 760, 0.35 * ga)
    gl = max(1 - prog(t, t0, t0 + 0.55), prog(t, t1 - 0.25, t1) * 0.8)
    rnd = random.Random(int(t * 30))
    sc = 1.0 + 0.04 * (1 - eo(prog(t, t0, t0 + 0.8)))
    size = 190
    txt = 'AI WORKSLOP'
    if gl > 0.05:
        for col, sgn in ((RED, -1), ((60, 200, 220), 1)):
            ox = sgn * rnd.randint(6, 20) * gl; oy = rnd.randint(-5, 5) * gl
            draw_text(cv, txt, 'Black', size, col, W / 2 + ox, 540 + oy, ga * 0.7 * gl, 'c', shadow=False)
    sl = 0
    if gl > 0.3: sl = rnd.randint(-14, 14) * gl
    draw_text(cv, txt, 'Black', size, WHITE, W / 2 + sl, 540, ga, 'c')
    ul = eo(prog(t, t0 + 0.2, t0 + 0.9))
    if ul > 0.01:
        rrect(cv, (W / 2 - 520 * ul, 660, W / 2 + 520 * ul, 668), 3, fill=ACC, a=ga)

# ------------------------------------------------------------------ document animation
def make_doc(bad=False):
    w, h = 460, 620
    im = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((30, 40, w + 30, h + 50), 18, fill=(0, 0, 0, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    im.alpha_composite(sh)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((30, 30, w + 30, h + 30), 18, fill=(246, 247, 249, 255))
    d.rounded_rectangle((30, 30, w + 30, 98), 18, fill=(52, 58, 78, 255))
    d.rectangle((30, 70, w + 30, 98), fill=(52, 58, 78, 255))
    d.text((52, 52), 'QUARTERLY PERFORMANCE REVIEW', font=F('SemiBold', 20), fill=(240, 242, 246, 255))
    for i, ww in enumerate((380, 330)):
        d.rounded_rectangle((55, 122 + i * 22, 55 + ww, 130 + i * 22), 4, fill=(205, 209, 218, 255))
    bars = [(90, 0.38), (150, 0.55), (210, 0.42), (270, 0.72), (330, 0.95)]
    if bad:
        bars = [(90, 0.62), (150, 0.18), (210, 0.77), (270, 0.30), (330, 0.40)]
    base_y = 450
    for i, (bx, bh) in enumerate(bars):
        col = (52, 58, 78, 255) if i < 4 else ((46, 160, 110, 255) if not bad else (226, 85, 43, 255))
        if bad and i in (1, 3): col = (226, 85, 43, 255)
        top = base_y - int(bh * 250)
        d.rounded_rectangle((60 + bx - 30, top, 60 + bx + 24, base_y), 5, fill=col)
    for i, ww in enumerate((390, 360, 300)):
        d.rounded_rectangle((55, 478 + i * 22, 55 + ww, 486 + i * 22), 4, fill=(205, 209, 218, 255))
    cx, cy = 440, 575
    if not bad:
        d.ellipse((cx - 26, cy - 26, cx + 26, cy + 26), fill=(46, 160, 110, 255))
        d.line((cx - 12, cy, cx - 3, cy + 10, cx + 13, cy - 10), fill=(255, 255, 255, 255), width=6, joint='curve')
    else:
        d.ellipse((cx - 26, cy - 26, cx + 26, cy + 26), fill=(226, 64, 52, 255))
        d.line((cx - 11, cy - 11, cx + 11, cy + 11), fill=(255, 255, 255, 255), width=6)
        d.line((cx - 11, cy + 11, cx + 11, cy - 11), fill=(255, 255, 255, 255), width=6)
    return im
DOC_OK = None; DOC_BAD = None
CRACK = [[(250, 30), (232, 120), (262, 200), (238, 290), (270, 380), (246, 470), (268, 560), (250, 650)],
         [(262, 200), (330, 240), (352, 310)], [(238, 290), (170, 330), (150, 410)], [(270, 380), (340, 430), (380, 520)]]

def pill(cv, cx, cy, txt, size, fill, tcol, a, scale=1.0, outline=None):
    im, pad, wd = T(txt, 'ExtraBold', size, tcol, 1, False)
    pw, ph = wd + 64, int(size * 1.75)
    canvas = Image.new('RGBA', (pw + 8, ph + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((4, 4, pw + 3, ph + 3), ph // 2, fill=(fill + (255,)) if fill else None,
                        outline=(outline + (255,)) if outline else None, width=4)
    canvas.alpha_composite(im, (int(4 + pw / 2 - im.width / 2), int(4 + ph / 2 - im.height / 2)))
    if scale != 1.0:
        canvas = canvas.resize((max(1, int(canvas.width * scale)), max(1, int(canvas.height * scale))), Image.BICUBIC)
    paste(cv, canvas, cx - canvas.width / 2, cy - canvas.height / 2, a)

def doc_scene(cv, t, A):
    global DOC_OK, DOC_BAD
    if DOC_OK is None:
        DOC_OK = make_doc(False); DOC_BAD = make_doc(True)
    t0, t1 = V(15.4), V(29.1)
    if not (t0 <= t <= t1 + 0.4): return
    ga = win(t, t0, t1, 0.35, 0.4)
    cx, cy = W / 2, 520
    # doc entrance
    ent = eo(prog(t, t0, t0 + 0.7))
    run_t = V(A['run_sys'])
    wrong_t = V(A['factually'])
    crack_t = V(A['galat'])
    bad = t >= crack_t
    sc = 1.0 - 0.05 * eio(prog(t, run_t - 0.4, run_t + 0.1))
    doc = DOC_BAD if bad else DOC_OK
    dw, dh = int(doc.width * sc), int(doc.height * sc)
    d2 = doc.resize((dw, dh), Image.BICUBIC) if sc != 1.0 else doc.copy()
    # crack lines
    if bad:
        cp = eo(prog(t, crack_t, crack_t + 0.55))
        dd = ImageDraw.Draw(d2)
        for seg in CRACK:
            n = max(2, int(len(seg) * cp + 1))
            pts = [((30 + x * 0.93 - 20) * sc, (30 + y * 0.93) * sc) for x, y in seg[:n]]
            if len(pts) >= 2: dd.line(pts, fill=(25, 28, 40, 255), width=5)
    jx = 0
    if bad and t < crack_t + 0.5:
        jx = random.Random(int(t * 30)).randint(-9, 9)
    paste(cv, d2, cx - dw / 2 + jx, cy - dh / 2 + (1 - ent) * 60, ga * ent)
    # source tag
    draw_text(cv, 'TERM COINED BY STANFORD SOCIAL MEDIA LAB + BETTERUP LABS  ·  HARVARD BUSINESS REVIEW  ·  22 SEP 2025',
              'SemiBold', 22, ACC, W / 2, 985, ga * eo(prog(t, t0 + 0.5, t0 + 1.0)), 'c', sp=1, shadow=False)
    # tags (good phase)
    def tag(txt, tx, ty, ta, fill, tcol, outline=None):
        a = ga * eo(prog(t, ta, ta + 0.25))
        if a > 0.01:
            pill(cv, tx, ty, txt, 38, fill, tcol, a, scale=0.85 + 0.15 * back(prog(t, ta, ta + 0.35)), outline=outline)
    tag('LOW-QUALITY', 410, 400, V(A['low']) - 0.1, (52, 58, 78), WHITE)
    tag('SUPERFICIAL', 410, 500, V(A['superf']) - 0.1, (52, 58, 78), WHITE)
    tag('LOOKS POLISHED', 1500, 430, V(A['polished']) - 0.1, GREEN, WHITE)
    # business system frame
    fa = ga * eo(prog(t, run_t - 0.35, run_t + 0.1))
    if fa > 0.01:
        fx0, fy0, fx1, fy1 = cx - 300, cy - 360, cx + 300, cy + 360
        col = ACC if not bad else RED
        rrect(cv, (fx0, fy0, fx1, fy1), 22, outline=col, width=5, a=fa * 0.9)
        draw_text(cv, 'REAL BUSINESS SYSTEM', 'ExtraBold', 30, col, cx, fy0 - 34, fa, 'c', sp=5)
        sp = prog(t, run_t + 0.3, wrong_t - 0.05)
        if 0 < sp < 1:
            yy = fy0 + 20 + (fy1 - fy0 - 40) * sp
            ln = Image.new('RGBA', (560, 8), ACC + (210,))
            paste(cv, ln, cx - 280, yy, fa)
        stat = 'RUNNING...' if not bad and t < wrong_t else ('ERROR' if True else '')
        if t >= wrong_t - 0.05:
            draw_text(cv, 'ERROR', 'ExtraBold', 30, RED, cx, fy1 + 36, fa, 'c', sp=6)
        else:
            draw_text(cv, 'RUNNING…', 'ExtraBold', 30, ACC, cx, fy1 + 36, fa, 'c', sp=6)
    # tags (bad phase)
    def tag2(txt, tx, ty, ta):
        a = ga * eo(prog(t, ta, ta + 0.22))
        if a > 0.01:
            pill(cv, tx, ty, txt, 38, RED, WHITE, a, scale=0.85 + 0.15 * back(prog(t, ta, ta + 0.3)))
    tag2('FACTUALLY WRONG', 380, 700, wrong_t - 0.05)
    tag2('NO LOGIC', 1540, 700, V(A['logic']) - 0.08)

# ------------------------------------------------------------------ 2026 even more dangerous
def y2026(cv, t, A):
    t0, t1 = V(A['y2026a']) - 0.1, V(34.1)
    if not (t0 <= t <= t1 + 0.4): return
    ga = win(t, t0, t1, 0.2, 0.4)
    dim_band(cv, 0, H, 0.38 * ga)
    gl = max(0, 1 - prog(t, t0, t0 + 0.5))
    rnd = random.Random(int(t * 30) + 5)
    sh = rnd.randint(-10, 10) * gl
    draw_text(cv, '2026:', 'Black', 150, WHITE, W / 2 + sh, 410, ga * eo(prog(t, t0, t0 + 0.3)), 'c')
    b = eo(prog(t, V(A['aur_bhi']) - 0.05, V(A['aur_bhi']) + 0.3))
    if gl > 0.05:
        draw_text(cv, 'EVEN MORE DANGEROUS', 'Black', 124, (60, 200, 220), W / 2 - 12 * gl, 600, ga * b * 0.6 * gl, 'c', shadow=False)
    draw_text(cv, 'EVEN MORE DANGEROUS', 'Black', 124, ACC, W / 2 + sh, 600, ga * b, 'c', dy=(1 - b) * 24)

# ------------------------------------------------------------------ cards + counters
class Card:
    def __init__(self, fn, width=1000):
        im = Image.open(fn).convert('RGBA')
        bb = im.getbbox()
        im = im.crop(bb)
        sc = width / im.width
        self.im = im.resize((width, int(im.height * sc)), Image.LANCZOS)
        a = np.array(self.im)
        lum = a[..., :3].max(axis=2)
        mask = (a[..., 3] > 60) & (lum > 160)
        # ignore the left accent bar columns (first ~32 px)
        rows = mask[:, 40:].any(axis=1)
        bands, s = [], None
        for y, v in enumerate(rows):
            if v and s is None: s = y
            if (not v) and s is not None:
                bands.append([s, y]); s = None
        if s is not None: bands.append([s, len(rows)])
        merged = []
        for b in bands:
            if merged and b[0] - merged[-1][1] < 10: merged[-1][1] = b[1]
            else: merged.append(b)
        # extend bands to cover all rows (so accent bar + shadow rows belong to a band)
        h = self.im.height
        merged[0][0] = 0; merged[-1][1] = h
        for i in range(len(merged) - 1):
            mid = (merged[i][1] + merged[i + 1][0]) // 2
            merged[i][1] = mid; merged[i + 1][0] = mid
        self.bands = merged
        # left soft shadow
        self.shadow = Image.new('RGBA', (self.im.width + 160, self.im.height + 160), (0, 0, 0, 0))
        ImageDraw.Draw(self.shadow).rectangle((40, 60, 40 + self.im.width, 60 + self.im.height + 40), fill=(0, 0, 0, 105))
        self.shadow = self.shadow.filter(ImageFilter.GaussianBlur(40))

    def draw(self, cv, t, t_in, t_out, x=96):
        if t < t_in or t > t_out + 0.5: return
        h = self.im.height
        y0 = (H - h) // 2
        exit_p = eio(prog(t, t_out, t_out + 0.4))
        ga = 1 - exit_p
        sl = -60 * exit_p
        paste(cv, self.shadow, x - 80 + sl, y0 - 80, ga * eo(prog(t, t_in, t_in + 0.4)))
        n = len(self.bands)
        for i, (r0, r1) in enumerate(self.bands):
            ta = t_in + 0.12 * i
            a = eo(prog(t, ta, ta + 0.4))
            if a <= 0.01: continue
            seg = self.im.crop((0, r0, self.im.width, r1))
            off = (1 - a) * -34
            paste(cv, seg, x + off + sl, y0 + r0, a * ga)

CX = 1515
def counter(cv, t, t_in, t_count0, t_land, t_out, val, label_over, caption, source, shade=None):
    if t < t_in or t > t_out + 0.5: return
    exit_p = eio(prog(t, t_out, t_out + 0.4))
    ga = eo(prog(t, t_in, t_in + 0.4)) * (1 - exit_p)
    sl = 40 * exit_p
    cp = prog(t, t_count0, t_land)
    cur = int(round(val * eio(cp))) if cp > 0 else 0
    top = 150
    if label_over:
        draw_text(cv, label_over, 'SemiBold', 34, GRAY, CX + sl, top, ga, 'c', sp=12)
    pop = 1 + 0.06 * math.sin(clamp((t - t_land) / 0.35) * math.pi) if t >= t_land else 1
    txt = f'{cur}%'
    im, pad, wd = T(txt, 'Black', 230, WHITE, 0, False)
    if pop != 1:
        im2 = im.resize((int(im.width * pop), int(im.height * pop)), Image.BICUBIC)
    else:
        im2 = im
    paste(cv, im2, CX - im2.width / 2 + sl, top + 120 - im2.height / 2, ga)
    ul = eo(prog(t, t_in + 0.1, t_in + 0.7))
    rrect(cv, (CX - 190 * ul + sl, top + 238, CX + 190 * ul + sl, top + 245), 3, fill=ACC, a=ga)
    # dot grid
    gx0, gy0, sp = CX - 4.5 * 36, top + 300, 36
    grid = Image.new('RGBA', (400, 400), (0, 0, 0, 0))
    d = ImageDraw.Draw(grid)
    for i in range(100):
        r_, c_ = i // 10, i % 10
        # fill from bottom-left row-major: index counted bottom-up
        idx = (9 - r_) * 10 + c_
        lit = idx < cur
        col = ACC if lit else (74, 80, 94)
        px, py = 20 + c_ * sp, 20 + r_ * sp
        rad = 12 if lit else 10
        d.ellipse((px - rad + 2, py - rad + 2, px + rad + 2, py + rad + 2), fill=col + (255,))
    paste(cv, grid, gx0 - 20 - 2 + sl, gy0 - 20 - 2, ga)
    # caption
    y = gy0 + 10 * sp + 12
    for ln in caption:
        draw_text(cv, ln, 'Medium', 33, WHITE, CX + sl, y, ga * 0.95, 'c')
        y += 42
    draw_text(cv, source, 'SemiBold', 22, ACC, CX + sl, y + 22, ga, 'c', sp=2, shadow=False)

# ------------------------------------------------------------------ diagram
def check(d, cx, cy, r, col):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (255,))
    d.line((cx - r * .45, cy, cx - r * .12, cy + r * .38, cx + r * .5, cy - r * .38), fill=(255, 255, 255, 255), width=int(r * .28), joint='curve')

def diagram(cv, t, A):
    t0, t1 = V(A['ai_basic']) - 0.2, V(95.3)
    if not (t0 <= t <= t1 + 0.4): return
    ga = win(t, t0, t1, 0.3, 0.3)
    # left node
    la = eo(prog(t, V(A['ai_basic']) - 0.15, V(A['ai_basic']) + 0.25)) * ga
    lx0, lx1, ly0, ly1 = 120, 640, 440, 660
    rrect(cv, (lx0, ly0, lx1, ly1), 18, fill=(18, 26, 52), outline=WHITE, width=5, a=la)
    draw_text(cv, 'AI-WRITTEN', 'ExtraBold', 52, WHITE, (lx0 + lx1) / 2, 510, la, 'c', shadow=False)
    draw_text(cv, 'BASIC CODE', 'SemiBold', 40, GREEN, (lx0 + lx1) / 2 - 24, 585, la, 'c', sp=3, shadow=False)
    ck = Image.new('RGBA', (60, 60), (0, 0, 0, 0)); check(ImageDraw.Draw(ck), 30, 30, 22, GREEN)
    paste(cv, ck, lx1 - 82, 555, la)
    nodes = [('REQUIREMENTS', 300, V(A['requirements'])), ('ARCHITECTURE', 490, V(A['architecture'])), ('BUSINESS LOGIC', 680, V(A['biz_logic']))]
    rx0, rx1 = 1180, 1800
    broke = V(A['karna'])
    conn_t = V(A['integrate'])
    shake_on = broke <= t < broke + 0.5
    rnd = random.Random(int(t * 30) + 9)
    for i, (txt, ny, nt) in enumerate(nodes):
        na = eo(prog(t, nt - 0.15, nt + 0.25)) * ga
        jx = rnd.randint(-7, 7) if shake_on else 0
        edge = RED if t >= broke else WHITE
        rrect(cv, (rx0 + jx, ny, rx1 + jx, ny + 112), 16, fill=(18, 26, 52), outline=edge, width=5, a=na)
        draw_text(cv, txt, 'ExtraBold', 46, WHITE, (rx0 + rx1) / 2 + jx, ny + 56, na, 'c', shadow=False)
        # connector (dashed) from left node to this node
        sx, sy = lx1, 550
        ex, ey = rx0, ny + 56
        p = eo(prog(t, conn_t - 0.1 + i * 0.12, conn_t + 0.75 + i * 0.12))
        if na > 0.05 and p > 0:
            col = ACC if t < broke else RED
            n = 22
            for k in range(n):
                f0, f1 = k / n, (k + 0.55) / n
                if f0 > p: break
                x0_, y0_ = sx + (ex - sx) * f0, sy + (ey - sy) * f0
                x1_, y1_ = sx + (ex - sx) * min(f1, p), sy + (ey - sy) * min(f1, p)
                if t >= broke and k % 3 == 1: continue    # broken gaps
                line(cv, (x0_, y0_), (x1_, y1_), col, 5, na)
            if t >= broke:
                mx, my = sx + (ex - sx) * 0.55, sy + (ey - sy) * 0.55
                xa = eo(prog(t, broke + 0.05 + i * 0.08, broke + 0.3 + i * 0.08))
                if xa > 0.02:
                    r_ = 18
                    line(cv, (mx - r_, my - r_), (mx + r_, my + r_), RED, 7, na * xa)
                    line(cv, (mx - r_, my + r_), (mx + r_, my - r_), RED, 7, na * xa)
    # NO HUMAN JUDGMENT
    ha = eo(prog(t, V(A['insani']) - 0.1, V(A['insani']) + 0.35)) * ga
    if ha > 0.01:
        dim_band(cv, 800, 980, 0.0)
        draw_text(cv, 'WITHOUT HUMAN JUDGMENT', 'Black', 70, WHITE, W / 2, 880, ha, 'c', dy=(1 - ha) * 20)
        ul = eo(prog(t, V(A['insani']) + 0.2, V(A['insani']) + 0.8))
        rrect(cv, (W / 2 - 500 * ul, 935, W / 2 + 500 * ul, 941), 3, fill=ACC, a=ha)
    # IMPOSSIBLE stamp
    st = V(A['impossible'])
    if t >= st - 0.02:
        sp = back(prog(t, st, st + 0.22))
        sz = 175
        im, pad, wd = T('IMPOSSIBLE', 'Black', sz, RED, 6, False)
        bw, bh = wd + 90, int(sz * 1.45)
        canv = Image.new('RGBA', (bw + 20, bh + 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(canv)
        d.rounded_rectangle((10, 10, bw + 9, bh + 9), 18, outline=RED + (255,), width=10, fill=(10, 12, 26, 210))
        canv.alpha_composite(im, (int(10 + bw / 2 - im.width / 2), int(10 + bh / 2 - im.height / 2)))
        s2 = 1.8 - 0.8 * sp
        canv = canv.resize((int(canv.width * s2), int(canv.height * s2)), Image.BICUBIC).rotate(-7, expand=True, resample=Image.BICUBIC)
        paste(cv, canv, W / 2 - canv.width / 2, 470 - canv.height / 2, ga * clamp(sp * 1.5))

def render(t, cards, A, S):
    """Return RGBA PIL image or None if empty."""
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    title_card(cv, t)
    swap_anim(cv, t, A)
    costly2(cv, t, A)
    workslop(cv, t, A)
    doc_scene(cv, t, A)
    y2026(cv, t, A)
    for k, (cd, cinfo) in enumerate(zip(cards, S['cards'])):
        cd.draw(cv, t, cinfo['t_in'], cinfo['t_out'])
        counter(cv, t, cinfo['p_in'], cinfo['c0'], cinfo['land'], cinfo['p_out'], cinfo['val'], cinfo['over'], cinfo['caption'], cinfo['source'])
    diagram(cv, t, A)
    return cv
