"""Ch1 overlay: India's R&D Gap. All times are ElevenLabs Scribe word times (audio seconds) via V()."""
import sys, math
sys.path.insert(0, '/home/claude/build'); sys.path.insert(0, '/home/claude/build_c1')
import numpy as np
from PIL import Image, ImageDraw
from ov import (W, H, FPS, ACC, WHITE, GRAY, GREEN, RED, clamp, prog, eo, eio, back, win, paste, T,
                draw_text, rrect, line, pill)
from ov3 import Card, blank
import ov as _ov
def rrect(cv, box, r, fill=None, outline=None, width=0, a=1.0):
    if box[2] - box[0] < 4 or box[3] - box[1] < 4: return
    _ov.rrect(cv, box, r, fill=fill, outline=outline, width=width, a=a)
from cfg_c1 import V, OFF, TOTAL

SLATE = (70, 76, 90)
CX = 1515
N = '/home/claude/newch1/'

def dt(cv, txt, wt, size, col, x, y, a=1.0, anchor='c', sp=0, dy=0):
    draw_text(cv, txt, wt, size, col, x, y, a, anchor, sp=sp, shadow=False, dy=dy)

def lower(cv, t, a0, a1, txt, y=1010):
    a = win(t, V(a0), V(a1), 0.4, 0.4)
    if a > 0.01: dt(cv, txt, 'SemiBold', 22, ACC, 110, y, a, 'l', sp=3)

def two(cv, t, a0, a1, l1, l2, y1, y2, size, c1=WHITE, c2=ACC, d2=0.25, x=W / 2, strike=None):
    t0, t1 = V(a0), V(a1)
    if not (t0 - 0.05 <= t <= t1 + 0.5): return
    ga = win(t, t0, t1, 0.2, 0.4)
    dt(cv, l1, 'Black', size, c1, x, y1, eo(prog(t, t0, t0 + 0.4)) * ga, dy=(1 - eo(prog(t, t0, t0 + 0.4))) * 26)
    a2 = eo(prog(t, t0 + d2, t0 + d2 + 0.4)) * ga
    dt(cv, l2, 'Black', size, c2, x, y2, a2, dy=(1 - eo(prog(t, t0 + d2, t0 + d2 + 0.45))) * 26)
    return ga

def vt(a): return V(a)

# ------------------------------------------------------------------ title card (0 -> 1.5 s)
def title_card(cv, t):
    # black card like the earlier chapters: kicker, big title, accent line, grey subtitle (0 -> 1.5 s)
    a = min(prog(t, 0.05, 0.4), 1 - prog(t, 1.1, 1.48))
    if a <= 0: return
    sl = (1 - eo(prog(t, 0.05, 0.6))) * 14
    dt(cv, 'CHAPTER 1', 'SemiBold', 30, ACC, W / 2, 264 + sl, a, sp=12)
    dt(cv, "INDIA'S R&D GAP", 'ExtraBold', 140, WHITE, W / 2, 392 + sl, a)
    lw = 620 * eo(prog(t, 0.2, 0.75))
    if lw > 1: rrect(cv, (W / 2 - lw / 2, 549, W / 2 + lw / 2, 555), 2, fill=ACC, a=a)
    dt(cv, 'THE INNOVATION CHALLENGE', 'SemiBold', 36, GRAY, W / 2, 604 + sl, a * eo(prog(t, 0.35, 0.8)), sp=12)

# ------------------------------------------------------------------ opening
def s_open(cv, t):
    two(cv, t, 1.0, 4.6, 'TECHNOLOGICAL POWER', 'THE BIGGEST INDICATOR', 480, 620, 112, d2=1.9)
    t0, t1 = V(4.8), V(9.0)
    if t0 - 0.05 <= t <= t1 + 0.5:
        ga = win(t, t0, t1, 0.2, 0.4)
        dt(cv, 'RESEARCH & DEVELOPMENT', 'Black', 104, WHITE, W / 2, 440, eo(prog(t, t0, t0 + 0.4)) * ga, dy=(1 - eo(prog(t, t0, t0 + 0.4))) * 26)
        dt(cv, '= R&D', 'Black', 190, ACC, W / 2, 610, eo(prog(t, V(6.6), V(7.5))) * ga)
        p = back(prog(t, V(7.88), V(8.3)))
        if p > 0.02: pill(cv, W / 2, 820, 'INVESTMENT', 52, ACC, WHITE, ga, scale=p)

# ------------------------------------------------------------------ ET card + two panels
def panel(cv, t, t_in, t_out, c0, land, label, mk_big, sub, src=None, grid=None, size=170, y_big=330):
    if t < t_in or t > t_out + 0.5: return
    ga = eo(prog(t, t_in + 0.2, t_in + 0.65)) * (1 - eio(prog(t, t_out, t_out + 0.4)))
    cp = eio(prog(t, c0, land))
    dt(cv, label, 'SemiBold', 26, ACC, CX, 170, ga, sp=8)
    pop = 1 + 0.05 * math.sin(clamp((t - land) / 0.35) * math.pi) if t >= land else 1
    im, pad, wd = T(mk_big(cp), 'ExtraBold', size, WHITE, 0, False)
    if pop != 1: im = im.resize((int(im.width * pop), int(im.height * pop)), Image.BICUBIC)
    paste(cv, im, CX - im.width / 2, y_big - im.height / 2, ga)
    ul = eo(prog(t, t_in + 0.3, t_in + 0.9))
    rrect(cv, (CX - 245 * ul, y_big + 100, CX + 245 * ul, y_big + 108), 3, fill=ACC, a=ga)
    if grid is not None:
        g = Image.new('RGBA', (360, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
        for i in range(100):
            r_, c_ = i // 10, i % 10
            px, py = 30 + c_ * 30, 30 + r_ * 30
            f = clamp(grid * cp * 100 - i) if True else 0
            d.ellipse((px - 10, py - 10, px + 10, py + 10), fill=(70, 76, 90, 255))
            if f > 0:
                rr = 10
                d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=(70, 76, 90, 255))
                col = tuple(int(70 + (ACC[k] - [70, 76, 90][k]) * f) if k == 0 else int([70, 76, 90][k] + (ACC[k] - [70, 76, 90][k]) * f) for k in range(3))
                d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=col + (255,))
        paste(cv, g, CX - 180, y_big + 150, ga)
    y = 800 if grid is not None else y_big + 190
    for ln in sub:
        dt(cv, ln, 'Medium', 36, WHITE, CX, y, ga * 0.92); y += 50
    if src: dt(cv, src, 'SemiBold', 20, ACC, CX, y + 24, ga, sp=2)

P1 = dict(c0=V(13.0), land=V(15.1))
P2 = dict(c0=V(17.7), land=V(19.3))

def s_et(cv, t, A):
    A['et'].draw(cv, t, V(9.2), V(20.4))
    panel(cv, t, V(12.8), V(17.4), P1['c0'], P1['land'], "INDIA'S TOTAL R&D SPEND",
          lambda p: f'₹{2.45 * p:.2f}L Cr'.replace('L Cr', ''), ['LAKH CRORE', 'FY 2023-24'], 'ET GOVERNMENT · 31 JUL 2026', size=190, y_big=330)
    panel(cv, t, V(17.5), V(20.4), P2['c0'], P2['land'], 'AS A SHARE OF GDP',
          lambda p: f'{0.84 * p:.2f}%', ['OF INDIA\'S GDP', 'FY 2023-24'], 'ET GOVERNMENT · 31 JUL 2026', grid=0.0084, size=190, y_big=300)

# ------------------------------------------------------------------ generic horizontal bar rows
def bar_row(cv, t, y, x0, Lmax, vmax, r, ga, h=58, lab_x=None, lab_size=40, val_fmt=None, left_lab=True, ac=ACC):
    ta = V(r['a'])
    if t < ta - 0.05: return
    ent = eo(prog(t, ta, ta + 0.35)) * ga
    gp = eio(prog(t, V(r['g0']), V(r['g1'])))
    L = max(6.0, Lmax * (r['val'] / vmax) * gp)
    col = ac if r.get('hl') else (150, 158, 176)
    if r.get('hl') is False: col = (150, 158, 176)
    if left_lab:
        dt(cv, r.get('lab', r['name']), 'ExtraBold', lab_size, WHITE if r.get('hl') else GRAY, x0 - 26, y + h / 2, ent, 'r')
    rrect(cv, (x0, y, x0 + L, y + h), 8, fill=col, a=ent)
    cur = r['val'] * gp
    s = (val_fmt or (lambda v: f'{v:g}'))(cur)
    dt(cv, s, 'Black', 44, WHITE, x0 + L + 20, y + h / 2, ent * (0.35 + 0.65 * gp), 'l')

GL = [dict(name='INDIA', lab='INDIA (FY 23-24)', val=0.84, a=20.8, g0=20.8, g1=21.4, hl=True),
      dict(name='ISRAEL', lab='ISRAEL (2024)', val=6.76, a=22.98, g0=24.6, g1=25.84),
      dict(name='S. KOREA', lab='S. KOREA (2024)', val=5.13, a=26.12, g0=27.04, g1=28.18),
      dict(name='TAIWAN', lab='TAIWAN (2024)', val=4.10, a=28.38, g0=29.18, g1=30.42),
      dict(name='AMERICA', lab='AMERICA (2024)', val=3.44, a=30.82, g0=31.56, g1=33.08),
      dict(name='CHINA', lab='CHINA (2025)', val=2.80, a=34.86, g0=38.78, g1=40.04)]
FOC = [(0, 'ISRAEL', 22.9, 26.0), (1, 'S. KOREA', 26.0, 28.3), (2, 'TAIWAN', 28.3, 30.8), (3, 'AMERICA', 30.8, 34.6)]

def s_lead(cv, t, A):
    t0, t1 = V(20.8), V(41.0)
    if not (t0 <= t <= t1 + 0.5): return
    ga = win(t, t0, t1, 0.3, 0.45)
    dt(cv, 'R&D SPENDING AS % OF GDP', 'SemiBold', 26, ACC, 1090, 150, ga * eo(prog(t, t0, t0 + 0.5)), 'l', sp=5)
    for i, r in enumerate(GL):
        bar_row(cv, t, 250 + i * 125, 1250, 440, 7.0, r, ga, lab_size=36, val_fmt=lambda v: f'{v:.2f}%')
    for gi, nm, a0, a1 in FOC:
        r = GL[gi + 1]
        ta, tb = V(a0), V(a1)
        if not (ta <= t <= tb + 0.3): continue
        fa = win(t, ta, tb, 0.2, 0.3) * ga
        dt(cv, nm, 'Black', 104, WHITE, 120, 420, fa * eo(prog(t, ta, ta + 0.35)), 'l', dy=(1 - eo(prog(t, ta, ta + 0.4))) * 22)
        gp = eio(prog(t, V(r['g0']), V(r['g1'])))
        dt(cv, f"{r['val'] * gp:.2f}%", 'Black', 210, ACC, 120, 610, fa * (0.4 + 0.6 * gp), 'l')
    A['scmp'].draw(cv, t, V(34.75), V(40.3))
    lower(cv, t, 20.8, 41.0, 'OECD MSTI  |  U.S. NSF (2026)  |  NBS CHINA (2026)', 1010)

# ------------------------------------------------------------------ per capita
PC = [dict(name='INDIA', val=84, a=48.78, g0=51.7, g1=52.62, hl=True),
      dict(name='CHINA', val=649, a=53.42, g0=54.18, g1=55.62),
      dict(name='AMERICA', val=2827, a=56.02, g0=57.24, g1=59.9)]

def s_percap(cv, t, A):
    two(cv, t, 41.1, 45.0, 'PER CAPITA', 'R&D SPENDING', 470, 620, 150, d2=0.5)
    t0, t1 = V(45.1), V(66.4)
    if not (t0 <= t <= t1 + 0.5): return
    ga = win(t, t0, t1, 0.4, 0.45)
    dt(cv, 'R&D SPENDING PER PERSON · 2023 · PPP-ADJUSTED', 'SemiBold', 26, ACC, 560, 150, ga * eo(prog(t, V(46.0), V(46.6))), 'l', sp=4)
    ys = [330, 520, 830]
    for r, y in zip(PC, ys):
        bar_row(cv, t, y, 600, 1060, 2827, r, ga, h=64, lab_size=40, val_fmt=lambda v: f'${v:,.0f}')
    # 7.7x callout
    ta = V(61.86)
    if t >= ta - 0.05:
        ca = eo(prog(t, ta, ta + 0.4)) * ga
        dt(cv, 'CHINA VS INDIA', 'SemiBold', 32, GRAY, 1330, 560, ca, sp=8)
        cp = eio(prog(t, V(63.64), V(64.56)))
        pop = 1 + 0.06 * math.sin(clamp((t - V(64.56)) / 0.35) * math.pi) if t >= V(64.56) else 1
        im, pad, wd = T(f'{7.7 * cp:.1f}×', 'Black', 170, ACC, 0, False)
        if pop != 1: im = im.resize((int(im.width * pop), int(im.height * pop)), Image.BICUBIC)
        paste(cv, im, 1330 - im.width / 2, 650 - im.height / 2, ca)
        ul = eo(prog(t, ta + 0.2, ta + 0.8))
        rrect(cv, (1330 - 220 * ul, 748, 1330 + 220 * ul, 754), 3, fill=ACC, a=ca)
    lower(cv, t, 46.0, 66.0, 'UNESCO UIS  |  DST, GOVT. OF INDIA (2026)', 1010)

# ------------------------------------------------------------------ private companies too
def s_private(cv, t, A):
    two(cv, t, 66.2, 71.2, 'NOT JUST GOVERNMENT', 'PRIVATE COMPANIES TOO', 470, 610, 118, d2=1.8)
    t0, t1 = V(69.5), V(71.2)
    if t0 <= t <= t1 + 0.5:
        ga = win(t, V(66.2), t1, 0.2, 0.4)
        p = back(prog(t, V(69.64), V(70.05)))
        if p > 0.02: pill(cv, W / 2, 790, 'EQUALLY IMPORTANT', 48, ACC, WHITE, ga, scale=p)

# ------------------------------------------------------------------ rings
RINGS = [('OECD AVERAGE', 73.6, 72.76, 74.8, 76.4, 480), ('ISRAEL', 93.0, 78.64, 80.16, 81.18, 960), ('CHINA · 2025', 77.4, 81.8, 85.52, 87.16, 1440)]

def ring(cv, cx, cy, rad, pct, a, col=ACC, w_=34):
    S = 3
    sz = (rad * 2 + w_ * 2 + 20) * S
    im = Image.new('RGBA', (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = sz / 2; r = rad * S
    d.arc((c - r, c - r, c + r, c + r), 0, 360, fill=(70, 76, 90, 255), width=w_ * S)
    if pct > 0.1: d.arc((c - r, c - r, c + r, c + r), -90, -90 + 360 * pct / 100, fill=col + (255,), width=w_ * S)
    im = im.resize((sz // S, sz // S), Image.LANCZOS)
    paste(cv, im, cx - im.width / 2, cy - im.height / 2, a)

def s_rings(cv, t, A):
    t0, t1 = V(71.3), V(88.6)
    if not (t0 <= t <= t1 + 0.5): return
    ga = win(t, t0, t1, 0.4, 0.45)
    dt(cv, "BUSINESS SECTOR'S SHARE OF TOTAL R&D", 'SemiBold', 28, ACC, W / 2, 190, ga * eo(prog(t, t0 + 0.2, t0 + 0.8)), sp=6)
    for nm, v, ta, g0, g1, cx in RINGS:
        a = eo(prog(t, V(ta), V(ta) + 0.4)) * ga
        if a <= 0.01: continue
        cp = eio(prog(t, V(g0), V(g1)))
        ring(cv, cx, 520, 170, v * cp, a)
        pop = 1 + 0.05 * math.sin(clamp((t - V(g1)) / 0.35) * math.pi) if t >= V(g1) else 1
        im, pad, wd = T(f'{v * cp:.1f}%' if nm != 'ISRAEL' else f'~{v * cp:.0f}%', 'Black', 84, WHITE, 0, False)
        if pop != 1: im = im.resize((int(im.width * pop), int(im.height * pop)), Image.BICUBIC)
        paste(cv, im, cx - im.width / 2, 520 - im.height / 2, a)
        dt(cv, nm, 'ExtraBold', 44, WHITE if nm != 'CHINA · 2025' else WHITE, cx, 790, a, sp=2)
    lower(cv, t, 72.0, 88.5, 'OECD MSTI  |  NBS CHINA (2026)', 1010)

# ------------------------------------------------------------------ India: private overtakes government
def s_shift(cv, t, A):
    t0, t1 = V(88.7), V(104.2)
    if not (t0 <= t <= t1 + 0.5): return
    ga = win(t, t0, t1, 0.4, 0.45)
    dt(cv, 'INDIA: WHO FUNDS R&D?', 'SemiBold', 30, ACC, W / 2, 190, ga * eo(prog(t, t0 + 0.1, t0 + 0.7)), sp=8)
    x0, x1, y, h = 260, 1660, 470, 130
    tl = V(96.6); tl1 = V(98.8)
    pct = 44.0 + 7.85 * eio(prog(t, tl, tl1)) if t < tl1 else 51.85
    ba = eo(prog(t, V(89.4), V(90.2))) * ga
    wtot = x1 - x0
    mx = x0 + wtot * 0.5
    xs = x0 + wtot * pct / 100
    if ba > 0.01:
        rrect(cv, (x0, y, xs - 3, y + h), 14, fill=ACC, a=ba)
        rrect(cv, (xs + 3, y, x1, y + h), 14, fill=SLATE, a=ba)
        dt(cv, 'PRIVATE SECTOR', 'ExtraBold', 40, WHITE, x0 + 30, y + h / 2, ba, 'l', sp=3)
        dt(cv, 'GOVERNMENT', 'ExtraBold', 40, WHITE, x1 - 30, y + h / 2, ba, 'r', sp=3)
        mx = x0 + wtot * 0.5
        for yy in range(y - 40, y + h + 40, 22):
            rrect(cv, (mx - 2, yy, mx + 2, yy + 11), 1, fill=GRAY, a=ba * 0.8)
        dt(cv, '50%', 'SemiBold', 26, GRAY, mx, y - 62, ba)
    tc = V(97.6)
    if t >= tc - 0.1:
        p = back(prog(t, tc - 0.1, tc + 0.3))
        pill(cv, mx, y + h + 150, '50% MARK CROSSED', 44, ACC, WHITE, ga * eo(prog(t, tc - 0.1, tc + 0.2)), scale=0.85 + 0.15 * p)
    # landing numbers
    tn = V(100.94)
    if t >= tn - 0.05:
        cp = eio(prog(t, tn, V(102.5)))
        a = eo(prog(t, tn - 0.05, tn + 0.3)) * ga
        pop = 1 + 0.05 * math.sin(clamp((t - V(102.5)) / 0.35) * math.pi) if t >= V(102.5) else 1
        im, pad, wd = T(f'{50 + 1.85 * cp:.2f}%', 'Black', 120, ACC, 0, False)
        if pop != 1: im = im.resize((int(im.width * pop), int(im.height * pop)), Image.BICUBIC)
        paste(cv, im, x0 + (xs - x0) / 2 - im.width / 2, y - 130 - im.height / 2 + 40, a)
        if t >= V(102.5):
            la = eo(prog(t, V(102.5), V(103.0))) * ga
            dt(cv, '₹1.27 LAKH CRORE', 'ExtraBold', 38, WHITE, x0 + (xs - x0) / 2, y + h + 60, la)
            dt(cv, '₹1.18 LAKH CRORE', 'ExtraBold', 38, WHITE, xs + (x1 - xs) / 2, y + h + 60, la)
            dt(cv, '48.15%', 'Black', 60, GRAY, xs + (x1 - xs) / 2, y - 100, la)
    lower(cv, t, 89.0, 104.0, 'DST, GOVT. OF INDIA (2026)  ·  FY 2023-24', 1010)

# ------------------------------------------------------------------ still behind
def s_still(cv, t, A):
    two(cv, t, 104.3, 109.0, 'GLOBAL LEADERS', 'INDIA: STILL FAR BEHIND', 470, 620, 118, d2=0.9)
    two(cv, t, 109.4, 113.4, 'ANOTHER INDICATOR', 'RESEARCHERS', 470, 620, 128, d2=1.7)

# ------------------------------------------------------------------ researchers per million
RS = [dict(name='S. KOREA', lab='S. KOREA (2023)', val=9472, a=115.08, g0=116.52, g1=117.92),
      dict(name='AMERICA', lab='AMERICA (2022)', val=4937, a=118.22, g0=119.08, g1=120.5),
      dict(name='CHINA', lab='CHINA (2023)', val=2107, a=120.94, g0=121.76, g1=122.98),
      dict(name='INDIA', lab='INDIA (2023-24)', val=354, a=125.38, g0=126.76, g1=127.62, hl=True)]

def s_research(cv, t, A):
    t0, t1 = V(113.3), V(130.6)
    if not (t0 <= t <= t1 + 0.5): return
    ga = win(t, t0, t1, 0.4, 0.45)
    dt(cv, 'RESEARCHERS PER 1 MILLION PEOPLE', 'SemiBold', 28, ACC, 700, 160, ga * eo(prog(t, t0 + 0.2, t0 + 0.8)), 'l', sp=5)
    for r, y in zip(RS, [270, 440, 610, 800]):
        bar_row(cv, t, y, 760, 880, 9472, r, ga, h=70, lab_size=34, val_fmt=lambda v: f'{v:,.0f}')
    la = eo(prog(t, V(128.14), V(128.6))) * ga
    dt(cv, 'FULL-TIME EQUIVALENT BASIS', 'SemiBold', 24, GRAY, 760, 915, la, 'l', sp=3)
    for txt, ta, y in (('CHINA: ~6× MORE', 123.9, 745), ('S. KOREA: ~27× MORE', 128.7, 835)):
        p = back(prog(t, V(ta), V(ta) + 0.4))
        if p > 0.02: pill(cv, 1330, y, txt, 38, SLATE, WHITE, ga, scale=p)
    lower(cv, t, 114.0, 130.5, 'UNESCO UIS  |  DST, GOVT. OF INDIA (2026)', 1010)

# ------------------------------------------------------------------ closing
def s_close(cv, t, A):
    t0, t1 = V(130.9), V(142.4)
    if not (t0 <= t <= t1 + 0.6): return
    ga = win(t, t0, t1, 0.3, 0.6)
    dt(cv, 'THE CHALLENGE IS NOT', 'Black', 92, WHITE, W / 2, 230, eo(prog(t, t0, t0 + 0.4)) * ga, dy=(1 - eo(prog(t, t0, t0 + 0.4))) * 24)
    a2 = eo(prog(t, V(132.5), V(132.9))) * ga
    dt(cv, 'A BIGGER R&D BUDGET', 'Black', 92, ACC, W / 2, 340, a2, dy=(1 - eo(prog(t, V(132.5), V(133.0)))) * 24)
    sp_ = eo(prog(t, V(134.04), V(134.5)))
    if sp_ > 0.01:
        wd = T('A BIGGER R&D BUDGET', 'Black', 92, ACC, 0, False)[2]
        line(cv, (W / 2 - wd / 2 - 10, 340), (W / 2 - wd / 2 - 10 + (wd + 20) * sp_, 340), WHITE, 8, ga)
    pa = back(prog(t, V(134.9), V(135.3))); pb = back(prog(t, V(136.04), V(136.45)))
    ec = back(prog(t, V(138.16), V(138.6)))
    for txt, p, cx in (('PRIVATE SECTOR', pa, 560), ('SCIENTIFIC TALENT', pb, 1360)):
        if p > 0.02: pill(cv, cx, 600, txt, 46, SLATE, WHITE, ga, scale=p)
    la = eo(prog(t, V(138.3), V(139.4)))
    if la > 0.01:
        for cx in (560, 1360):
            line(cv, (cx, 660), (cx + (960 - cx) * la * 0.999, 660 + 150 * la), GRAY, 5, ga)
    if ec > 0.02: pill(cv, 960, 860, 'INNOVATION ECOSYSTEM', 56, ACC, WHITE, ga, scale=ec)

def load():
    return dict(et=Card(N + 'headline_rd_spending_etgov_short.png', 760), scmp=Card(N + 'headline_china_rd_scmp.png', 780))

def render(t, A):
    cv = blank()
    title_card(cv, t)
    s_open(cv, t); s_et(cv, t, A); s_lead(cv, t, A); s_percap(cv, t, A); s_private(cv, t, A)
    s_rings(cv, t, A); s_shift(cv, t, A); s_still(cv, t, A); s_research(cv, t, A); s_close(cv, t, A)
    return cv
