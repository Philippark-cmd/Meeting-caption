"""작품 1~10. 각 함수는 t(0~1, 한 바퀴)를 받아 한 프레임을 돌려준다."""
import math
import numpy as np
from pixlib import *


# 1. 밤바다 등대 -------------------------------------------------------------
def lighthouse():
    W, H, N = 96, 72, 32
    rng = np.random.default_rng(1)
    stars = Stars(rng, 45, W, 40)
    sky = vgrad(W, H, pal('#070b22', '#111a44', '#1f2c66', '#3b4688', '#5a5c96'), 0, 46)
    xx, yy = grid(W, H)
    cliff = poly(W, H, [(58, 72), (63, 54), (70, 48), (78, 45.5), (96, 44.5), (96, 72)])
    cliff_edge = cliff & ~np.roll(cliff, -1, 0) | cliff & ~np.roll(cliff, 1, 1)
    sea_base = vgrad(W, H, pal('#1b2a5c', '#132150', '#0c173e', '#080f2c'), 46, 72)
    rock_tex = fbm(W, H, rng, (6, 3))

    def frame(t):
        img = sky.copy()
        stars.draw(img, t, 2)
        # 달
        m = disc(W, H, 18, 13, 5)
        add(img, qa(radial(W, H, 18, 13, 16) ** 2 * 0.5), hexc('#8b8fc8'))
        img[m] = hexc('#f4ead0')
        for cx, cy in ((16, 11), (20, 15), (19, 11)):
            put(img, cx, cy, hexc('#d9ccaa'))
        # 바다
        sea = yy >= 46
        img[sea] = sea_base[sea]
        d = (yy - 46) / 26.0
        wave = np.sin(xx * (0.45 - d * 0.25) + TAU * t * 2 + yy * 1.9) + 0.5 * np.sin(xx * 0.17 - TAU * t + yy * 0.7)
        hi = sea & (wave > 1.05)
        img[hi] = hexc('#34508e')
        # 달빛 반사
        moon_col = sea & (np.abs(xx - 18) < 1.5 + d * 6) & (wave > 0.35)
        img[moon_col] = hexc('#cfc6a4')
        img[moon_col & (wave > 1.0)] = hexc('#f4ead0')
        # 수평선
        img[46, :] = img[46, :] * 0.5 + hexc('#6a6aa6') * 0.5

        # 등대 빔
        a = TAU * t
        c, s = math.cos(a), math.sin(a)
        lx, ly = 81.5, 16.5
        L = 100 * abs(c)
        ex = lx - math.copysign(L, c) if abs(c) > 0.02 else lx
        hw = 1.5 + abs(L) * 0.16
        if abs(c) > 0.05:
            beam = mask(W, H, lambda dr, k: dr.polygon([(lx * k, (ly - 1.2) * k), (lx * k, (ly + 1.2) * k),
                                                         (ex * k, (ly + hw) * k), (ex * k, (ly - hw) * k)], fill=255), 4)
            fall = np.clip(1 - np.abs(xx - lx) / max(1, abs(L)), 0, 1)
            strength = 0.55 if s > 0 else 0.22
            add(img, qa(beam * fall * strength, 5), hexc('#fff0b8'))
            # 빔이 바다에 비친 빛
            if s > 0:
                refl = sea & (np.abs(yy - 50 - (xx - lx) * 0) < 30) & (np.minimum(xx, lx) <= np.maximum(xx, lx))
                lo, hi_ = sorted((ex, lx))
                rmask = sea & (xx >= lo) & (xx <= hi_) & (wave > 0.6)
                add(img, qa(rmask * fall * 0.35, 3), hexc('#ffe9a0'))

        # 절벽
        img[cliff] = ramp(0.25 + rock_tex * 0.5 + (yy - 44) / 60, pal('#1b1f35', '#151829', '#0d0f1c'))[cliff]
        img[cliff_edge] = hexc('#3a3f63')
        # 등대 몸통 (줄무늬)
        tower = poly(W, H, [(78, 46), (79.3, 21), (83.7, 21), (85, 46)])
        stripe = ((yy - 21) // 5) % 2 == 0
        shade = xx > 82.4
        img[tower & stripe] = hexc('#e8e2d6')
        img[tower & ~stripe] = hexc('#c23a3a')
        img[tower & stripe & shade] = hexc('#a8a4b8')
        img[tower & ~stripe & shade] = hexc('#7a2433')
        # 난간, 등실, 지붕
        img[20, 77:87] = hexc('#2b2b3d')
        img[19, 77:87:2] = hexc('#2b2b3d')
        glow = 0.6 + 0.4 * max(0, s) ** 3
        img[14:19, 79:84] = hexc('#ffe58a') * glow + hexc('#806a3a') * (1 - glow)
        img[14:19, 81] = hexc('#3a3040')
        roof = poly(W, H, [(78, 14), (81.5, 9.5), (85, 14)])
        img[roof] = hexc('#8a2a35')
        put(img, 81, 9, hexc('#2b2b3d'))
        # 정면을 볼 때 번쩍임
        if s > 0.6:
            k = (s - 0.6) / 0.4
            add(img, qa(radial(W, H, lx, ly, 6 + 10 * k) ** 1.5 * k, 4), hexc('#fff4c0'))
        # 등대 창
        put(img, 81, 30, hexc('#ffd77a'))
        put(img, 81, 38, hexc('#ffd77a'))
        return img

    return dict(id='lighthouse', title='밤바다 등대', fps=10, N=N, fn=frame,
                desc='달이 뜬 밤, 절벽 위 등대가 천천히 돌며 바다를 비춥니다. 빛이 정면을 향할 때 한 번 번쩍입니다.')


# 2. 비 오는 골목 ------------------------------------------------------------
def alley():
    W, H, N = 64, 96, 24
    rng = np.random.default_rng(2)
    xx, yy = grid(W, H)
    base = np.zeros((H, W, 3), np.float32)
    base[:] = vgrad(W, H, pal('#120a24', '#2a1640', '#43205a'), 0, 40)
    left = poly(W, H, [(0, 0), (23, 30), (23, 60), (0, 96)])
    right = poly(W, H, [(64, 0), (41, 30), (41, 60), (64, 96)])
    ground = poly(W, H, [(0, 96), (23, 60), (41, 60), (64, 96)])
    back = (xx >= 23) & (xx < 41) & (yy >= 24) & (yy < 60)
    base[back] = hexc('#1d1430')
    for wy in range(27, 58, 5):
        for wx in range(25, 40, 4):
            if rng.random() < 0.45:
                base[wy:wy + 2, wx:wx + 2] = hexc(['#ffcf7a', '#ffb36a', '#9fe0ff'][rng.integers(0, 3)])
    tex = fbm(W, H, rng, (4, 2))
    base[left] = ramp(0.3 + tex * 0.4 + xx / 80, pal('#1e1430', '#2c1e48', '#3a2858'))[left]
    base[right] = ramp(0.3 + tex * 0.4 + (64 - xx) / 90, pal('#170f26', '#24183c', '#30224a'))[right]
    # 벽돌 줄 (소실점을 향해 모인다)
    for k in range(-8, 18):
        for x in range(0, 23):
            y = int(round(48 + (k * 6 - 48) * (1 - x / 23 * 0.62)))
            if 0 <= y < H and left[y, x]:
                base[y, x] *= 0.75
        for x in range(41, 64):
            y = int(round(48 + (k * 6 - 48) * (1 - (64 - x) / 23 * 0.62)))
            if 0 <= y < H and right[y, x]:
                base[y, x] *= 0.75
    base[30:60, 22] = hexc('#4a3466')
    base[30:60, 41] = hexc('#3a2a54')
    # 창문들 (원근)
    for (x0, y0, lit) in ((15, 62, True), (16, 10, False)):
        pass
    winL = poly(W, H, [(16, 64), (20, 62), (20, 70), (16, 73)])
    base[winL] = hexc('#ffb86a')
    winR = poly(W, H, [(46, 20), (52, 15), (52, 26), (46, 29)])
    base[winR] = hexc('#3a2c5a')
    winR2 = poly(W, H, [(46, 36), (52, 34), (52, 44), (46, 45)])
    base[winR2] = hexc('#ffd08a')
    base[ground] = ramp(0.3 + tex * 0.3 + (yy - 60) / 80, pal('#0c0a16', '#14101f', '#1d1628'))[ground]
    # 간판 박스
    sign_box = (xx >= 5) & (xx <= 13) & (yy >= 18) & (yy <= 48)
    letters = text_mask(W, H, 'CAFE', 8, 21, vertical=True, gap=2)
    frame_m = sign_box & ~((xx >= 6) & (xx <= 12) & (yy >= 19) & (yy <= 47))
    arrow = poly(W, H, [(47, 50), (55, 50), (55, 47), (60, 52), (55, 57), (55, 54), (47, 54)])
    arrow_in = poly(W, H, [(48, 51), (56, 51), (56, 49), (59, 52), (56, 55), (56, 53), (48, 53)])
    arrow_edge = arrow & ~arrow_in
    drops = [(rng.random() * W, rng.random() * H, int(rng.integers(1, 3)), rng.random()) for _ in range(80)]
    splash = [(rng.integers(4, 60), rng.integers(66, 95), rng.random()) for _ in range(18)]
    person = poly(W, H, [(30, 70), (34, 70), (34.5, 83), (29.5, 83)])
    umb = mask(W, H, lambda d, s: d.pieslice([(25 * s, 62 * s), (39 * s, 74 * s)], 180, 360, fill=255), 4) > 0.5

    def frame(t):
        img = base.copy()
        on = not (0.30 < t < 0.34 or 0.40 < t < 0.42 or 0.70 < t < 0.72)
        pink = hexc('#ff4fa3') if on else hexc('#5a2448')
        img[sign_box] = hexc('#1a0e22')
        if on:
            add(img, qa(radial(W, H, 9, 33, 18) ** 2 * 0.7), hexc('#ff3f9a'))
        img[frame_m] = pink * 0.8
        img[letters] = hexc('#ffd0ea') if on else hexc('#6a3456')
        # 오른쪽 화살표 네온, 번갈아 깜빡
        aon = (int(t * 6) % 2) == 0
        cyan = hexc('#4ff3ff') if aon else hexc('#1e5a66')
        if aon:
            add(img, qa(radial(W, H, 53, 52, 13) ** 2 * 0.6), hexc('#2fd8ff'))
        img[arrow_edge] = cyan
        # 웅덩이 반사: 네온과 창문 빛만 바닥에 비친다
        light = np.zeros_like(img)
        lm = sign_box | arrow_edge | winL | winR2
        light[lm] = img[lm]
        src_y = np.clip((2 * 58 - yy).astype(int), 0, H - 1)
        rip = np.round(np.sin(yy * 1.1 + TAU * t * 3) * 1.2).astype(int)
        src_x = np.clip((xx + rip).astype(int), 0, W - 1)
        mirrored = light[src_y, src_x]
        puddle = ground & (yy > 62) & (np.sin(xx * 0.25 + yy * 0.08) + np.sin(yy * 0.45 + 1) > -0.4)
        add(img, qa(puddle * 0.55, 3), np.zeros(3))
        img[puddle] += mirrored[puddle] * 0.5 * qa(np.full((H, W), 1.0, np.float32), 2)[puddle][:, None]
        # 우산 쓴 사람
        img[person] = hexc('#0a0712')
        img[umb] = hexc('#c8344a')
        img[umb & (yy < 65)] = hexc('#ff5a6a')
        img[66:70, 32] = hexc('#0a0712')
        # 비
        for x0, y0, k, ph in drops:
            y = (y0 + t * H * (k + 1)) % H
            x = (x0 - t * W * 0 - (y - y0) * 0.12) % W
            col = hexc('#9fb4e6') if k == 2 else hexc('#6a7ab0')
            for j in range(3 + k):
                put(img, x - j * 0.12, y - j, col, 0.75 - j * 0.15)
        for x, y, ph in splash:
            if ((t + ph) % 1) < 0.12:
                put(img, x - 1, y - 1, hexc('#9fb4e6'), 0.7)
                put(img, x + 1, y - 1, hexc('#9fb4e6'), 0.7)
                put(img, x, y, hexc('#c8d4f4'), 0.8)
        return img

    return dict(id='alley', title='비 오는 골목', fps=12, N=N, fn=frame,
                desc='비 내리는 밤 골목. 카페 간판의 분홍 네온이 가끔 깜빡이고, 젖은 바닥에 불빛이 번집니다.')


# 3. 모닥불 ---------------------------------------------------------------
def campfire():
    W, H, N = 80, 64, 24
    rng = np.random.default_rng(3)
    xx, yy = grid(W, H)
    stars = Stars(rng, 40, W, 30)
    sky = vgrad(W, H, pal('#04061a', '#0b1236', '#18204a', '#232a56'), 0, 44)
    trees_far = np.zeros((H, W), bool)
    trees_near = np.zeros((H, W), bool)
    for x in range(-4, 84, 7):
        hgt = rng.integers(14, 22)
        trees_far |= poly(W, H, [(x - 5, 47), (x, 47 - hgt), (x + 5, 47)])
    for x in (-2, 8, 70, 79):
        hgt = rng.integers(26, 36)
        trees_near |= poly(W, H, [(x - 7, 52), (x, 52 - hgt), (x + 7, 52)])
    ground = yy >= 47
    gtex = fbm(W, H, rng, (6, 3))
    tent = poly(W, H, [(54, 52), (62, 36), (70, 52)])
    tent_door = poly(W, H, [(60, 52), (62, 44), (64, 52)])
    sparks = [(rng.random(), rng.random() * 2 - 1, int(rng.integers(1, 3)), rng.random()) for _ in range(14)]
    logs1 = poly(W, H, [(31, 52), (33, 49), (49, 52), (47, 55)])
    logs2 = poly(W, H, [(31, 54), (47, 49), (49, 51.5), (33, 56)])
    stones = [(30, 54), (33, 56), (38, 57), (43, 57), (48, 55), (50, 53)]

    def frame(t):
        img = sky.copy()
        stars.draw(img, t, 1)
        img[trees_far] = hexc('#0d1428')
        img[ground] = ramp(0.4 + gtex * 0.4 - (yy - 47) / 40, pal('#0c0a0c', '#191210', '#251a12'))[ground]
        img[trees_near] = hexc('#05070f')
        flick = 0.85 + 0.1 * math.sin(TAU * t * 3) + 0.05 * math.sin(TAU * t * 7)
        add(img, qa(radial(W, H, 40, 46, 34) ** 2 * 0.55 * flick, 5), hexc('#ff7a2a'))
        # 텐트
        img[tent] = ramp(np.clip((xx - 54) / 16, 0, 1) * 0.8 + (1 - flick) * 0.5, pal('#c86a3a', '#8a3a2a', '#4a1e1a'))[tent]
        img[tent_door] = hexc('#1a0c10')
        # 돌과 장작
        for sx, sy in stones:
            img[sy - 1:sy + 1, sx - 1:sx + 2] = hexc('#4a4048')
            put(img, sx, sy - 1, hexc('#8a7068'))
        img[logs2] = hexc('#3a2014')
        img[logs1] = hexc('#5a3218')
        img[logs1 & (yy < 51)] = hexc('#a2582a')
        # 불꽃
        dx = (xx - 40) / 7.5
        hgt = (52 - yy) / 22
        n = (np.sin(xx * 0.9 + yy * 0.55 + TAU * t * 2) + np.sin(xx * 1.7 - yy * 0.4 + TAU * t * 3 + 1.3)
             + np.sin(xx * 0.5 + yy * 1.2 + TAU * t * 4 + 2.1)) / 3
        I = np.clip(1 - dx ** 2, 0, 1) * np.clip(1 - hgt, 0, 1) * 1.25 - hgt * 0.35 + n * 0.32 * np.clip(1.2 - np.abs(dx), 0, 1)
        I = np.where((yy > 52) | (yy < 24), -1, I)
        fl = I > 0.12
        fire = ramp((I - 0.12) / 0.9, pal('#8a1e0c', '#c8361a', '#f2741e', '#ffb23a', '#ffe58a', '#fffbe0'))
        img[fl] = fire[fl]
        # 불티
        for ph, sway, k, b in sparks:
            p = (t * k + ph) % 1
            y = 47 - p * 36
            x = 40 + sway * 5 + math.sin(TAU * (p * 2 + ph)) * 3
            if b > p * 0.8:
                put(img, x, y, hexc('#ffd26a') if p < 0.5 else hexc('#ff8a3a'), 1 - p * 0.6)
        return img

    return dict(id='campfire', title='숲속 모닥불', fps=10, N=N, fn=frame,
                desc='별이 보이는 숲속 야영지. 모닥불이 일렁이고 불티가 하늘로 올라갑니다.')


# 4. 창가의 고양이 -----------------------------------------------------------
def cat_window():
    W, H, N = 80, 64, 32
    rng = np.random.default_rng(4)
    xx, yy = grid(W, H)
    wall = ramp(0.4 + fbm(W, H, rng, (8, 4)) * 0.3 + yy / 200, pal('#2a2138', '#33293f', '#3b3048'))
    win = (xx >= 14) & (xx < 66) & (yy >= 6) & (yy < 43)
    sky = vgrad(W, H, pal('#2e2a5a', '#5b3f7e', '#a3527e', '#e5727a', '#ffa86a', '#ffd08a'), 6, 43)
    city = np.zeros((H, W), bool)
    lights = []
    x = 14
    while x < 66:
        bw = int(rng.integers(3, 8))
        bh = int(rng.integers(4, 13))
        city[43 - bh:43, x:x + bw] = True
        for _ in range(int(bw * bh / 9)):
            lights.append((x + int(rng.integers(0, bw)), 43 - int(rng.integers(1, bh)), rng.random()))
        x += bw
    stars = Stars(rng, 10, W, 18)
    sill = (yy >= 43) & (yy < 47) & (xx >= 8) & (xx < 72)

    def frame(t):
        img = wall.copy()
        img[win] = sky[win]
        stars.s = [s for s in stars.s if 14 <= s[0] < 66 and s[1] >= 7]
        stars.draw(img, t)
        img[city & win] = hexc('#2a1f3c')
        for lx, ly, ph in lights:
            if (t + ph) % 1 < 0.85:
                put(img, lx, ly, hexc('#ffd88a'))
        # 창틀
        img[5:44, 13] = hexc('#5a4870')
        img[5:44, 66] = hexc('#4a3a5c')
        img[5, 13:67] = hexc('#5a4870')
        img[6:43, 39:41] = hexc('#4a3a5c')
        img[24:26, 14:66] = hexc('#4a3a5c')
        # 커튼
        for side in (0, 1):
            sw = math.sin(TAU * t + side) * 1.2
            if side == 0:
                cur = poly(W, H, [(6, 3), (17, 3), (15 + sw, 25), (19 + sw, 47), (6, 47)])
            else:
                cur = poly(W, H, [(74, 3), (63, 3), (65 - sw, 25), (61 - sw, 47), (74, 47)])
            fold = (np.sin(xx * 1.3) > 0.3)
            img[cur] = hexc('#8a3a52')
            img[cur & fold] = hexc('#a84a62')
        img[2:4, 4:76] = hexc('#6a4a3a')
        # 창턱
        img[sill] = hexc('#8a6a5a')
        img[43, 8:72] = hexc('#b48a72')
        img[47, 8:72] = hexc('#4a3640')
        # 고양이
        breath = 1 if math.sin(TAU * t) > 0.3 else 0
        body = ellipse(W, H, 42, 39.5 + breath * 0.5, 10, 6 + breath * 0.5)
        head = ellipse(W, H, 31.5, 37.5, 5, 4.4)
        ears = poly(W, H, [(27, 36), (27.5, 30.5), (31, 34)]) | poly(W, H, [(32, 34), (35.5, 30.5), (36, 36)])
        cat = (body | head | ears) & (yy < 43)
        tail_tip = 1 if (t % 0.5) < 0.12 else 0
        tail = poly(W, H, [(50, 41), (55, 41), (57, 38 - tail_tip * 2), (58.5, 38 - tail_tip * 2), (58, 43), (49, 43)])
        cat |= tail
        img[cat] = hexc('#1b1724')
        rim = cat & ~np.roll(cat, 1, 0)
        img[rim] = hexc('#ff9e7a')
        img[rim & (xx > 44)] = hexc('#d0707a')
        img[37, 28:30] = hexc('#7a6a8a')
        img[37, 33:35] = hexc('#7a6a8a')
        put(img, 31, 39, hexc('#e08aa0'))
        put(img, 32, 39, hexc('#e08aa0'))
        paw = ellipse(W, H, 36, 42, 3, 1.3)
        img[paw] = hexc('#2a2434')
        # Zz
        for i in range(2):
            p = (t + i * 0.5) % 1
            z = text_mask(W, H, 'Z', int(37 + p * 6), int(28 - p * 12))
            over(img, z * qa(np.full((H, W), 1 - p, np.float32), 3), hexc('#e8e0ff'))
        # 화분
        img[37:43, 62:68] = hexc('#b4583a')
        img[37, 61:69] = hexc('#d8784a')
        for i, (bx, ln) in enumerate(((63, 8), (65, 11), (67, 7), (64, 6))):
            sw = math.sin(TAU * t + i) * 1.2
            line(img, bx, 36, bx + sw + (i - 1.5), 36 - ln, hexc('#4aa060'))
            put(img, bx + sw + (i - 1.5), 36 - ln, hexc('#8ad080'))
        return img

    return dict(id='cat_window', title='창가의 고양이', fps=8, N=N, fn=frame,
                desc='노을이 지는 창가에서 고양이가 숨을 쉬며 잠들어 있습니다. 가끔 꼬리 끝이 움직입니다.')


# 5. 우주 고래 -------------------------------------------------------------
def space_whale():
    W, H, N = 96, 64, 48
    rng = np.random.default_rng(5)
    xx, yy = grid(W, H)
    neb = fbm(W, H, rng, (24, 12, 6))
    neb2 = fbm(W, H, rng, (20, 10, 5))
    bg = np.zeros((H, W, 3), np.float32)
    bg[:] = hexc('#05071a')
    add(bg, qa(np.clip(neb - 0.45, 0, 1) * 1.6, 4), hexc('#4a2a7a'))
    add(bg, qa(np.clip(neb2 - 0.5, 0, 1) * 1.8, 4), hexc('#1a5a7a'))
    far = Stars(rng, 50, W, H)
    mid = [(rng.random() * W, rng.random() * H) for _ in range(22)]
    near = [(rng.random() * W, rng.random() * H) for _ in range(8)]
    trail = [(rng.random(), rng.random() * 2 - 1) for _ in range(16)]

    def frame(t):
        img = bg.copy()
        far.draw(img, t, 2)
        for x, y in mid:
            put(img, (x + t * W) % W, y, hexc('#a8b8ff'), 0.8)
        for x, y in near:
            xx0 = (x + t * W * 2) % W
            put(img, xx0, y, hexc('#ffffff'))
            put(img, xx0 - 1, y, hexc('#8090c0'), 0.6)
            put(img, xx0 - 2, y, hexc('#506090'), 0.4)
        bob = math.sin(TAU * t) * 2
        x0, L = 16, 62
        u = (xx - x0) / L
        inb = (u >= 0) & (u <= 1)
        uc = np.clip(u, 0, 1)
        yc = 31 + bob + 5 * uc ** 2.2 * np.sin(TAU * t - uc * 2.5)
        th = 15 * np.maximum(0, np.sin(np.pi * np.clip(uc * 0.92 + 0.05, 0, 1))) ** 0.6 * (1 - 0.78 * uc ** 1.3)
        top = yc - th * 0.55
        bot = yc + th * 0.45
        body = inb & (yy >= top) & (yy <= bot)
        rel = (yy - top) / np.maximum(1, bot - top)
        whale = ramp(np.clip(rel * 1.15, 0, 1), pal('#16285a', '#24438a', '#3a64a8', '#7aaee0', '#b8dcf4'))
        img[body] = whale[body]
        grooves = body & (rel > 0.68) & ((yy.astype(int) + (xx.astype(int) // 3)) % 2 == 0) & (u < 0.55)
        img[grooves] = hexc('#8ac0e8')
        edge = body & ~np.roll(body, 1, 0)
        img[edge] = hexc('#4a7ac0')
        # 꼬리지느러미
        ty = 31 + bob + 5 * math.sin(TAU * t - 2.5)
        ang = math.cos(TAU * t - 2.5) * 0.6
        tail = poly(W, H, [(x0 + L - 3, ty - 1), (x0 + L + 8, ty - 9 - ang * 5), (x0 + L + 5, ty), (x0 + L + 8, ty + 8 - ang * 5), (x0 + L - 3, ty + 1)])
        img[tail] = hexc('#2a4a90')
        # 가슴지느러미
        fa = math.sin(TAU * t * 2) * 2
        fx = x0 + L * 0.3
        fy = 31 + bob + 4
        fin = poly(W, H, [(fx - 3, fy), (fx + 3, fy), (fx + 7, fy + 6 + fa), (fx + 3, fy + 5 + fa)])
        img[fin] = hexc('#5a8ad0')
        # 눈과 빛나는 점
        img[int(32 + bob), x0 + 8:x0 + 10] = hexc('#0a1430')
        for i in range(9):
            uu = 0.18 + i * 0.07
            px = x0 + uu * L
            yc_ = 31 + bob + 5 * uu ** 2.2 * math.sin(TAU * t - uu * 2.5)
            k = 0.5 + 0.5 * math.sin(TAU * (t * 2 - i * 0.12))
            put(img, px, yc_ - 1, hexc('#9ff7ff'), 0.4 + 0.6 * k)
            if k > 0.8:
                add(img, qa(radial(W, H, px, yc_ - 1, 3) * 0.6), hexc('#4ad8ff'))
        # 꼬리 뒤 빛가루
        for ph, off in trail:
            p = (t * 2 + ph) % 1
            px = x0 + L + 4 + p * 20
            py = 31 + bob + off * 6 + math.sin(TAU * (p + ph)) * 2
            put(img, px, py, hexc('#9ff7ff'), (1 - p) * 0.9)
        return img

    return dict(id='space_whale', title='우주를 헤엄치는 고래', fps=12, N=N, fn=frame,
                desc='성운 사이를 고래 한 마리가 유영합니다. 옆구리의 빛점이 차례로 깜빡이고 꼬리 뒤로 빛가루가 흩어집니다.')


# 6. 벚꽃 나무 -------------------------------------------------------------
def cherry():
    W, H, N = 64, 80, 32
    rng = np.random.default_rng(6)
    xx, yy = grid(W, H)
    bg = vgrad(W, H, pal('#7ab8e8', '#a6cdec', '#cfdcef', '#f2d6e4', '#fbe4ec'), 0, 66)
    hills = poly(W, H, [(0, 62), (14, 56), (30, 60), (46, 54), (64, 59), (64, 70), (0, 70)])
    bg[hills] = hexc('#b8c4e4')
    ground = yy >= 66
    bg[ground] = ramp((yy - 66) / 14 + fbm(W, H, rng, (4, 2)) * 0.3, pal('#a8d48a', '#8cc07a', '#6aa864'))[ground]
    trunk = poly(W, H, [(27, 80), (29, 64), (30, 50), (31, 40), (34, 40), (34, 52), (36, 66), (39, 80)])
    bg[trunk] = hexc('#5b3a42')
    bg[trunk & (xx > 33)] = hexc('#3f2830')
    for (a, b, c, d) in ((31, 46, 18, 32), (33, 44, 47, 30), (32, 42, 28, 24), (33, 47, 54, 40), (31, 50, 10, 42)):
        line(bg, a, b, c, d, hexc('#4a2e38'))
        line(bg, a + 1, b, c + 1, d, hexc('#4a2e38'))
    blobs = []
    for _ in range(46):
        ang = rng.random() * TAU
        r = rng.random() ** 0.6
        blobs.append((32 + math.cos(ang) * 25 * r, 28 + math.sin(ang) * 16 * r, 3 + rng.random() * 4))
    blobs.sort(key=lambda b: b[1])
    canopy = np.zeros((H, W), bool)
    for bx, by, br in blobs:
        m = disc(W, H, bx, by, br)
        canopy |= m
        lit = disc(W, H, bx - br * 0.35, by - br * 0.35, br * 0.75)
        bg[m] = hexc('#e888ac')
        bg[m & lit] = hexc('#f6b0c8')
        bg[m & disc(W, H, bx - br * 0.45, by - br * 0.5, br * 0.35)] = hexc('#fde0ea')
    shadow = canopy & ~np.roll(canopy, -2, 0)
    bg[shadow] = hexc('#c86890')
    # 벤치
    bg[71, 44:58] = hexc('#8a5a3a')
    bg[69, 44:58] = hexc('#a86e48')
    bg[72:75, 45] = hexc('#4a3020')
    bg[72:75, 56] = hexc('#4a3020')
    for _ in range(40):
        put(bg, rng.integers(0, W), rng.integers(67, 80), hexc('#f6b0c8'))
    sparkle = [(int(bx + rng.integers(-2, 3)), int(by + rng.integers(-2, 3)), rng.random()) for bx, by, _ in blobs[:30]]
    petals = [(rng.random() * W, rng.random() * H, rng.random(), int(rng.integers(0, 2)), int(rng.integers(1, 3))) for _ in range(36)]

    def frame(t):
        img = bg.copy()
        for x, y, ph in sparkle:
            if (t * 2 + ph) % 1 < 0.2:
                put(img, x, y, hexc('#ffffff'), 0.8)
        for x0, y0, ph, drift, k in petals:
            y = (y0 + t * H * k) % H
            x = (x0 + math.sin(TAU * (t * 2 + ph)) * 3 + t * W * drift) % W
            col = hexc('#ffc8da') if k == 1 else hexc('#ff9ec0')
            put(img, x, y, col)
            if math.sin(TAU * (t * 4 + ph)) > 0:
                put(img, x + 1, y, col, 0.8)
            else:
                put(img, x, y + 1, col, 0.8)
        return img

    return dict(id='cherry', title='벚꽃 그늘', fps=10, N=N, fn=frame,
                desc='봄날 언덕 위 벚나무. 꽃잎이 바람을 타고 흩날리며 벤치 위로 떨어집니다.')


# 7. 눈 오는 오두막 ---------------------------------------------------------
def snow_cabin():
    W, H, N = 80, 64, 32
    rng = np.random.default_rng(7)
    xx, yy = grid(W, H)
    bg = vgrad(W, H, pal('#0b1230', '#18245a', '#2c3c78', '#4a5a90'), 0, 44)
    stars = Stars(rng, 25, W, 26)
    hill_far = poly(W, H, [(0, 42), (18, 36), (40, 40), (60, 34), (80, 39), (80, 64), (0, 64)])
    hill_near = poly(W, H, [(0, 50), (30, 46), (56, 48), (80, 45), (80, 64), (0, 64)])
    tex = fbm(W, H, rng, (8, 4))
    bg[hill_far] = ramp(0.3 + tex * 0.3, pal('#6a7aac', '#8494c0', '#9caad0'))[hill_far]
    pines = []
    for x, s in ((6, 1.0), (12, 0.8), (64, 1.1), (72, 0.9), (54, 0.6)):
        for k in range(3):
            w0 = (7 - k * 1.8) * s
            y0 = 48 - k * 5 * s
            p = poly(W, H, [(x - w0, y0), (x, y0 - 8 * s), (x + w0, y0)])
            pines.append(p)
    tree = np.zeros((H, W), bool)
    for p in pines:
        tree |= p
    bg[tree] = hexc('#163232')
    snowcap = tree & ~np.roll(tree, 1, 0)
    snowcap |= np.roll(snowcap, 1, 0) & tree
    bg[snowcap] = hexc('#dfe8f8')
    bg[hill_near] = ramp(0.35 + tex * 0.4 + (yy - 46) / 50, pal('#eef4ff', '#d6e2f6', '#b4c4e6'))[hill_near]
    # 오두막
    walls = (xx >= 30) & (xx < 50) & (yy >= 37) & (yy < 49)
    bg[walls] = hexc('#5a3828')
    for y in range(38, 49, 2):
        bg[y, 30:50] = hexc('#46281c')
    roof = poly(W, H, [(27, 38), (40, 27), (53, 38)])
    bg[roof] = hexc('#e8f0ff')
    bg[roof & (yy > 35)] = hexc('#c4d2ec')
    bg[38, 28:52] = hexc('#3a2418')
    for x in range(29, 51, 3):
        bg[39:39 + (x % 2) + 1, x] = hexc('#cfe4ff')
    chimney = (xx >= 45) & (xx < 48) & (yy >= 27) & (yy < 33)
    bg[chimney] = hexc('#6a4a40')
    bg[26, 44:49] = hexc('#e8f0ff')
    door = (xx >= 33) & (xx < 37) & (yy >= 42) & (yy < 49)
    bg[door] = hexc('#2e1a12')
    flakes = [(rng.random() * W, rng.random() * H, int(rng.integers(1, 3)), rng.random()) for _ in range(70)]
    path = [(36 - i * 0.6 + (i % 2), 50 + i * 1.4) for i in range(10)]
    for px, py in path:
        put(bg, px, py, hexc('#a8b8dc'))

    def frame(t):
        img = bg.copy()
        stars.draw(img, t)
        f = 0.85 + 0.1 * math.sin(TAU * t * 2) + 0.05 * math.sin(TAU * t * 5)
        add(img, qa(radial(W, H, 43, 47, 14) ** 2 * 0.6 * f, 4) * hill_near, hexc('#ff9a4a'))
        win = (xx >= 40) & (xx < 46) & (yy >= 41) & (yy < 46)
        img[win] = hexc('#ffd27a') * f + hexc('#ff8a3a') * (1 - f)
        img[43, 40:46] = hexc('#46281c')
        img[41:46, 42:44] = hexc('#46281c')
        img[46, 39:47] = hexc('#e8f0ff')
        # 굴뚝 연기
        for i in range(5):
            p = (t + i / 5) % 1
            cx = 46.5 + p * 10 + math.sin(TAU * (p + i * 0.2)) * 1.5
            cy = 25 - p * 22
            r = 1.2 + p * 3
            m = disc(W, H, cx, cy, r)
            over(img, m * qa(np.full((H, W), 0.65 * (1 - p), np.float32), 4), hexc('#b8c0d8'))
        for x0, y0, k, ph in flakes:
            y = (y0 + t * H * k) % H
            x = (x0 + math.sin(TAU * (t * 2 + ph)) * 2) % W
            put(img, x, y, hexc('#ffffff'), 0.9 if k == 2 else 0.6)
            if k == 2 and ph > 0.7:
                put(img, x + 1, y, hexc('#ffffff'), 0.5)
        return img

    return dict(id='snow_cabin', title='눈 내리는 오두막', fps=10, N=N, fn=frame,
                desc='눈 덮인 언덕의 작은 오두막. 창문 불빛이 흔들리고 굴뚝에서 연기가 피어오릅니다.')


# 8. 어항 속 금붕어 --------------------------------------------------------
def goldfish():
    W, H, N = 64, 64, 32
    rng = np.random.default_rng(8)
    xx, yy = grid(W, H)
    bg = vgrad(W, H, pal('#1f2e3e', '#26384a', '#2e4256'), 0, 52)
    table = yy >= 54
    bg[table] = ramp((yy - 54) / 10 + fbm(W, H, rng, (8, 3)) * 0.3, pal('#8a5a3a', '#6e4630', '#523222'))[table]
    bg[54, :] = hexc('#a87048')
    bowl = disc(W, H, 32, 33, 23)
    water = bowl & (yy >= 16)
    gravel = water & (yy >= 50)
    gtex = rng.integers(0, 4, (H, W))
    gcols = pal('#d8a86a', '#b48a5a', '#e8c890', '#8a6a4a')
    weeds = [(22, 50, 16, 0.0), (25, 50, 11, 0.4), (42, 50, 14, 0.7), (45, 50, 9, 0.2)]
    bubbles = [(rng.random() * 30 + 17, rng.random(), int(rng.integers(1, 3))) for _ in range(10)]
    fishes = [(0.0, 12, 6, '#ff7a2a', '#ffb06a'), (0.45, 9, 4, '#ff9a3a', '#fff0d0')]

    def frame(t):
        img = bg.copy()
        add(img, qa(radial(W, H, 32, 56, 26) * 0.25, 3) * table, hexc('#5aa6c8'))
        wcol = ramp((yy - 16) / 36, pal('#7ad0e8', '#4aa6c8', '#2a7aa6', '#1c5a86'))
        img[water] = wcol[water]
        caust = water & (np.sin(xx * 0.6 + TAU * t) + np.sin(yy * 0.9 - xx * 0.3 - TAU * t * 2) > 1.4)
        img[caust] = img[caust] * 0.7 + hexc('#bff0ff') * 0.3
        img[gravel] = gcols[gtex[gravel]]
        for wx, wy, ln, ph in weeds:
            for j in range(ln):
                sx = wx + math.sin(TAU * t + j * 0.35 + ph * 6) * (j / ln) * 2.5
                put(img, sx, wy - j, hexc('#3aa05a') if j % 3 else hexc('#6ad07a'))
                put(img, sx + 1, wy - j, hexc('#2a7a46'))
        for ph0, rx, ry, c1, c2 in fishes:
            a = TAU * (t + ph0)
            fx = 32 + rx * math.cos(a)
            fy = 34 + ry * math.sin(a * 2) * 0.6 + (ph0 * 8 - 3)
            face = -1 if math.sin(a) > 0 else 1
            b = ellipse(W, H, fx, fy, 3.6, 2.3)
            img[b & water] = hexc(c1)
            img[b & water & (yy < fy - 0.5)] = hexc(c2)
            flap = math.sin(TAU * t * 6 + ph0 * 5) * 1.5
            tx = fx - face * 3.5
            tl = poly(W, H, [(tx, fy), (tx - face * 4, fy - 2.5 + flap), (tx - face * 4, fy + 2.5 + flap)])
            img[tl & water] = hexc(c1) * 0.85
            put(img, fx + face * 2, fy - 0.5, hexc('#101018'))
        for bx, ph, k in bubbles:
            p = (t * k + ph) % 1
            by = 50 - p * 34
            x = bx + math.sin(TAU * (p * 2 + ph)) * 1
            if water[int(by) % H, int(x) % W]:
                put(img, x, by, hexc('#e8fbff'), 0.9)
                if k == 1:
                    put(img, x + 1, by, hexc('#a8e8ff'), 0.5)
        ring = bowl & ~disc(W, H, 32, 33, 22)
        img[ring] = img[ring] * 0.5 + hexc('#cfefff') * 0.5
        surf = water & (yy < 17)
        img[surf] = hexc('#bff0ff')
        hl = disc(W, H, 20, 24, 5) & ~disc(W, H, 21.5, 25.5, 5) & bowl
        img[hl] = hexc('#ffffff')
        rim = ellipse(W, H, 32, 12, 11, 1.6)
        img[rim] = hexc('#cfefff')
        img[ellipse(W, H, 32, 12, 9.5, 0.8)] = hexc('#2e4256')
        return img

    return dict(id='goldfish', title='어항 속 금붕어', fps=10, N=N, fn=frame,
                desc='둥근 어항 안에서 금붕어 두 마리가 천천히 원을 그립니다. 수초가 흔들리고 기포가 올라옵니다.')


# 9. 오로라 ---------------------------------------------------------------
def aurora():
    W, H, N = 96, 64, 32
    rng = np.random.default_rng(9)
    xx, yy = grid(W, H)
    sky = vgrad(W, H, pal('#02050f', '#06121f', '#0a1f2e', '#10303c'), 0, 46)
    stars = Stars(rng, 60, W, 40)
    m1 = poly(W, H, [(0, 46), (10, 34), (18, 39), (30, 28), (44, 40), (56, 33), (68, 41), (82, 30), (96, 38), (96, 47), (0, 47)])
    m2 = poly(W, H, [(0, 47), (14, 41), (26, 45), (40, 38), (58, 46), (76, 40), (96, 46), (96, 48), (0, 48)])
    tex0 = fbm(W, H, rng, (4, 2))
    snow1 = m1 & (yy < 34.5 + tex0 * 4)
    tex = fbm(W, H, rng, (6, 3))

    def frame(t):
        img = sky.copy()
        stars.draw(img, t, 2)
        yb = 24 + 4 * np.sin(xx * 0.07 + TAU * t) + 3 * np.sin(xx * 0.13 - TAU * t * 2 + 1)
        L = 16 + 5 * np.sin(xx * 0.05 + TAU * t + 2)
        rel = (yb - yy) / L
        ray = 0.55 + 0.45 * np.sin(xx * 0.8 + TAU * t * 3) * np.sin(xx * 0.23 - TAU * t)
        I = np.where((rel >= 0) & (rel <= 1), np.clip(1 - rel, 0, 1) ** 1.3 * ray, 0)
        I = np.where((rel < 0) & (rel > -0.12), (1 + rel / 0.12) * 0.9, I)
        g = qa(I, 6)
        add(img, g * (1 - np.clip(rel, 0, 1)), hexc('#3affa0') * 0.9)
        add(img, g * np.clip(rel, 0, 1) * 0.8, hexc('#9a4aff') * 0.7)
        img[m1] = ramp(0.3 + tex * 0.4 + (yy - 30) / 40, pal('#2a4256', '#1c3044', '#121f2e'))[m1]
        img[snow1] = ramp(np.clip((xx % 7) / 7 * 0 + tex * 0.8, 0, 1), pal('#c8dce8', '#8aa8bc', '#5a7a90'))[snow1]
        img[m2] = hexc('#050b12')
        # 호수 반사
        src = np.clip((2 * 47 - yy).astype(int), 0, H - 1)
        rip = np.round(np.sin(yy * 1.4 + TAU * t * 2) * 1.2).astype(int)
        sx = np.clip((xx + rip).astype(int), 0, W - 1)
        lake = yy >= 48
        img[lake] = img[src, sx][lake] * 0.55 + hexc('#04101a') * 0.45
        lines_ = lake & (np.sin(xx * 0.3 + yy * 3 + TAU * t) > 0.92)
        img[lines_] = img[lines_] * 0.6 + hexc('#3a6a7a') * 0.4
        img[48, :] = img[48, :] * 0.6
        # 텐트 불빛
        tent = poly(W, H, [(70, 47), (73, 43), (76, 47)])
        img[tent] = hexc('#ffb05a')
        add(img, qa(radial(W, H, 73, 46, 6) * 0.5, 3), hexc('#ff9a3a'))
        return img

    return dict(id='aurora', title='북쪽 하늘의 오로라', fps=10, N=N, fn=frame,
                desc='눈 쌓인 산 너머로 초록빛 오로라가 커튼처럼 일렁입니다. 잔잔한 호수에 그 빛이 비칩니다.')


# 10. 밤기차 창밖 ---------------------------------------------------------
def night_train():
    W, H, N = 96, 64, 48
    rng = np.random.default_rng(10)
    xx, yy = grid(W, H)
    sky = vgrad(W, H, pal('#0e0b26', '#1e1646', '#3a2160', '#6a2e70', '#9a4a72'), 4, 44)

    def skyline(minh, maxh, minw, maxw, wprob, seed):
        r = np.random.default_rng(seed)
        m = np.zeros((H, W), bool)
        lights = np.zeros((H, W), bool)
        x = 0
        while x < W:
            bw = int(r.integers(minw, maxw))
            bh = int(r.integers(minh, maxh))
            x1 = min(W, x + bw)
            m[44 - bh:44, x:x1] = True
            for wy in range(44 - bh + 2, 43, 3):
                for wx in range(x + 1, x1 - 1, 2):
                    if r.random() < wprob:
                        lights[wy, wx] = True
            x += bw
        return m, lights

    far, farL = skyline(6, 18, 4, 9, 0.25, 11)
    mid, midL = skyline(3, 12, 6, 14, 0.35, 12)
    poles = [(int(rng.integers(0, W)),) for _ in range(2)]

    def frame(t):
        img = sky.copy()
        add(img, qa(radial(W, H, 70, 12, 10) ** 2 * 0.4), hexc('#c8b8ff'))
        img[disc(W, H, 70, 12, 3.2)] = hexc('#f0e8ff')
        s1 = int(round(t * W)) % W
        s2 = int(round(t * W * 2)) % W
        f = np.roll(far, s1, 1)
        fl = np.roll(farL, s1, 1)
        img[f] = hexc('#2a1c48')
        img[f & fl] = hexc('#c89aff')
        m = np.roll(mid, s2, 1)
        ml = np.roll(midL, s2, 1)
        img[m] = hexc('#170f2a')
        img[m & ml] = hexc('#ffc46a')
        # 선로 옆 땅과 지나가는 전봇대
        img[44:, :] = hexc('#0a0716')
        lines_ = (yy >= 45) & ((xx + t * W * 4) % 12 < 6) & (yy < 47)
        img[lines_] = hexc('#1a1430')
        for i, (p0,) in enumerate(poles):
            px = (p0 + t * W * 4) % (W + 20) - 10
            img[8:46, max(0, int(px)):max(0, int(px) + 2)] = hexc('#05030c')
            img[10, max(0, int(px) - 3):max(0, int(px) + 5)] = hexc('#05030c')
        # 창틀과 실내
        win = poly(W, H, [(10, 6), (86, 6), (88, 8), (88, 44), (86, 46), (10, 46), (8, 44), (8, 8)])
        interior = ~win
        img[interior] = ramp(yy / H * 0.5 + 0.3, pal('#2a2632', '#22202a', '#1a1820'))[interior]
        edge = win & ~np.roll(win, 1, 0) | win & ~np.roll(win, -1, 1) | win & ~np.roll(win, 1, 1)
        img[edge] = hexc('#4a4658')
        img[47:49, 6:90] = hexc('#3a3644')
        img[47, 6:90] = hexc('#5a5668')
        # 창에 비친 실내 (흐릿한 반사)
        refl = win & ((xx - yy * 0.6) % 30 < 2)
        img[refl] = img[refl] * 0.85 + hexc('#8a88a8') * 0.15
        # 손잡이 흔들림
        sw = math.sin(TAU * t * 2) * 1.5
        line(img, 48, 0, 48 + sw, 4, hexc('#7a768a'))
        hx = 48 + sw * 1.4
        for dx, dy in ((-1, 5), (1, 5), (-1, 6), (1, 6), (0, 7), (0, 4)):
            put(img, hx + dx, dy, hexc('#c8c4d8'))
        # 좌석 등받이
        seat = poly(W, H, [(0, 52), (30, 50), (34, 64), (0, 64)])
        img[seat] = hexc('#3a2a4a')
        img[seat & (yy < 53)] = hexc('#5a4268')
        seat2 = poly(W, H, [(96, 52), (66, 50), (62, 64), (96, 64)])
        img[seat2] = hexc('#3a2a4a')
        img[seat2 & (yy < 53)] = hexc('#5a4268')
        return img

    return dict(id='night_train', title='밤기차 창밖', fps=12, N=N, fn=frame,
                desc='달리는 밤기차 창밖으로 도시 불빛이 겹겹이 지나갑니다. 가까운 것일수록 빠르게 흘러갑니다.')


PIECES_A = [lighthouse, alley, campfire, cat_window, space_whale, cherry, snow_cabin, goldfish, aurora, night_train]
