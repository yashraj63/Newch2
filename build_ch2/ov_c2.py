"""Ch2 overlay: Capital Allocation - The 10-Minute Economy. Times = ElevenLabs Scribe word times via V()."""
import sys, math
sys.path.insert(0, '/home/claude/build'); sys.path.insert(0, '/home/claude/build_c1'); sys.path.insert(0, '/home/claude/build_c2')
from PIL import Image
from ov import (W, H, FPS, ACC, WHITE, GRAY, GREEN, RED, clamp, prog, eo, eio, back, win, paste, T, draw_text, line, pill)
from ov3 import Card, blank
from ov_c1 import dt, lower, two, panel, bar_row, rrect, SLATE, CX
from cfg_c2 import V, OFF, TOTAL
N = '/home/claude/newch2/'

def title_card(cv, t):
    a = min(prog(t, 0.05, 0.4), 1 - prog(t, 1.1, 1.48))
    if a <= 0: return
    sl = (1 - eo(prog(t, 0.05, 0.6))) * 14
    dt(cv, 'CHAPTER 2', 'SemiBold', 30, ACC, W / 2, 264 + sl, a, sp=12)
    dt(cv, 'CAPITAL ALLOCATION', 'ExtraBold', 124, WHITE, W / 2, 392 + sl, a)
    lw = 760 * eo(prog(t, 0.2, 0.75))
    if lw > 1: rrect(cv, (W / 2 - lw / 2, 549, W / 2 + lw / 2, 555), 2, fill=ACC, a=a)
    dt(cv, 'THE 10-MINUTE ECONOMY', 'SemiBold', 36, GRAY, W / 2, 604 + sl, a * eo(prog(t, 0.35, 0.8)), sp=12)

def pl(cv, t, a0, a1, cx, cy, txt, size=44, fill=SLATE, tc=WHITE, ga=1.0):
    t0, t1 = V(a0), V(a1)
    if not (t0 - 0.05 <= t <= t1 + 0.5): return
    g = win(t, t0, t1, 0.15, 0.4) * ga
    p = back(prog(t, t0, t0 + 0.4))
    if p > 0.02: pill(cv, cx, cy, txt, size, fill, tc, g, scale=p)

def cnt(t, c0, land): return eio(prog(t, V(c0), V(land)))
def popf(t, land): return 1 + 0.05 * math.sin(clamp((t - V(land)) / 0.35) * math.pi) if t >= V(land) else 1
def bigtxt(cv, t, txt, wt, size, col, x, y, a, land=None):
    im, pad, wd = T(txt, wt, size, col, 0, False)
    pf = popf(t, land) if land else 1
    if pf != 1: im = im.resize((int(im.width * pf), int(im.height * pf)), Image.BICUBIC)
    paste(cv, im, x - im.width / 2, y - im.height / 2, a)

# ---------------- 0-7: three platforms, ~200 crore orders  (clip bg)
OR = [dict(name='BLINKIT', val=91.66, a=2.6, g0=3.0, g1=4.7, hl=True),
      dict(name='ZEPTO', val=64.02, a=3.1, g0=3.6, g1=5.1, hl=True),
      dict(name='SWIGGY INSTAMART', val=41.22, a=3.6, g0=4.0, g1=5.5, hl=True)]
def s_orders(cv, t, A):
    two(cv, t, 0.2, 2.4, "INDIA'S QUICK COMMERCE", 'TOP 3 PLATFORMS', 440, 600, 104, d2=1.1)
    t0, t1 = V(2.4), V(7.0)
    if not (t0 <= t <= t1 + 0.5): return
    ga = win(t, t0, t1, 0.35, 0.45)
    dt(cv, 'FY26 ORDERS DELIVERED (CRORE)', 'SemiBold', 26, ACC, 800, 190, ga * eo(prog(t, t0, t0 + 0.5)), 'l', sp=5)
    for r, y in zip(OR, [270, 400, 530]):
        bar_row(cv, t, y, 800, 780, 100, r, ga, h=70, lab_size=34, val_fmt=lambda v: f'{v:.1f}')
    cp = cnt(t, 4.98, 6.3)
    if t >= V(4.9):
        a = eo(prog(t, V(4.9), V(5.3))) * ga
        bigtxt(cv, t, f'~{200 * cp:.0f} CRORE ORDERS', 'Black', 112, WHITE, W / 2, 790, a, 6.3)
        dt(cv, 'COMBINED  ·  1.97 BILLION', 'SemiBold', 26, GRAY, W / 2, 880, a, sp=6)
    lower(cv, t, 2.4, 7.0, 'ZEPTO UDRHP  |  ETERNAL & SWIGGY FILINGS (FY26)', 1010)

# ---------------- 7-16: scale is not profit (navy bg)
def s_scale(cv, t, A):
    two(cv, t, 7.3, 13.4, 'BIG SCALE', 'NOT PROFITABLE ORDERS', 470, 620, 124, d2=2.6)
    two(cv, t, 13.6, 16.1, 'CAPITAL ALLOCATION', 'THE REAL STORY', 470, 620, 112, d2=1.5)

# ---------------- 16-27: loss per order (navy bg)
PO = [dict(name='BLINKIT', val=3, a=18.48, g0=20.82, g1=21.6, hl=False),
      dict(name='ZEPTO', val=78, a=21.82, g0=22.72, g1=23.7, hl=True),
      dict(name='SWIGGY INSTAMART', val=85, a=24.12, g0=25.66, g1=26.6, hl=True)]
def s_perorder(cv, t, A):
    t0, t1 = V(16.3), V(27.0)
    if not (t0 <= t <= t1 + 0.5): return
    ga = win(t, t0, t1, 0.4, 0.45)
    dt(cv, 'ADJUSTED EBITDA LOSS PER ORDER  ·  FY26', 'SemiBold', 26, ACC, 620, 150, ga * eo(prog(t, t0 + 0.1, t0 + 0.6)), 'l', sp=5)
    for r, y in zip(PO, [330, 520, 710]):
        bar_row(cv, t, y, 640, 1000, 85, r, ga, h=70, lab_size=38, val_fmt=lambda v: f'-₹{v:.0f}', ac=RED)
    lower(cv, t, 16.3, 27.0, 'ZEPTO UDRHP  |  ETERNAL & SWIGGY FILINGS (FY26)', 1010)

# ---------------- 27-38.5: Blinkit profit (clip bg + card)
B1 = dict(c0=V(29.0), land=V(30.5)); B2 = dict(c0=V(34.6), land=V(36.0))
def s_blinkit(cv, t, A):
    A['eternal'].draw(cv, t, V(27.3), V(38.4))
    panel(cv, t, V(28.6), V(34.3), B1['c0'], B1['land'], 'BLINKIT  ·  DARK STORES', lambda p: f'{2751 * p:,.0f}', ['DARK STORES'], 'MINT  ·  21 OCT 2026', size=190, y_big=330)
    panel(cv, t, V(34.4), V(38.4), B2['c0'], B2['land'], 'ADJUSTED EBITDA PROFIT  ·  Q2 FY27', lambda p: f'₹{184 * p:.0f} CR', ['BLINKIT'], 'MINT  ·  21 OCT 2026', size=170, y_big=330)

# ---------------- 38.5-59.6: Zepto (navy bg)
ZR = dict(name='REVENUE', val=22624, a=41.98, g0=44.3, g1=46.0, hl=True)
ZL = dict(name='NET LOSS', val=5905, a=47.28, g0=48.3, g1=49.9, hl=True)
def s_zepto(cv, t, A):
    two(cv, t, 38.65, 40.8, 'BUT ZEPTO', 'IS DIFFERENT', 470, 620, 130, d2=0.9)
    t0, t1 = V(40.9), V(50.5)
    if t0 <= t <= t1 + 0.5:
        ga = win(t, t0, t1, 0.35, 0.45)
        dt(cv, 'ZEPTO  ·  FY26 (₹ CRORE)', 'SemiBold', 28, ACC, 560, 190, ga * eo(prog(t, t0 + 0.1, t0 + 0.6)), 'l', sp=6)
        bar_row(cv, t, 380, 620, 900, 22624, ZR, ga, h=90, lab_size=40, val_fmt=lambda v: f'{v:,.0f}')
        bar_row(cv, t, 600, 620, 900, 22624, ZL, ga, h=90, lab_size=40, val_fmt=lambda v: f'{v:,.0f}', ac=RED)
        pl(cv, t, 42.9, 50.4, 1520, 290, '+104% YoY', 40, ACC, WHITE)
    t2, t3 = V(50.6), V(59.6)
    if t2 <= t <= t3 + 0.5:
        ga = win(t, t2, t3, 0.35, 0.45)
        dt(cv, 'ZEPTO  ·  PRE-IPO VALUATION', 'SemiBold', 28, ACC, W / 2, 190, ga * eo(prog(t, t2 + 0.1, t2 + 0.6)), sp=6)
        pl(cv, t, 51.14, 59.5, W / 2, 300, 'IPO POSTPONED', 46, RED, WHITE)
        a1 = eo(prog(t, V(54.5), V(55.4))) * ga
        c1 = cnt(t, 55.34, 56.3)
        if a1 > 0.01:
            bigtxt(cv, t, f'${7.0 * c1:.1f}B', 'Black', 190, WHITE, 620, 560, a1, 56.3)
            dt(cv, 'PEAK VALUATION  ·  OCT 2025', 'SemiBold', 26, GRAY, 620, 690, a1, sp=3)
        la = eio(prog(t, V(56.4), V(57.4)))
        if la > 0.01: line(cv, (860, 560), (860 + 280 * la, 560), GRAY, 8, ga)
        a2 = eo(prog(t, V(57.3), V(57.9))) * ga
        c2 = cnt(t, 57.52, 58.5)
        if a2 > 0.01:
            bigtxt(cv, t, f'${4.5 * c2:.1f}B', 'Black', 190, ACC, 1300, 560, a2, 58.5)
            dt(cv, 'PROPOSED PRE-IPO', 'SemiBold', 26, GRAY, 1300, 690, a2, sp=3)
        pl(cv, t, 58.9, 59.5, W / 2, 830, '-36% DROP', 46, RED, WHITE)
    lower(cv, t, 41.0, 59.5, 'ZEPTO UDRHP (FY26)  |  BUSINESS STANDARD  |  FORTUNE INDIA (2026)', 1010)

# ---------------- 59.6-66.2: Instamart loss (clip bg + card)
IM = dict(c0=V(64.5), land=V(65.6))
def s_instamart(cv, t, A):
    A['swiggy'].draw(cv, t, V(59.9), V(66.1))
    panel(cv, t, V(62.8), V(66.1), IM['c0'], IM['land'], 'SWIGGY INSTAMART  ·  Q2 FY27', lambda p: f'-₹{895 * p:.0f} CR', ['ADJUSTED EBITDA LOSS'], 'MINT  ·  22 OCT 2026', size=170, y_big=330)

# ---------------- 66.2-76.4: where is the money going (clip bg)
def s_where(cv, t, A):
    two(cv, t, 66.35, 69.2, 'WHERE IS THE MONEY', 'GOING?', 440, 590, 118, d2=1.7)
    pl(cv, t, 69.5, 76.3, W / 2, 740, 'CONSUMERS: CONVENIENCE & COMPETITIVE PRICES', 40)
    pl(cv, t, 72.8, 76.3, W / 2, 870, 'BRANDS: A NEW PLATFORM TO PROMOTE', 40, ACC, WHITE)

# ---------------- 76.4-85.6: Zepto ads (navy bg + card)
AD1 = dict(c0=V(78.86), land=V(80.1)); AD2 = dict(c0=V(83.1), land=V(84.3))
def s_ads(cv, t, A):
    A['ad'].draw(cv, t, V(76.6), V(85.5))
    panel(cv, t, V(78.4), V(82.6), AD1['c0'], AD1['land'], 'ZEPTO ADVERTISING REVENUE  ·  FY26', lambda p: f'₹{1636 * p:,.0f} CR', ['+151% YEAR-ON-YEAR'], 'MONEYCONTROL  ·  9 JUN 2026', size=130, y_big=330)
    panel(cv, t, V(82.7), V(85.5), AD2['c0'], AD2['land'], 'BRANDS ON ZEPTO ADS', lambda p: f'{2400 * p:,.0f}+', ['BRANDS ON THE PLATFORM'], 'MONEYCONTROL  ·  9 JUN 2026', size=170, y_big=330)

# ---------------- 85.6-92.8: where cash goes (clip bg)
def s_cash(cv, t, A):
    t0, t1 = V(85.7), V(92.8)
    if t0 <= t <= t1 + 0.5:
        ga = win(t, t0, t1, 0.3, 0.45)
        dt(cv, 'WHERE ELSE THE CASH GOES', 'SemiBold', 30, ACC, W / 2, 330, ga * eo(prog(t, t0, t0 + 0.5)), sp=8)
    pl(cv, t, 88.46, 92.7, 560, 520, 'DARK-STORE RENT', 48)
    pl(cv, t, 88.98, 92.7, 1360, 520, 'TECHNOLOGY', 48)
    pl(cv, t, 89.86, 92.7, 560, 680, 'LOGISTICS', 48)
    pl(cv, t, 90.86, 92.7, 1360, 680, 'DAILY OPERATIONS', 48)

# ---------------- 92.8-99.7: Zepto dark stores (navy bg)
DS = [('MAR 2024', 337, 93.0, 93.4), ('MAR 2025', 1029, 93.6, 94.4), ('MAR 2026', 1139, 94.54, 96.5)]
def s_stores(cv, t, A):
    t0, t1 = V(92.8), V(99.7)
    if not (t0 <= t <= t1 + 0.5): return
    ga = win(t, t0, t1, 0.4, 0.45)
    dt(cv, 'ZEPTO  ·  LEASED DARK STORES', 'SemiBold', 28, ACC, W / 2, 150, ga * eo(prog(t, t0 + 0.1, t0 + 0.6)), sp=6)
    base, maxh = 900, 520
    for (lab, v, a0, g1), cx in zip(DS, (620, 960, 1300)):
        a = eo(prog(t, V(a0), V(a0) + 0.4)) * ga
        if a <= 0.01: continue
        gp = eio(prog(t, V(a0 + 0.2), V(g1 + 0.4)))
        h = max(8, maxh * v / 1139 * gp)
        last = lab == 'MAR 2026'
        rrect(cv, (cx - 110, base - h, cx + 110, base), 10, fill=ACC if last else (150, 158, 176), a=a)
        dt(cv, f'{v * gp:,.0f}', 'Black', 64, WHITE, cx, base - h - 46, a * (0.35 + 0.65 * gp))
        dt(cv, lab, 'SemiBold', 30, GRAY if not last else WHITE, cx, base + 44, a, sp=4)
    pl(cv, t, 96.5, 99.6, W / 2, 250, '+238% IN 2 YEARS', 40, ACC, WHITE)
    pl(cv, t, 97.7, 99.6, 1500, 1010, '100% LEASED PROPERTIES', 32)
    lower(cv, t, 93.0, 99.6, 'ZEPTO UDRHP-I  |  SEBI FILING (JUN 2026)', 1010)

# ---------------- 99.7-103.2: the workforce reality (rider clip)
def s_reality(cv, t, A):
    two(cv, t, 99.9, 103.0, 'BEHIND THE GROWTH', 'THE WORKFORCE REALITY', 470, 610, 108, d2=1.4)

# ---------------- 103.2-116: gig workforce (clip bg + card)
G1 = dict(c0=V(108.96), land=V(110.8)); G2 = dict(c0=V(112.0), land=V(113.2))
def s_gig(cv, t, A):
    A['gig'].draw(cv, t, V(103.3), V(115.9))
    panel(cv, t, V(108.2), V(111.2), G1['c0'], G1['land'], "INDIA'S GIG WORKFORCE  ·  FY25", lambda p: f'{1.2 * p:.1f} CRORE', ['UP FROM 77 LAKH IN FY21', '+55%'], 'ECONOMIC SURVEY 2025-26', size=150, y_big=330)
    panel(cv, t, V(111.3), V(115.9), G2['c0'], G2['land'], 'OF GIG WORKERS EARN', lambda p: f'{40 * p:.0f}%', ['BELOW ₹15,000 / MONTH'], 'ECONOMIC SURVEY 2025-26', grid=0.40, size=190, y_big=300)

# ---------------- 116-125.8: good or bad (parcel clip)
def s_goodbad(cv, t, A):
    two(cv, t, 116.2, 119.4, 'THE QUESTION IS NOT', 'GOOD OR BAD', 400, 540, 112, d2=2.0)
    pl(cv, t, 119.78, 125.7, W / 2, 700, 'CONVENIENCE', 46)
    pl(cv, t, 121.4, 125.7, W / 2, 810, 'NEW BUSINESS OPPORTUNITIES', 46)
    pl(cv, t, 123.5, 125.7, W / 2, 920, 'CHANGED CONSUMER EXPECTATIONS', 46, ACC, WHITE)

# ---------------- 125.8-end: the bigger question (navy bg)
def s_close(cv, t, A):
    t0, t1 = V(125.95), V(135.4)
    if not (t0 <= t <= t1 + 0.6): return
    ga = win(t, t0, t1, 0.3, 0.6)
    dt(cv, 'THE BIGGER QUESTION', 'Black', 92, WHITE, W / 2, 230, eo(prog(t, t0, t0 + 0.4)) * ga, dy=(1 - eo(prog(t, t0, t0 + 0.4))) * 24)
    a2 = eo(prog(t, V(127.6), V(128.0))) * ga
    dt(cv, 'WHERE DOES INDIA INVEST?', 'Black', 92, ACC, W / 2, 340, a2, dy=(1 - eo(prog(t, V(127.6), V(128.1)))) * 24)
    cxs = (480, 960, 1440)
    for (txt, a0), cx in zip((('CAPITAL', 128.5), ('TALENT', 129.22), ('ENTREPRENEURIAL POTENTIAL', 129.98)), cxs):
        p = back(prog(t, V(a0), V(a0) + 0.4))
        if p > 0.02: pill(cv, cx if cx != 1440 else 1440, 600, txt, 34 if cx == 1440 else 46, SLATE, WHITE, ga, scale=p)
    la = eo(prog(t, V(131.3), V(132.3)))
    if la > 0.01:
        for cx in cxs: line(cv, (cx, 660), (cx + (960 - cx) * la * 0.999, 660 + 150 * la), GRAY, 5, ga)
    ec = back(prog(t, V(132.28), V(132.7)))
    if ec > 0.02: pill(cv, 960, 860, 'WHICH DIRECTION?', 56, ACC, WHITE, ga, scale=ec)

def load():
    c = lambda f, w: Card(N + f, w)
    return dict(eternal=c('headline_eternal_blinkit_mint.png', 780), swiggy=c('headline_swiggy_instamart_mint(1).png', 780),
                ad=c('headline_zepto_ad_revenue_moneycontrol(1).png', 780), gig=c('headline_gig_workers_moneycontrol(1).png', 780))

def render(t, A):
    cv = blank()
    title_card(cv, t)
    s_orders(cv, t, A); s_scale(cv, t, A); s_perorder(cv, t, A); s_blinkit(cv, t, A); s_zepto(cv, t, A); s_instamart(cv, t, A)
    s_where(cv, t, A); s_ads(cv, t, A); s_cash(cv, t, A); s_stores(cv, t, A); s_reality(cv, t, A); s_gig(cv, t, A); s_goodbad(cv, t, A); s_close(cv, t, A)
    return cv
