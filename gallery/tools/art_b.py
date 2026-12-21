"""작품 11~19."""
import math
import numpy as np
from pixlib import *


# 11. 반딧불 숲 -----------------------------------------------------------
def fireflies():
    W, H, N = 80, 64, 48
    rng = np.random.default_rng(11)
    xx, yy = grid(W, H)
    bg = vgrad(W, H, pal('#040d14', '#06161c', '#0a2224', '#0e2c26'), 0, H)
    fog = fbm(W, H, rng, (16, 8))
    add(bg, qa(np.clip(fog - 0.45, 0, 1) * 0.9 * (yy > 30), 3), hexc('#2a5a50'))
    # 달빛 기둥
    shaft = (np.abs((xx - 50) - (yy - 0) * 0.45) < 4 + yy * 0.08)
    add(bg, qa(shaft * 0.18 * (1 - yy / H), 3), hexc('#a8d8c8'))
    for x, w0, c in ((6, 5, '#081416'), (22, 3, '#0a1a1c'), (36, 2, '#0c1e20'), (58, 4, '#081416'), (72, 6, '#050e10')):
        bg[:, max(0, x - w0 // 2):x + w0 - w0 // 2] = hexc(c)
        bg[:, min(W - 1, x + w0 - w0 // 2)] = hexc('#1a3a36')
    # 고사리와 풀
    grass = np.zeros((H, W), bool)
    blades = []
    for x in range(0, W, 2):
        hgt = int(rng.integers(4, 12))
        blades.append((x, hgt, rng.random()))
    mush = [(14, 59), (47, 60), (65, 58)]
    flies = [(rng.random() * 70 + 5, rng.random() * 40 + 10, rng.random() * 8 + 3, rng.random() * 5 + 2,
              int(rng.integers(1, 3)), int(rng.integers(1, 3)), rng.random(), rng.random(), int(rng.integers(1, 4)), rng.random())
             for _ in range(20)]

    def frame(t):
        img = bg.copy()
        for x0, y0, ax, ay, m1, m2, p1, p2, mb, pb in flies:
            x = x0 + ax * math.sin(TAU * (t * m1 + p1))
            y = y0 + ay * math.sin(TAU * (t * m2 + p2))
            b = max(0.0, math.sin(TAU * (t * mb + pb))) ** 2
            if b > 0.05:
                add(img, qa(radial(W, H, x, y, 4.5) ** 2 * b * 0.9, 4), hexc('#9adf3a'))
                put(img, x, y, hexc('#f4ffc0'), min(1, 0.3 + b))
        img[56:, :] = ramp(np.clip((yy[56:] - 56) / 8, 0, 1), pal('#0a1e16', '#081812', '#06120e'))
        for x, hgt, ph in blades:
            sw = math.sin(TAU * (t + ph)) * 1.0
            for j in range(hgt):
                k = j / hgt
                put(img, x + sw * k, 63 - j, hexc('#1e4a32') if j < hgt - 2 else hexc('#3a7a4a'))
        for mx, my in mush:
            img[my - 2:my, mx - 2:mx + 3] = hexc('#c8a06a')
            img[my:my + 3, mx] = hexc('#e8dcc0')
            put(img, mx - 1, my - 2, hexc('#f0d090'))
        return img

    return dict(id='fireflies', title='반딧불이 숲', fps=12, N=N, fn=frame,
                desc='한여름 밤 숲. 달빛이 비스듬히 들고 반딧불이가 저마다의 박자로 깜빡이며 떠다닙니다.')


# 12. 노을 바다 -----------------------------------------------------------
def sunset_sea():
    W, H, N = 96, 64, 32
    rng = np.random.default_rng(12)
    xx, yy = grid(W, H)
    sky = vgrad(W, H, pal('#24164a', '#4a2366', '#8a3270', '#d0486a', '#f47a4a', '#ffb45a', '#ffd88a'), 0, 39)
    clouds = np.zeros((H, W), bool)
    for cx, cy, w0 in ((20, 12, 16), (62, 8, 20), (82, 18, 12), (40, 22, 14)):
        for k in range(5):
            clouds |= ellipse(W, H, cx + (k - 2) * w0 * 0.22, cy + (abs(k - 2) * 0.6), w0 * 0.3, 1.8 + (2 - abs(k - 2)) * 0.5)
    cloud_lit = clouds & ~np.roll(clouds, -1, 0)
    sea_base = vgrad(W, H, pal('#5a2a5a', '#3a1e4a', '#24143a', '#140c28'), 39, 64)
    birds = [(rng.random() * W, 10 + rng.random() * 14, rng.random()) for _ in range(4)]

    def frame(t):
        img = sky.copy()
        sun = disc(W, H, 48, 35, 10.5)
        sg = ramp(np.clip((yy - 25) / 20, 0, 1), pal('#fff6c8', '#ffe08a', '#ffb45a', '#ff8a4a'))
        add(img, qa(radial(W, H, 48, 35, 30) ** 2 * 0.5, 4), hexc('#ffb06a'))
        img[sun] = sg[sun]
        img[clouds] = hexc('#7a3a6a')
        img[cloud_lit] = hexc('#ff9a6a')
        sea = yy >= 39
        img[sea] = sea_base[sea]
        d = (yy - 39) / 25
        w = np.sin(xx * (0.5 - d * 0.3) + yy * 2.3 + TAU * t * 2) + 0.6 * np.sin(xx * 0.21 - TAU * t + yy)
        img[sea & (w > 1.2)] = hexc('#8a3a6a')
        col = sea & (np.abs(xx - 48) < 6 + d * 16)
        glit = col & (w > 0.7 - np.abs(xx - 48) / 30)
        img[glit] = hexc('#ffb45a')
        img[glit & (w > 1.25)] = hexc('#fff0b0')
        img[39, :] = hexc('#ffb45a') * 0.6 + img[39, :] * 0.4
        # 돛단배
        bob = 1 if math.sin(TAU * t) > 0 else 0
        hull = poly(W, H, [(68, 44 + bob), (80, 44 + bob), (78, 46 + bob), (70, 46 + bob)])
        sail = poly(W, H, [(74, 43 + bob), (74, 32 + bob), (80, 43 + bob)])
        sail2 = poly(W, H, [(73, 43 + bob), (73, 35 + bob), (69, 43 + bob)])
        img[hull | sail | sail2] = hexc('#1a0e22')
        # 새
        for bx, by, ph in birds:
            x = (bx + t * W) % (W + 10) - 5
            y = by + math.sin(TAU * (t * 2 + ph)) * 1
            up = math.sin(TAU * (t * 4 + ph)) > 0
            put(img, x, y, hexc('#2a1430'))
            put(img, x - 1, y - (1 if up else 0), hexc('#2a1430'))
            put(img, x + 1, y - (1 if up else 0), hexc('#2a1430'))
            put(img, x - 2, y - (1 if up else -1) * 1, hexc('#2a1430'))
            put(img, x + 2, y - (1 if up else -1) * 1, hexc('#2a1430'))
        return img

    return dict(id='sunset_sea', title='노을 지는 바다', fps=10, N=N, fn=frame,
                desc='해가 수평선에 걸린 저녁. 물결 위로 햇빛이 부서지고 돛단배가 천천히 흔들립니다.')


# 13. 촛불 ---------------------------------------------------------------
def candle():
    W, H, N = 48, 64, 24
    rng = np.random.default_rng(13)
    xx, yy = grid(W, H)
    wall = ramp(0.4 + fbm(W, H, rng, (8, 4)) * 0.3, pal('#0c0910', '#141018', '#1a1520'))
    table = yy >= 58

    def frame(t):
        img = wall.copy()
        img[table] = hexc('#1e1410')
        f = 0.85 + 0.1 * math.sin(TAU * t * 3) + 0.05 * math.sin(TAU * t * 8 + 1)
        add(img, qa(radial(W, H, 24, 26, 30) ** 2 * 0.6 * f, 5), hexc('#ff9a3a'))
        add(img, qa(radial(W, H, 24, 26, 12) ** 2 * 0.4 * f, 4), hexc('#ffd27a'))
        # 접시
        img[ellipse(W, H, 24, 59, 14, 2.6)] = hexc('#8a6a2a')
        img[ellipse(W, H, 24, 58.4, 13, 1.8)] = hexc('#c89a4a')
        img[ellipse(W, H, 21, 58, 5, 0.8)] = hexc('#f0d080')
        # 초
        body = (xx >= 18) & (xx < 30) & (yy >= 36) & (yy < 58)
        shade = ramp(np.clip((xx - 18) / 12, 0, 1), pal('#fff4dc', '#f0e0c0', '#d8c4a0', '#a89070'))
        img[body] = shade[body]
        img[body] = img[body] * (0.8 + 0.2 * f)
        img[ellipse(W, H, 24, 36, 6, 1.4)] = hexc('#fff8e8')
        for dx, ln in ((19, 6), (22, 3), (27, 8), (29, 4)):
            img[36:36 + ln, dx] = hexc('#fffaf0')
            put(img, dx, 36 + ln, hexc('#f0e2c8'))
        img[33:36, 24] = hexc('#2a1a14')
        # 불꽃
        sway = math.sin(TAU * t * 2) * 0.8 + math.sin(TAU * t * 5) * 0.3
        hgt = 15 + 1.5 * math.sin(TAU * t * 3)
        v = (34 - yy) / hgt
        cx = 24.5 + sway * np.clip(v, 0, 1) ** 1.5
        wid = 3.2 * np.maximum(0, np.sin(np.pi * np.clip(v * 0.9 + 0.1, 0, 1))) ** 0.8 * (1 - 0.3 * v)
        r = np.abs(xx + 0.5 - cx) / np.maximum(0.3, wid)
        I = (1 - r) * (v >= 0) * (v <= 1)
        fl = I > 0
        col = ramp(np.clip(I * 1.3 - v * 0.35, 0, 1), pal('#ff6a1a', '#ffa23a', '#ffd86a', '#fff6d0', '#ffffff'))
        img[fl] = col[fl]
        base = fl & (yy >= 31)
        img[base & (np.abs(xx - 24) < 1)] = hexc('#6a8aff')
        # 연기 (가끔)
        p = (t * 2) % 1
        if p > 0.6:
            q = (p - 0.6) / 0.4
            for j in range(5):
                put(img, 24.5 + sway + math.sin(j + q * 6) * 1.2, 34 - hgt - 2 - j * 2 - q * 4, hexc('#4a4450'), 0.6 * (1 - q))
        return img

    return dict(id='candle', title='촛불 하나', fps=10, N=N, fn=frame,
                desc='어두운 방의 촛불. 불꽃이 살짝 흔들릴 때마다 주변의 빛도 함께 숨을 쉽니다.')


# 14. 은하 소용돌이 --------------------------------------------------------
def galaxy():
    W, H, N = 64, 64, 48
    rng = np.random.default_rng(14)
    stars = Stars(rng, 50, W, H)
    n = 1500
    r = rng.exponential(0.32, n).clip(0.03, 1.0)
    arm = rng.integers(0, 2, n)
    th = arm * math.pi + np.log(r + 0.05) * 2.6 + rng.normal(0, 0.38, n)
    th = np.concatenate([th, th + math.pi])
    r = np.concatenate([r, r])
    kind = np.concatenate([rng.random(n)] * 2)
    P = pal('#000000', '#2a2a7a', '#5a5ad0', '#9ac0ff', '#e8f0ff', '#fff4d0')

    def frame(t):
        img = np.zeros((H, W, 3), np.float32)
        img[:] = hexc('#03030c')
        stars.draw(img, t, 2)
        acc = np.zeros((H, W), np.float32)
        pink = np.zeros((H, W), np.float32)
        a = th + math.pi * t
        x = np.cos(a) * r * 29
        y = np.sin(a) * r * 29 * 0.55
        tilt = 0.35
        px = (32 + x * math.cos(tilt) - y * math.sin(tilt)).astype(int)
        py = (32 + x * math.sin(tilt) + y * math.cos(tilt)).astype(int)
        ok = (px >= 0) & (px < W) & (py >= 0) & (py < H)
        np.add.at(acc, (py[ok], px[ok]), 0.28 + 0.35 * (kind[ok] > 0.7))
        hii = ok & (kind > 0.95) & (r > 0.2)
        np.add.at(pink, (py[hii], px[hii]), 1)
        core = radial(W, H, 32, 32, 16) ** 2.2
        v = np.clip(acc * 0.6 + core * 1.1, 0, 1)
        g = ramp(v, P)
        m = v > 0.02
        img[m] = np.maximum(img[m], g[m])
        img[pink > 0] = hexc('#ff7ac8')
        add(img, qa(radial(W, H, 32, 32, 7) * 0.5, 3), hexc('#fff0c0'))
        return img

    return dict(id='galaxy', title='은하 소용돌이', fps=12, N=N, fn=frame,
                desc='두 팔을 가진 나선 은하가 천천히 회전합니다. 분홍 점은 별이 새로 태어나는 곳입니다.')


# 15. 비 오는 날의 커피 -----------------------------------------------------
def rainy_coffee():
    W, H, N = 64, 64, 32
    rng = np.random.default_rng(15)
    xx, yy = grid(W, H)
    bg = vgrad(W, H, pal('#1a2238', '#222c48', '#2c3656'), 0, 40)
    for _ in range(16):
        cx, cy, r = rng.random() * W, 14 + rng.random() * 24, 2 + rng.random() * 3
        c = hexc(['#ffb45a', '#ff8a6a', '#6ad0e0', '#ffe08a', '#c88aff'][rng.integers(0, 5)])
        add(bg, qa(disc(W, H, cx, cy, r) * 0.22 + radial(W, H, cx, cy, r * 1.8) * 0.1, 3), c)
    sill = (yy >= 40) & (yy < 44)
    bg[sill] = hexc('#5a4030')
    bg[40, :] = hexc('#7a5840')
    table = yy >= 44
    bg[table] = ramp((yy - 44) / 20 + fbm(W, H, rng, (8, 2)) * 0.25, pal('#8a6244', '#74503a', '#5e402e'))[table]
    grain = table & (np.sin(yy * 2.2 + np.sin(xx * 0.15) * 2) > 0.85)
    bg[grain] = bg[grain] * 0.85
    bg[0:40, 0] = hexc('#3a3040')
    bg[0:40, 63] = hexc('#3a3040')
    bg[0:2, :] = hexc('#3a3040')
    bg[0:40, 31:33] = hexc('#3a3040')
    # 책
    for i, (c, hh) in enumerate((('#3a5a8a', 3), ('#8a3a3a', 2), ('#c8a04a', 3))):
        y0 = 55 - sum(h for _, h in (('', 3), ('', 2), ('', 3))[:i + 1])
        bg[y0:y0 + hh, 6 + i:21 + i] = hexc(c)
        bg[y0:y0 + hh, 20 + i] = hexc('#efe6d0')
    static_drops = [(int(rng.integers(1, 63)), int(rng.integers(3, 39))) for _ in range(35)]
    drops = [(int(rng.integers(2, 62)), rng.random(), int(rng.integers(1, 3))) for _ in range(9)]

    def frame(t):
        img = bg.copy()
        for x, y in static_drops:
            put(img, x, y, hexc('#8aa8d0'), 0.6)
        for x0, ph, k in drops:
            p = (t * k + ph) % 1
            y = 2 + p * 37
            x = x0 + math.sin(p * 9 + x0) * 0.6
            for j in range(1, 6):
                put(img, x, y - j, hexc('#6a88b8'), 0.35)
            put(img, x, y, hexc('#d0e4ff'))
            put(img, x + 1, y, hexc('#8aa8d0'), 0.7)
            put(img, x, y + 1, hexc('#4a5a80'), 0.8)
        # 머그
        mug = (xx >= 30) & (xx < 44) & (yy >= 44) & (yy < 57)
        img[mug] = ramp(np.clip((xx - 30) / 14, 0, 1), pal('#fff6ea', '#ece2d4', '#cfc2b0', '#a89a88'))[mug]
        handle = disc(W, H, 45, 50, 3.6) & ~disc(W, H, 45, 50, 2.0) & (xx >= 44)
        img[handle] = hexc('#cfc2b0')
        img[ellipse(W, H, 37, 44, 7, 1.3)] = hexc('#4a2a1a')
        img[ellipse(W, H, 36, 43.8, 4, 0.6)] = hexc('#7a4a2a')
        img[50:52, 30:44] = hexc('#c86a4a')
        img[57, 29:45] = hexc('#3e2a1e')
        # 김
        for i in range(3):
            for j in range(18):
                p = (j / 18)
                y = 42 - j
                x = 34 + i * 3 + math.sin(TAU * t + j * 0.35 + i * 2) * (1 + p * 2)
                a = (1 - p) * 0.8 * (0.6 + 0.4 * math.sin(TAU * (t + i / 3) - j * 0.2))
                put(img, x, y, hexc('#e8ecf4'), round(a * 4) / 4)
        return img

    return dict(id='rainy_coffee', title='비 오는 날의 커피', fps=10, N=N, fn=frame,
                desc='창밖엔 비가 내리고 도시 불빛이 번져 보입니다. 갓 내린 커피에서 김이 피어오릅니다.')


# 16. 레트로 선셋 그리드 ----------------------------------------------------
def retro_grid():
    W, H, N = 96, 64, 24
    rng = np.random.default_rng(16)
    xx, yy = grid(W, H)
    HZ = 36
    sky = vgrad(W, H, pal('#090220', '#1e0840', '#4a0c5a', '#9a1a6a', '#ff3a7a'), 0, HZ)
    stars = Stars(rng, 35, W, 22)
    mts = poly(W, H, [(0, HZ), (8, 28), (16, 32), (26, 22), (36, 31), (44, 27), (52, 33), (62, 24), (72, 30), (82, 21), (92, 29), (96, 27), (96, HZ)])
    mt_edge = mts & ~np.roll(mts, 1, 0)

    def frame(t):
        img = sky.copy()
        stars.draw(img, t)
        sun = disc(W, H, 48, 30, 15)
        sg = ramp(np.clip((yy - 15) / 22, 0, 1), pal('#fff27a', '#ffc24a', '#ff8a4a', '#ff4a8a', '#e02a9a'))
        gap = (yy > 28) & (((yy - 28 + t * 4) % 4) < (1 + (yy - 28) / 8))
        add(img, qa(radial(W, H, 48, 30, 30) ** 2 * 0.45, 4), hexc('#ff4a9a'))
        img[sun & ~gap] = sg[sun & ~gap]
        img[mts] = hexc('#1a0634')
        img[mt_edge] = hexc('#ff4ac8')
        g = yy >= HZ
        img[g] = ramp((yy - HZ) / (H - HZ), pal('#14062a', '#0c0420', '#06021a'))[g]
        # 가로선 (원근)
        for k in range(1, 30):
            z = (k - t) * 0.5
            if z <= 0.05:
                continue
            y = HZ + 14 / z
            if y < H and z < 4.2:
                br = float(np.clip(1.1 - z * 0.14, 0.15, 1))
                img[int(y), :] = img[int(y), :] * (1 - br) + hexc('#ff3ac8') * br
        # 세로선
        for k in range(-24, 25):
            x1 = 48 + k * 10
            for y in range(HZ, H):
                f = (y - HZ) / (H - HZ)
                x = 48 + (x1 - 48) * f
                put(img, x, y, hexc('#ff3ac8'), min(1, 0.2 + f * 1.2))
        img[HZ, :] = hexc('#ff9ad8')
        add(img, qa(np.exp(-np.abs(yy - HZ) / 2.0) * 0.4, 3), hexc('#ff3a9a'))
        return img

    return dict(id='retro_grid', title='레트로 선셋', fps=12, N=N, fn=frame,
                desc='80년대 감성의 해 질 녘. 줄무늬 태양 아래 네온 격자가 끝없이 다가옵니다.')


# 17. 해파리 --------------------------------------------------------------
def jellyfish():
    W, H, N = 64, 80, 32
    rng = np.random.default_rng(17)
    xx, yy = grid(W, H)
    bg = vgrad(W, H, pal('#0e4a6a', '#0a3456', '#06203e', '#04122a', '#020a1a'), 0, H)
    snow = [(rng.random() * W, rng.random() * H, rng.random()) for _ in range(40)]
    jellies = [(22, 22, 10, 0.0, '#ff8ad8', '#ffd0f0'), (46, 44, 7.5, 0.4, '#a88aff', '#e0d0ff'), (20, 60, 6, 0.7, '#6ad8ff', '#c8f4ff')]

    def frame(t):
        img = bg.copy()
        for k in range(3):
            off = math.sin(TAU * t + k * 2) * 3
            ray = np.abs((xx - (12 + k * 20) - off) - yy * 0.25) < 2.5 + yy * 0.05
            add(img, qa(ray * 0.12 * np.clip(1 - yy / 70, 0, 1), 2), hexc('#6ad0ff'))
        for x0, y0, ph in snow:
            put(img, x0 + math.sin(TAU * (t + ph)) * 1.5, y0 + math.sin(TAU * (t * 2 + ph)), hexc('#8ab8d8'), 0.5)
        for cx, cy0, s, ph, c1, c2 in jellies:
            p = 0.5 + 0.5 * math.sin(TAU * (t + ph))
            cy = cy0 - p * 2
            rx = s * (1 - 0.18 * p)
            ry = s * 0.75 * (1 + 0.18 * p)
            bell = ellipse(W, H, cx, cy, rx, ry) & (yy < cy + 0.5)
            inner = ellipse(W, H, cx, cy - 0.5, rx * 0.6, ry * 0.55) & (yy < cy)
            add(img, qa(radial(W, H, cx, cy, s * 2.5) ** 2 * 0.35, 3), hexc(c1))
            over(img, bell * 0.7, hexc(c1))
            over(img, inner * 0.6, hexc(c2))
            rim = bell & ~np.roll(bell, -1, 0)
            img[rim] = hexc(c2)
            # 촉수
            for k in range(5):
                bx = cx - rx * 0.8 + k * (rx * 1.6 / 4)
                for j in range(int(s * 1.8)):
                    q = j / (s * 1.8)
                    x = bx + math.sin(TAU * (t + ph) - j * 0.35 + k) * 1.4 * q
                    put(img, x, cy + 1 + j, hexc(c1), 0.85 - q * 0.6)
            for j in range(int(s * 1.1)):
                x = cx + math.sin(TAU * (t + ph) - j * 0.5) * 0.8
                put(img, x, cy + 1 + j, hexc(c2), 0.9)
                put(img, x + 1, cy + 1 + j, hexc(c1), 0.6)
        return img

    return dict(id='jellyfish', title='깊은 바다의 해파리', fps=10, N=N, fn=frame,
                desc='햇빛이 희미하게 닿는 깊은 바다. 해파리 세 마리가 몸을 오므렸다 펴며 떠오릅니다.')


# 18. 풍차 언덕 -----------------------------------------------------------
def windmill():
    W, H, N = 80, 64, 24
    rng = np.random.default_rng(18)
    xx, yy = grid(W, H)
    bg = vgrad(W, H, pal('#3a8ae0', '#5aa8f0', '#8ac8f8', '#c4e6ff'), 0, 44)
    for cx, cy, s in ((14, 12, 1.0), (64, 8, 1.2), (40, 18, 0.7)):
        cl = np.zeros((H, W), bool)
        for dx, dy, r in ((-5, 1, 3), (0, -1, 4), (5, 1, 3), (2, 2, 3), (-2, 2, 3)):
            cl |= disc(W, H, cx + dx * s, cy + dy * s, r * s)
        bg[cl] = hexc('#ffffff')
        bg[cl & (yy > cy + 1)] = hexc('#d8e8f8')
    far = poly(W, H, [(0, 44), (20, 38), (44, 42), (64, 36), (80, 40), (80, 64), (0, 64)])
    near = poly(W, H, [(0, 52), (24, 44), (50, 40), (80, 48), (80, 64), (0, 64)])
    tex = fbm(W, H, rng, (6, 3))
    bg[far] = ramp(0.4 + tex * 0.3, pal('#8ac87a', '#74b468', '#5aa05a'))[far]
    bg[near] = ramp(0.25 + tex * 0.4 + (yy - 40) / 60, pal('#6ac060', '#54a84e', '#3e8e42', '#2e7436'))[near]
    tower = poly(W, H, [(44, 44), (46.5, 22), (53.5, 22), (56, 44)])
    bg[tower] = hexc('#f0e6d4')
    bg[tower & (xx > 51)] = hexc('#cfc0a8')
    cap = poly(W, H, [(45, 23), (50, 16), (55, 23)])
    bg[cap] = hexc('#b84a3a')
    bg[cap & (xx > 50)] = hexc('#8a3a30')
    bg[37:44, 49:52] = hexc('#6a4a3a')
    bg[29:32, 49:51] = hexc('#5a7aa8')
    flowers = [(int(rng.integers(0, W)), int(rng.integers(47, 64)), rng.random(), ['#ff5a6a', '#ffe05a', '#ffffff', '#c86aff'][rng.integers(0, 4)])
               for _ in range(60)]
    flowers = [f for f in flowers if near[f[1], f[0]]]

    def frame(t):
        img = bg.copy()
        hub = (50, 21)
        for k in range(4):
            a = TAU * k / 4 + (math.pi / 2) * t
            ca, sa = math.cos(a), math.sin(a)
            nx, ny = -sa, ca

            def pt(r, o):
                return (hub[0] + ca * r + nx * o, hub[1] + sa * r + ny * o)
            sail = poly(W, H, [pt(3, 0.3), pt(17, 0.3), pt(17, 3.4), pt(3, 3.4)])
            img[sail] = hexc('#fbf6ec')
            line(img, *pt(0, 0), *pt(18, 0), hexc('#6a4a3a'))
            line(img, *pt(17, 0), *pt(17, 3.4), hexc('#8a6a50'))
            line(img, *pt(10, 0), *pt(10, 3.4), hexc('#b8a890'))
        img[20:23, 49:52] = hexc('#4a3428')
        for fx, fy, ph, c in flowers:
            sw = 1 if math.sin(TAU * (t + ph)) > 0.5 else 0
            put(img, fx, fy + 1, hexc('#2e7436'))
            put(img, fx + sw, fy, hexc(c))
        # 나비
        bx = 22 + math.sin(TAU * t) * 8
        by = 40 + math.sin(TAU * t * 2) * 3
        up = (int(t * N) % 2) == 0
        put(img, bx, by, hexc('#3a2a2a'))
        for dx in (-1, 1):
            put(img, bx + dx, by - (1 if up else 0), hexc('#ffb04a'))
            if up:
                put(img, bx + dx, by - 2, hexc('#ffd07a'))
        return img

    return dict(id='windmill', title='풍차 언덕', fps=10, N=N, fn=frame,
                desc='맑은 날 꽃이 핀 언덕. 바람을 받은 풍차 날개가 쉬지 않고 돌아갑니다.')


# 19. 작은 행성 -----------------------------------------------------------
def tiny_planet():
    W, H, N = 64, 64, 48
    rng = np.random.default_rng(19)
    stars = Stars(rng, 55, W, H)
    TW, TH = 128, 64
    land = fbm(TW, TH, rng, (16, 8, 4))
    cloud = fbm(TW, TH, rng, (12, 6, 3))
    tex = np.zeros((TH, TW, 3), np.float32)
    lat_t = (np.arange(TH)[:, None] + 0.5) / TH * math.pi - math.pi / 2
    ocean = land < 0.5
    tex[:] = hexc('#2a62c8')
    tex[(land > 0.45) & ocean] = hexc('#3a86e0')
    tex[~ocean] = hexc('#5ab45a')
    tex[land > 0.62] = hexc('#3a8a46')
    tex[land > 0.72] = hexc('#9a8a5a')
    ice = np.abs(lat_t) + (land - 0.5) * 0.4 > 1.28
    tex[np.broadcast_to(ice, (TH, TW))] = hexc('#eef6ff')
    R = 20
    xx, yy = grid(W, H)
    nx = (xx + 0.5 - 32) / R
    ny = (yy + 0.5 - 32) / R
    rr = nx ** 2 + ny ** 2
    inside = rr < 1
    nz = np.sqrt(np.clip(1 - rr, 0, 1))
    lat = np.arcsin(np.clip(ny, -1, 1))
    lon0 = np.arctan2(nx, nz)
    light = np.clip(nx * -0.55 + ny * -0.45 + nz * 0.7, 0, 1)

    def frame(t):
        img = np.zeros((H, W, 3), np.float32)
        img[:] = hexc('#05061a')
        stars.draw(img, t, 2)
        add(img, qa(radial(W, H, 32, 32, 27) ** 1.5 * 0.5 * ~inside, 4), hexc('#3a7ad8'))
        ma = TAU * t
        mx, my = 32 + 27 * math.cos(ma), 32 + 9 * math.sin(ma) - 4
        moon = disc(W, H, mx, my, 3)
        if math.sin(ma) < 0:
            img[moon] = hexc('#b8b0c8')
        lon = (lon0 + TAU * t) % TAU
        u = (lon / TAU * TW).astype(int) % TW
        v = np.clip(((lat + math.pi / 2) / math.pi * TH).astype(int), 0, TH - 1)
        col = tex[v, u]
        cu = ((lon0 + TAU * t * 2) % TAU / TAU * TW).astype(int) % TW
        cl = cloud[v, cu] > 0.7
        col = np.where(cl[..., None], hexc('#ffffff'), col)
        shade = np.floor(light * 3 + bayer(H, W)) / 3
        sh = 0.25 + 0.75 * shade
        img[inside] = (col * sh[..., None])[inside]
        rim = inside & (rr > 0.86)
        img[rim] = img[rim] * 0.6 + hexc('#8ad8ff') * 0.4
        if math.sin(ma) >= 0:
            img[moon] = hexc('#d8d0e8')
            put(img, mx - 1, my - 1, hexc('#ffffff'))
        return img

    return dict(id='tiny_planet', title='작은 행성', fps=12, N=N, fn=frame,
                desc='바다와 숲, 만년설이 있는 작은 행성이 자전합니다. 구름은 조금 더 빨리 흐르고 달이 그 둘레를 돕니다.')


# 20. 등불 축제 -----------------------------------------------------------
def lanterns():
    W, H, N = 80, 64, 48
    rng = np.random.default_rng(20)
    xx, yy = grid(W, H)
    sky = vgrad(W, H, pal('#070a20', '#121438', '#24204e', '#3a2a5a'), 0, 44)
    stars = Stars(rng, 35, W, 30)
    hills = poly(W, H, [(0, 44), (12, 39), (26, 42), (42, 37), (60, 41), (72, 38), (80, 40), (80, 45), (0, 45)])
    pagoda = poly(W, H, [(60, 41), (61, 33), (59, 33), (64, 29), (69, 33), (67, 33), (68, 41)])
    lan = [(rng.random() * W, rng.random(), int(rng.integers(1, 3)), rng.random(), 1 + int(rng.random() > 0.6)) for _ in range(22)]

    def draw_lantern(img, x, y, sz, b):
        w0, h0 = sz + 1, sz + 2
        add(img, qa(radial(W, H, x, y, 5 + sz * 2) ** 2 * 0.45 * b, 3), hexc('#ff9a3a'))
        m = (xx >= x - w0 / 2) & (xx < x + w0 / 2) & (yy >= y - h0 / 2) & (yy < y + h0 / 2)
        img[m] = hexc('#ffb04a') * b + hexc('#a8502a') * (1 - b)
        img[m & (yy < y - h0 / 2 + 1)] = hexc('#ffe08a')
        put(img, x - 0.5, y + h0 / 2, hexc('#fff4c0'), b)

    def frame(t):
        img = sky.copy()
        stars.draw(img, t)
        add(img, qa(radial(W, H, 40, 46, 40) ** 2 * 0.3, 3), hexc('#ff7a4a'))
        img[hills] = hexc('#0c0c1e')
        img[pagoda] = hexc('#0c0c1e')
        put(img, 64, 35, hexc('#ffc46a'))
        put(img, 64, 38, hexc('#ffc46a'))
        lake = yy >= 45
        img[lake] = vgrad(W, H, pal('#1a1838', '#100e26', '#08081a'), 45, 64)[lake]
        lights = []
        for x0, ph, k, fp, sz in lan:
            p = (t * k + ph) % 1
            y = 46 - p * 52
            x = x0 + math.sin(TAU * (p + fp)) * 2 + p * 6
            b = 0.75 + 0.25 * math.sin(TAU * (t * 4 + fp))
            if y > -4:
                draw_lantern(img, x % W, y, sz, b)
                lights.append((x % W, y, sz, b))
        # 호수 위 반사
        for x, y, sz, b in lights:
            ry = 90 - y
            if 46 <= ry < H:
                for j in range(3):
                    off = math.sin(TAU * t * 2 + ry + j) * 1
                    put(img, x + off, ry + j * 2 - 2, hexc('#ff9a3a'), 0.6 * b * (1 - j * 0.3))
        rip = lake & (np.sin(xx * 0.4 + yy * 2.7 + TAU * t * 2) > 0.95)
        img[rip] = img[rip] * 0.6 + hexc('#4a4070') * 0.4
        # 배에 탄 사람
        boat = poly(W, H, [(16, 50), (28, 50), (26, 52), (18, 52)])
        img[boat] = hexc('#05050f')
        img[46:50, 21:23] = hexc('#05050f')
        put(img, 22, 45, hexc('#05050f'))
        draw_lantern(img, 25, 47, 1, 0.9)
        return img

    return dict(id='lanterns', title='등불이 오르는 밤', fps=12, N=N, fn=frame,
                desc='호수 위로 소원을 담은 등불이 하나둘 떠오릅니다. 물 위엔 그 불빛이 흔들리며 비칩니다.')


PIECES_B = [fireflies, sunset_sea, candle, galaxy, rainy_coffee, retro_grid, jellyfish, windmill, tiny_planet, lanterns]
