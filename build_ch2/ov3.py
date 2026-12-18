"""Chapter 2 v3 overlay: replicates the look/sizes of the original Ch2 (measured from the old render),
with timings taken from the Scribe word timestamps of the final voice."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from ov import (W, H, FPS, OFF, TOTAL, ACC, WHITE, GRAY, GREEN, F, clamp, prog, eo, eio, back, V, win,
                paste, T, draw_text, rrect, line, title_card, scale_alpha)

DARKGRAY = (62, 68, 88)
RED_T = (254, 51, 38)

# ------------------------------------------------------------------ helpers
def blank(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))

def spaced_w(txt, wt, size, sp):
    im, pad, wd = T(txt, wt, size, WHITE, sp, False); return wd

def fit_sp(txt, wt, size, target):
    w0 = spaced_w(txt, wt, size, 0)
    return max(0.0, (target - w0) / max(1, len(txt) - 1))

# ------------------------------------------------------------------ S1: swap animation (kept from v2, plain text)
def swap_anim(cv, t, A):
    t0, t1 = V(A['experienced']) - 0.05, V(8.3)
    tl = V(1.6)
    if not (tl <= t <= t1 + 0.4): return
    gl_ = win(t, tl, t1, 0.35, 0.35)
    draw_text(cv, 'COST-CUTTING', 'SemiBold', 34, (196, 201, 211), W / 2, 450, gl_, 'c', sp=12)
    if t < t0: return
    ga = win(t, t0, t1, 0.3, 0.35)
    ent = eo(prog(t, t0, t0 + 0.45))
    strike = prog(t, V(A['nikaal']) - 0.05, V(A['nikaal']) + 0.4)
    dead = eio(prog(t, V(A['nikaal']) + 0.1, V(A['nikaal']) + 0.5))
    lx0, lx1, cy = 150, 880, 560
    colL = tuple(int(WHITE[i] * (1 - 0.45 * dead) + 120 * 0.45 * dead) for i in range(3))
    rrect(cv, (lx0, cy - 62, lx1, cy + 62), 14, outline=colL, width=5, a=ga * ent * (1 - 0.35 * dead))
    draw_text(cv, 'EXPERIENCED DEVELOPERS', 'ExtraBold', 46, colL, (lx0 + lx1) / 2, cy, ga * ent * (1 - 0.35 * dead), 'c')
    if strike > 0:
        sx = lx0 + 24 + (lx1 - lx0 - 48) * eo(strike)
        line(cv, (lx0 + 24, cy + 4), (sx, cy + 4), ACC, 8, ga)
    ar = eo(prog(t, V(A['ai_prod']) - 0.3, V(A['ai_prod']) + 0.05))
    if ar > 0:
        ax0, ax1 = 910, 910 + 110 * ar
        line(cv, (ax0, cy), (ax1, cy), WHITE, 7, ga)
        if ar > 0.8:
            line(cv, (1020, cy - 22), (1050, cy), WHITE, 7, ga)
            line(cv, (1020, cy + 22), (1050, cy), WHITE, 7, ga)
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

# ------------------------------------------------------------------ "A NEW, COSTLY / PROBLEM"  (plain, 170 px)
def costly(cv, t, A):
    a0, a1 = V(A['nayi']) - 0.25, V(11.5)
    if not (a0 <= t <= a1 + 0.5): return
    ga = win(t, a0, a1, 0.01, 0.45)
    la = eo(prog(t, a0, a0 + 0.5)) * ga
    draw_text(cv, 'A NEW, COSTLY', 'Black', 170, WHITE, W / 2, 388, la, 'c')
    pa = eo(prog(t, V(A['costly']) - 0.2, V(A['costly']) + 0.35)) * ga
    draw_text(cv, 'PROBLEM', 'Black', 170, ACC, W / 2, 582, pa, 'c')

# ------------------------------------------------------------------ AI WORKSLOP (red, cyan + dark-red ghost split)
SUB = '“THE TERM TECH INDUSTRY NOW USES”'
def workslop(cv, t, A):
    t0, t1 = V(A['ai_w']) - 0.05, V(15.3)
    if not (t0 <= t <= t1 + 0.5): return
    ga = win(t, t0, t1, 0.01, 0.45)
    dec = max(0.0, 1 - (t - t0) / 0.5)
    ox = 7 + 17 * dec
    oy = 4 + 4 * dec
    lay = blank()
    draw_text(lay, 'AI WORKSLOP', 'Black', 170, (150, 22, 26), W / 2 - ox, 402, 1.0, 'c')
    draw_text(lay, 'AI WORKSLOP', 'Black', 170, (62, 190, 206), W / 2 + ox, 402 + oy, 1.0, 'c')
    draw_text(lay, 'AI WORKSLOP', 'Black', 170, RED_T, W / 2, 402, 1.0, 'c')
    if dec > 0.4:
        # glitch: horizontal slices jump sideways
        rnd = random.Random(int(t * 30) + 3)
        out = blank()
        y = 300
        while y < 520:
            hh = rnd.randint(24, 60)
            dx = int(rnd.randint(-30, 30) * dec) if rnd.random() < 0.7 else 0
            band = lay.crop((0, y, W, min(520, y + hh)))
            out.paste(band, (dx, y))
            y += hh
        lay = out
    paste(cv, lay, 0, 0, ga)
    # underline (white, grows from the centre) and subtitle
    ul = eo(prog(t, t0 + 0.45, t0 + 1.15))
    if ul > 0.01:
        rrect(cv, (W / 2 - 602 * ul, 532, W / 2 + 602 * ul, 539), 3, fill=WHITE, a=ga)
    sp = fit_sp(SUB, 'SemiBold', 27, 980)
    draw_text(cv, SUB, 'SemiBold', 27, (150, 156, 168), W / 2, 590, ga * eo(prog(t, t0 + 1.2, t0 + 1.7)), 'c', sp=sp)

# ------------------------------------------------------------------ document scene
def _doc(bad):
    w, h = 620, 780
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    body = (236, 238, 243) if not bad else (233, 190, 196)
    head = (46, 52, 68) if not bad else (86, 46, 56)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 18, fill=body + (255,))
    d.rounded_rectangle((0, 0, w - 1, 90), 18, fill=head + (255,))
    d.rectangle((0, 60, w - 1, 90), fill=head + (255,))
    f = F('SemiBold', 22); x = 30
    for ch in 'QUARTERLY PERFORMANCE REVIEW':
        d.text((x, 28), ch, font=f, fill=(238, 240, 244, 255)); x += d.textlength(ch, font=f) + 3.4
    lc = (200, 205, 216) if not bad else (205, 165, 176)
    for yy, ww in ((126, 520), (160, 470), (192, 500), (224, 300)):
        d.rounded_rectangle((30, yy, 30 + ww, yy + 12), 6, fill=lc + (255,))
    bars = [(50, 136, (72, 80, 106)), (154, 176, (74, 82, 108)), (260, 156, (64, 70, 98)), (364, 212, (58, 64, 92)), (470, 238, (58, 160, 118))]
    if bad: bars = [(50, 136, (116, 72, 96)), (154, 176, (112, 70, 94)), (260, 156, (104, 64, 90)), (364, 212, (96, 58, 84)), (470, 238, (104, 130, 104))]
    for bx, bh, col in bars:
        d.rounded_rectangle((bx, 470 - bh, bx + 70, 470), 6, fill=col + (255,))
    d.line((40, 472, 580, 472), fill=((190, 195, 208) if not bad else (190, 150, 160)) + (255,), width=3)
    for yy, ww in ((526, 520), (560, 480), (594, 510), (630, 420), (664, 260)):
        d.rounded_rectangle((30, yy, 30 + ww, yy + 12), 6, fill=lc + (255,))
    cx, cy = 506, 690
    d.ellipse((cx - 44, cy - 44, cx + 44, cy + 44), fill=(52, 170, 120, 255))
    d.line((cx - 20, cy + 1, cx - 6, cy + 16, cx + 22, cy - 16), fill=(255, 255, 255, 255), width=9, joint='curve')
    # gentle diagonal shine
    sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon([(250, 0), (330, 0), (150, h), (70, h)], fill=(255, 255, 255, 14))
    mask = Image.new('L', (w, h), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), 18, fill=255)
    sh.putalpha(ImageChopsMul(sh.split()[3], mask))
    im.alpha_composite(sh)
    return im

def ImageChopsMul(a, b):
    from PIL import ImageChops
    return ImageChops.multiply(a, b)

RED_LINE = [(600, 40), (560, 110), (520, 180), (470, 250), (410, 320), (350, 380), (300, 455), (250, 520), (190, 590), (120, 640), (70, 680), (10, 760)]
TICKS = [(350, 380, 410, 420), (250, 520, 305, 560), (120, 640, 175, 676)]
_DOC = {}
def doc_img(bad_k, line_p):
    key = (round(bad_k, 2), round(line_p, 2))
    ok, bad = _DOC.setdefault('ok', _doc(False)), _DOC.setdefault('bad', _doc(True))
    im = Image.blend(ok, bad, bad_k) if bad_k > 0.001 else ok.copy()
    if line_p > 0:
        d = ImageDraw.Draw(im)
        n = len(RED_LINE) - 1
        pos = line_p * n
        pts = [RED_LINE[0]]
        for i in range(n):
            if pos >= i + 1: pts.append(RED_LINE[i + 1])
            elif pos > i:
                a, b = RED_LINE[i], RED_LINE[i + 1]; f = pos - i
                pts.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
        if len(pts) >= 2: d.line(pts, fill=(232, 56, 44, 255), width=8, joint='curve')
        # ticks along the way
        for (x0, y0, x1, y1) in TICKS:
            # tick is drawn once the line has passed its start
            idx = min(range(len(RED_LINE)), key=lambda k: abs(RED_LINE[k][0] - x0) + abs(RED_LINE[k][1] - y0))
            if pos >= idx + 0.3: d.line((x0, y0, x1, y1), fill=(232, 56, 44, 255), width=6)
    return im

def pill_w(cv, cx, cy, txt, w_, fill, a, sc=1.0, size=40):
    h_ = 84
    im = Image.new('RGBA', (w_ + 8, h_ + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((4, 4, w_ + 3, h_ + 3), h_ // 2, fill=fill + (255,))
    sp = 3
    tx, pad, wd = T(txt, 'ExtraBold', size, WHITE, sp, False)
    im.alpha_composite(tx, (int(4 + w_ / 2 - tx.width / 2), int(4 + h_ / 2 - tx.height / 2)))
    if sc != 1.0: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
    paste(cv, im, cx - im.width / 2, cy - im.height / 2, a)

SRC_TXT = 'TERM COINED BY STANFORD SOCIAL MEDIA LAB + BETTERUP LABS  ·  HARVARD BUSINESS REVIEW  ·  22 SEP 2025'
def doc_scene(cv, t, A):
    t0, t1 = V(15.4), V(29.1)
    if not (t0 <= t <= t1 + 0.5): return
    ga = win(t, t0, t1, 0.4, 0.45)
    ent = eo(prog(t, t0, t0 + 0.6))
    line_p = eio(prog(t, V(A['line0']), V(A['line0']) + 1.1))
    bad_k = eio(prog(t, V(A['factually']) - 0.1, V(A['factually']) + 0.45))
    doc = doc_img(bad_k, line_p)
    ang = -3.6 * bad_k
    if ang != 0:
        doc = doc.rotate(ang, resample=Image.BICUBIC, expand=True)
    cx = 960 + 12 * bad_k
    cy = 520 + (1 - ent) * 40
    paste(cv, doc, cx - doc.width / 2, cy - doc.height / 2, ga * ent)
    sp = fit_sp(SRC_TXT, 'SemiBold', 20, 1508)
    draw_text(cv, SRC_TXT, 'SemiBold', 20, ACC, W / 2, 954, ga * eo(prog(t, t0 + 0.5, t0 + 1.0)), 'c', sp=sp)
    def tag(txt, cx_, cy_, w_, ta, fill):
        a = ga * eo(prog(t, ta, ta + 0.25))
        if a > 0.01: pill_w(cv, cx_, cy_, txt, w_, fill, a, 0.88 + 0.12 * back(prog(t, ta, ta + 0.35)))
    tag('LOW-QUALITY', 338, 313, 456, V(A['low']) - 0.15, DARKGRAY)
    tag('SUPERFICIAL', 317, 433, 414, V(A['superf']) - 0.15, DARKGRAY)
    tag('LOOKS POLISHED', 1621, 313, 522, V(A['polished']) - 0.15, GREEN)
    tag('FACTUALLY WRONG', 1605, 433, 570, V(A['factually']) - 0.05, ACC)
    tag('NO LOGIC', 1523, 553, 326, V(A['logic']) - 0.1, ACC)

# ------------------------------------------------------------------ 2026
def y2026(cv, t, A):
    t0, t1 = V(A['y2026a']) - 0.15, V(34.1)
    if not (t0 <= t <= t1 + 0.5): return
    ga = win(t, t0, t1, 0.01, 0.45)
    a1 = eo(prog(t, t0, t0 + 0.5)) * ga
    draw_text(cv, '2026:', 'Black', 128, WHITE, 956, 414, a1, 'c')
    a2 = eo(prog(t, V(A['aur_bhi']) - 0.3, V(A['aur_bhi']) + 0.3)) * ga
    draw_text(cv, 'EVEN MORE DANGEROUS', 'Black', 128, ACC, 960, 556, a2, 'c')

# ------------------------------------------------------------------ "THE PROBLEM IS BIGGER THAN CODE"
def problem(cv, t, A):
    t0, t1 = V(A['prob_in']), V(A['prob_out'])
    if not (t0 <= t <= t1 + 0.5): return
    ga = win(t, t0, t1, 0.01, 0.45)
    draw_text(cv, 'THE PROBLEM IS', 'Black', 158, WHITE, 960, 400, eo(prog(t, t0, t0 + 0.5)) * ga, 'c')
    draw_text(cv, 'BIGGER THAN CODE', 'Black', 158, ACC, 960, 577, eo(prog(t, t0 + 0.25, t0 + 0.75)) * ga, 'c')

# ------------------------------------------------------------------ source card (wipe reveal) + counter panel
class Card:
    def __init__(self, fn, width=1000):
        im = Image.open(fn).convert('RGBA'); im = im.crop(im.getbbox())
        sc = width / im.width
        self.im = im.resize((width, int(im.height * sc)), Image.LANCZOS)
        a = np.array(self.im); lum = a[..., :3].max(axis=2)
        mask = (a[..., 3] > 60) & (lum > 160)
        colfrac = mask[:, :60].mean(axis=0)
        bw = 0
        for x in range(60):
            if colfrac[x] > 0.6: bw = x + 1
            elif bw: break
        self.bw = max(bw, 6) + 2
        rows = mask[:, 40:].any(axis=1)
        bands, s = [], None
        for y, v in enumerate(rows):
            if v and s is None: s = y
            if (not v) and s is not None: bands.append([s, y]); s = None
        if s is not None: bands.append([s, len(rows)])
        merged = []
        for b in bands:
            if merged and b[0] - merged[-1][1] < 10: merged[-1][1] = b[1]
            else: merged.append(b)
        h = self.im.height
        merged[0][0] = 0; merged[-1][1] = h
        for i in range(len(merged) - 1):
            mid = (merged[i][1] + merged[i + 1][0]) // 2
            merged[i][1] = mid; merged[i + 1][0] = mid
        self.bands = merged

    def draw(self, cv, t, t_in, t_out, x=96):
        if t < t_in or t > t_out + 0.5: return
        h = self.im.height; y0 = (H - h) // 2
        ga = 1 - eio(prog(t, t_out, t_out + 0.4))
        bar = self.im.crop((0, 0, self.bw, h))
        paste(cv, bar, x, y0, ga * eo(prog(t, t_in, t_in + 0.3)))
        rest_w = self.im.width - self.bw
        for i, (r0, r1) in enumerate(self.bands):
            ta = t_in + 0.2 + 0.2 * i
            wp = eio(prog(t, ta, ta + 0.6))
            if wp <= 0.005: continue
            cw = max(1, int(rest_w * wp))
            seg = self.im.crop((self.bw, r0, self.bw + cw, r1))
            paste(cv, seg, x + self.bw, y0 + r0, ga)

CX = 1515
def counter(cv, t, c):
    t_in, t_out = c['p_in'], c['p_out']
    if t < t_in or t > t_out + 0.5: return
    ga = eo(prog(t, t_in + 0.25, t_in + 0.7)) * (1 - eio(prog(t, t_out, t_out + 0.4)))
    cp = prog(t, c['c0'], c['land'])
    val = c['val']
    cur = val * eio(cp)
    n_int = int(cur); frac = cur - n_int
    if c['over']:
        draw_text(cv, c['over'], 'SemiBold', 28, ACC, CX, 140, ga, 'c', sp=12)
    pop = 1 + 0.05 * math.sin(clamp((t - c['land']) / 0.35) * math.pi) if t >= c['land'] else 1
    im, pad, wd = T(f'{int(round(cur))}%', 'ExtraBold', 203, WHITE, 0, False)
    if pop != 1: im = im.resize((int(im.width * pop), int(im.height * pop)), Image.BICUBIC)
    paste(cv, im, CX - im.width / 2, 290 - im.height / 2, ga)
    ul = eo(prog(t, t_in + 0.3, t_in + 0.9))
    rrect(cv, (CX - 245 * ul, 402, CX + 245 * ul, 410), 3, fill=ACC, a=ga)
    grid = Image.new('RGBA', (360, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(grid)
    for i in range(100):
        r_, c_ = i // 10, i % 10
        px, py = 30 + c_ * 30, 30 + r_ * 30
        if i < n_int: col, rad = ACC, 10
        elif i == n_int and frac > 0.02: col = tuple(int(70 + (ACC[k] - 70 + 0) * frac) if k == 0 else int([0, 76, 90][k] + (ACC[k] - [0, 76, 90][k]) * frac) for k in range(3)); rad = 10
        else: col, rad = (70, 76, 90), 9
        d.ellipse((px - rad, py - rad, px + rad, py + rad), fill=col + (255,))
    paste(cv, grid, 1379 - 30, 454 - 30, ga)
    y = 796
    for ln in c['caption']:
        draw_text(cv, ln, 'Medium', 34, WHITE, CX, y, ga * 0.92, 'c'); y += 50
    sy = 796 + 50 * (len(c['caption']) - 1) + 62
    sp = 2
    draw_text(cv, c['source'], 'SemiBold', 20, ACC, CX, sy, ga, 'c', sp=sp)

# ------------------------------------------------------------------ diagram (old Ch2 layout)
NODE_FILL = (44, 50, 68); NODE_LINE = (176, 181, 195)
def node(cv, box, a):
    x0, y0, x1, y1 = box
    rrect(cv, box, 16, fill=NODE_FILL, a=a * 0.78)
    rrect(cv, box, 16, outline=NODE_LINE, width=3, a=a * 0.9)

def dashed(cv, p0, p1, prog_, a, col=(170, 176, 190), wd=3, dash=14, gap=11):
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0); end = L * prog_
    s = 0.0
    while s < end:
        e = min(end, s + dash)
        f0, f1 = s / L, e / L
        line(cv, (x0 + (x1 - x0) * f0, y0 + (y1 - y0) * f0), (x0 + (x1 - x0) * f1, y0 + (y1 - y0) * f1), col, wd, a)
        s += dash + gap

def xmark(cv, cx, cy, a, r=24):
    line(cv, (cx - r, cy - r), (cx + r, cy + r), ACC, 8, a)
    line(cv, (cx - r, cy + r), (cx + r, cy - r), ACC, 8, a)

def diagram(cv, t, A):
    t0, t1 = V(A['d_ai']) - 0.2, V(95.3)
    if not (t0 <= t <= t1 + 0.5): return
    ga = win(t, t0, t1, 0.3, 0.4)
    # AI-WRITTEN
    la = eo(prog(t, V(A['d_ai']) - 0.1, V(A['d_ai']) + 0.35)) * ga
    node(cv, (121, 401, 500, 569), la)
    draw_text(cv, 'AI-WRITTEN', 'ExtraBold', 48, WHITE, 150, 457, la, 'l')
    draw_text(cv, 'BASIC CODE', 'SemiBold', 34, (88, 190, 150), 150, 508, la, 'l', sp=4)
    ck = Image.new('RGBA', (50, 50), (0, 0, 0, 0)); ImageDraw.Draw(ck).line((8, 26, 19, 36, 40, 12), fill=(88, 190, 150, 255), width=5, joint='curve')
    paste(cv, ck, 335, 486, la)
    mids = [('REQUIREMENTS', (741, 192, 1199, 299), V(A['d_req']), (741, 261), (1199, 247)),
            ('ARCHITECTURE', (741, 401, 1199, 508), V(A['d_arch']), (741, 456), (1199, 456)),
            ('BUSINESS LOGIC', (741, 612, 1199, 719), V(A['d_biz']), (741, 653), (1199, 663))]
    ai_pt = (500, 487)
    for txt, box, tn, left_pt, right_pt in mids:
        na = eo(prog(t, tn - 0.1, tn + 0.3)) * ga
        if na > 0.01:
            node(cv, box, na)
            draw_text(cv, txt, 'ExtraBold', 41, WHITE, (box[0] + box[2]) / 2, (box[1] + box[3]) / 2, na, 'c')
            dashed(cv, ai_pt, left_pt, eo(prog(t, tn + 0.05, tn + 0.55)), na)
    # INTEGRATION + connectors + X
    ti = V(A['d_int'])
    ia = eo(prog(t, ti - 0.1, ti + 0.3)) * ga
    if ia > 0.01:
        node(cv, (1421, 361, 1780, 548), ia)
        draw_text(cv, 'INTEGRATION', 'ExtraBold', 41, WHITE, 1600, 455, ia, 'c')
        int_pts = [(1407, 440), (1407, 456), (1407, 473)]
        xs = [(1311, 352), (1311, 455), (1311, 559)]
        for k, (txt, box, tn, lp, rp) in enumerate(mids):
            dashed(cv, rp, int_pts[k], eo(prog(t, ti + 0.1 + 0.1 * k, ti + 0.6 + 0.1 * k)), ia)
            xa = eo(prog(t, V(A['d_x']) + 0.12 * k, V(A['d_x']) + 0.12 * k + 0.25)) * ga
            if xa > 0.01:
                s = 0.6 + 0.4 * back(prog(t, V(A['d_x']) + 0.12 * k, V(A['d_x']) + 0.12 * k + 0.3))
                xmark(cv, xs[k][0], xs[k][1], xa, 24 * s)
    # human icon + solid lines
    th = V(A['d_human'])
    hp = prog(t, th, th + 0.7)
    if hp > 0:
        lw = 8
        for (sx, sy), (ex, ey) in (((439, 569), (891, 797)), ((1480, 548), (1029, 797))):
            line(cv, (sx, sy), (sx + (ex - sx) * eo(hp), sy + (ey - sy) * eo(hp)), (240, 242, 246), lw, ga)
        line(cv, (960, 720), (960, 720 + 33 * eo(hp)), (240, 242, 246), lw, ga)
        ca = back(prog(t, th + 0.25, th + 0.65))
        if ca > 0.02:
            r = 77
            im = Image.new('RGBA', (2 * r + 8, 2 * r + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.ellipse((4, 4, 2 * r + 4, 2 * r + 4), fill=ACC + (255,))
            cx_, cy_ = r + 4, r + 4
            d.ellipse((cx_ - 19, cy_ - 38, cx_ + 19, cy_ + 0), fill=(240, 242, 246, 255))
            d.pieslice((cx_ - 36, cy_ + 8, cx_ + 36, cy_ + 80), 180, 360, fill=(240, 242, 246, 255))
            im = im.resize((max(1, int(im.width * ca)), max(1, int(im.height * ca))), Image.BICUBIC)
            paste(cv, im, 960 - im.width / 2, 831 - im.height / 2, ga)
    # final text
    tt = V(A['d_text'])
    fa = eo(prog(t, tt, tt + 0.4)) * ga
    if fa > 0.01:
        draw_text(cv, 'WITHOUT HUMAN JUDGEMENT: IMPOSSIBLE', 'ExtraBold', 62, ACC, 960, 1023, fa, 'c', sp=1.5, dy=(1 - eo(prog(t, tt, tt + 0.4))) * 18)

def render(t, cards, A, S):
    cv = blank()
    title_card(cv, t)
    swap_anim(cv, t, A)
    costly(cv, t, A)
    workslop(cv, t, A)
    doc_scene(cv, t, A)
    y2026(cv, t, A)
    for cd, c in zip(cards, S['cards']):
        cd.draw(cv, t, c['t_in'], c['t_out'])
        counter(cv, t, c)
    problem(cv, t, A)
    diagram(cv, t, A)
    return cv
