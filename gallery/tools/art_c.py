"""4관 직접 그린 작품: 일본 80~90년대 감성의 도시와 방 (해상도를 높인 버전)."""
import math
import numpy as np
from pixlib import *


def lit_windows(img, rng, x0, x1, y0, y1, step=(4, 4), prob=0.4, cols=('#ffd88a', '#ffc46a', '#fff0c0')):
    out = []
    for y in range(y0, y1, step[1]):
        for x in range(x0, x1, step[0]):
            if rng.random() < prob:
                c = hexc(cols[rng.integers(0, len(cols))])
                img[y:y + 2, x:x + 2] = c
                out.append((x, y, rng.random()))
    return out


def wire(img, x0, y0, x1, y1, sag, col, a=1.0):
    n = int(abs(x1 - x0)) + 1
    for i in range(n + 1):
        k = i / n
        put(img, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k + sag * 4 * k * (1 - k), col, a)


# 1. 해 질 녘 건널목 -----------------------------------------------------
def crossing():
    W, H, N = 192, 128, 48
    rng = np.random.default_rng(101)
    xx, yy = grid(W, H)
    bg = vgrad(W, H, pal('#24204a', '#4a3068', '#8a4474', '#d0687a', '#f4a074', '#ffd28a'), 0, 80)
    add(bg, qa(radial(W, H, 150, 78, 60) ** 2 * 0.5, 4), hexc('#ffb070'))
    # 먼 마을 지붕
    town = np.zeros((H, W), bool)
    x = 0
    roofs = []
    while x < W:
        w0 = int(rng.integers(10, 22))
        h0 = int(rng.integers(6, 16))
        town |= (xx >= x) & (xx < x + w0) & (yy >= 80 - h0) & (yy < 82)
        town |= poly(W, H, [(x - 1, 80 - h0), (x + w0 / 2, 80 - h0 - 5), (x + w0 + 1, 80 - h0)])
        roofs.append((x, w0, h0))
        x += w0 + int(rng.integers(0, 4))
    bg[town] = hexc('#3a2a48')
    wins = []
    for x, w0, h0 in roofs:
        wins += lit_windows(bg, rng, x + 2, x + w0 - 2, 82 - h0 + 2, 79, (4, 4), 0.3)
    # 땅, 선로
    bg[82:, :] = ramp(np.clip((yy[82:] - 82) / 46, 0, 1) + fbm(W, H, rng, (6, 3))[82:] * 0.2, pal('#4a3a40', '#3a2e34', '#2a2228'))
    road = poly(W, H, [(78, 128), (100, 84), (116, 84), (150, 128)])
    bg[road] = ramp(np.clip((yy - 84) / 44, 0, 1), pal('#5a4a52', '#4a3c44', '#3a3038'))[road]
    for y in range(92, 128, 6):
        k = (y - 84) / 44
        cx = 108 + k * 6
        bg[y:y + 2, int(cx - 1):int(cx + 1)] = hexc('#e8dcc0')
    bg[86:94, :] = hexc('#3a3038')
    for x in range(0, W, 5):
        bg[87:93, x:x + 2] = hexc('#5a4438')
    for ry in (88, 91):
        bg[ry, :] = hexc('#c8b8b0')
        bg[ry + 1, :] = hexc('#6a5a60')
    # 전봇대와 전선
    poles = [(18, 30), (176, 34)]
    for px, top in poles:
        bg[top:88, px:px + 2] = hexc('#2a2028')
        bg[top + 3, px - 5:px + 7] = hexc('#2a2028')
        bg[top + 8, px - 4:px + 6] = hexc('#2a2028')
    for dy in (3, 8):
        wire(bg, 12, 33 + dy, 182, 37 + dy, 6, hexc('#2a2028'))
    wire(bg, 0, 20, 192, 26, 4, hexc('#3a2838'))
    crows = [(60, 38), (66, 38), (128, 40)]
    for cx, cy in crows:
        bg[cy - 2:cy, cx:cx + 3] = hexc('#1a1018')
        put(bg, cx + 3, cy - 2, hexc('#1a1018'))
    # 건널목 경보기 (왼쪽)
    sx = 66
    signal_pole = (xx >= sx) & (xx < sx + 2) & (yy >= 50) & (yy < 104)
    stripe = ((yy // 3) % 2 == 0)
    bg[signal_pole & stripe] = hexc('#f0d040')
    bg[signal_pole & ~stripe] = hexc('#1a1418')
    cross = np.zeros((H, W), bool)
    for d in range(-7, 8):
        for w0 in (0, 1):
            cross[48 + d, sx + 1 + d + w0] = True
            cross[48 + d, sx + 1 - d + w0] = True
    bg[cross] = hexc('#f0d040')
    bg[cross & ((xx + yy) % 4 < 2)] = hexc('#1a1418')
    bg[58:66, sx - 9:sx + 11] = hexc('#1a1418')
    lamps = [(sx - 5, 62), (sx + 7, 62)]
    for lx, ly in lamps:
        bg[disc(W, H, lx, ly, 3.2)] = hexc('#4a1818')
    # 차단기 (내려간 상태)
    bar_y = 98
    arm = (yy >= bar_y) & (yy < bar_y + 2) & (xx >= sx + 2) & (xx < 152)
    bg[arm & ((xx // 4) % 2 == 0)] = hexc('#f0d040')
    bg[arm & ((xx // 4) % 2 == 1)] = hexc('#1a1418')
    bg[bar_y - 2:bar_y + 4, sx - 2:sx + 4] = hexc('#3a3038')

    def train_mask(ox):
        body = np.zeros((H, W), bool)
        win = np.zeros((H, W), bool)
        for c in range(3):
            x0 = ox + c * 70
            body |= (xx >= x0) & (xx < x0 + 66) & (yy >= 62) & (yy < 86)
            for wx in range(int(x0) + 6, int(x0) + 60, 9):
                win |= (xx >= wx) & (xx < wx + 6) & (yy >= 66) & (yy < 73)
        return body, win

    def frame(t):
        img = bg.copy()
        on = (int(t * N) // 4) % 2
        for j, (lx, ly) in enumerate(lamps):
            if j == on:
                add(img, qa(radial(W, H, lx, ly, 14) ** 2 * 0.8, 4), hexc('#ff3a2a'))
                img[disc(W, H, lx, ly, 3.2)] = hexc('#ff6a4a')
                put(img, lx - 1, ly - 1, hexc('#ffe0c0'))
        for x, y, ph in wins:
            if (t + ph) % 1 < 0.05:
                img[y:y + 2, x:x + 2] = hexc('#5a4048')
        # 전철이 오른쪽에서 왼쪽으로 지나간다
        p = (t - 0.2) / 0.55
        if 0 <= p <= 1:
            ox = W + 10 - p * (W + 230)
            body, win = train_mask(ox)
            img[body] = hexc('#e8e0d0')
            img[body & (yy >= 76) & (yy < 79)] = hexc('#3a8a5a')
            img[body & (yy >= 79) & (yy < 81)] = hexc('#e8783a')
            img[body & (yy >= 83)] = hexc('#4a4a50')
            img[body & (yy == 62)] = hexc('#a8a0a0')
            img[win] = hexc('#ffe8a8')
            img[win & (yy < 68)] = hexc('#fff6d8')
            for c in range(3):
                x0 = ox + c * 70
                for wx in (x0 + 8, x0 + 54):
                    if 0 <= wx < W:
                        img[86, max(0, int(wx)):max(0, int(wx) + 5)] = hexc('#1a1418')
            # 팬터그래프
            for c in (0, 2):
                px0 = ox + c * 70 + 30
                line(img, px0, 62, px0 + 6, 55, hexc('#2a2028'))
                line(img, px0 + 12, 62, px0 + 6, 55, hexc('#2a2028'))
        return img

    return dict(id='y_crossing', title='해 질 녘 건널목', fps=12, N=N, fn=frame,
                desc='노을 진 동네의 건널목. 경보등이 번갈아 깜빡이고 차단기가 내려간 사이로 전철이 지나갑니다.')


# 2. 다다미방의 밤 ------------------------------------------------------
def tatami_room():
    W, H, N = 160, 120, 32
    rng = np.random.default_rng(102)
    xx, yy = grid(W, H)
    bg = ramp(0.35 + fbm(W, H, rng, (10, 5)) * 0.2 + yy / 400, pal('#2a2840', '#33304a', '#3c3854'))
    # 천장 몰딩과 기둥
    bg[0:6, :] = hexc('#241e2a')
    bg[6, :] = hexc('#4a3a3a')
    for px in (6, 152):
        bg[6:86, px:px + 3] = hexc('#4a3630')
    # 창문 (밤 도시)
    win = (xx >= 14) & (xx < 64) & (yy >= 16) & (yy < 62)
    sky = vgrad(W, H, pal('#0e1030', '#1c1c48', '#3a2a5a'), 16, 62)
    bg[win] = sky[win]
    stars = Stars(rng, 12, W, 40)
    stars.s = [s for s in stars.s if 15 < s[0] < 63 and 17 < s[1] < 40]
    bld = np.zeros((H, W), bool)
    x = 14
    wl = []
    while x < 64:
        bw = int(rng.integers(5, 11))
        bh = int(rng.integers(8, 26))
        bld |= (xx >= x) & (xx < x + bw) & (yy >= 62 - bh) & (yy < 62)
        wl.append((x, bw, bh))
        x += bw
    bg[bld & win] = hexc('#1a1430')
    lights = []
    for x, bw, bh in wl:
        lights += lit_windows(bg, rng, x + 1, min(63, x + bw - 1), 62 - bh + 2, 61, (3, 3), 0.35)
    bg[disc(W, H, 52, 24, 3.5) & win] = hexc('#fff4d8')
    # 쇼지 창살
    for gx in range(14, 65, 12):
        bg[16:62, gx] = hexc('#8a7058')
    for gy in (16, 39, 61):
        bg[gy, 14:65] = hexc('#8a7058')
    bg[14:16, 12:67] = hexc('#a88a6a')
    bg[62:64, 12:67] = hexc('#a88a6a')
    # 포스터
    bg[20:44, 92:110] = hexc('#e8d8c0')
    bg[22:36, 94:108] = vgrad(W, H, pal('#ff8a6a', '#ffb06a', '#5a6ad0'), 22, 36)[22:36, 94:108]
    bg[disc(W, H, 101, 30, 3) & (yy < 36)] = hexc('#fff0b0')
    bg[38:40, 94:106] = hexc('#3a3040')
    bg[41, 94:102] = hexc('#3a3040')
    # 다다미 바닥
    floor = yy >= 86
    bg[floor] = ramp(np.clip((yy - 86) / 34, 0, 1) * 0.7 + fbm(W, H, rng, (4, 2)) * 0.15,
                     pal('#8a8a52', '#767646', '#62623a', '#4e4e30'))[floor]
    for fy in range(88, H, 2):
        bg[fy, :] = bg[fy, :] * 0.94
    bg[86, :] = hexc('#2a2a1e')
    bg[floor & (np.abs(xx - 80 - (yy - 86) * 0.6) < 1)] = hexc('#3a2a1e')
    bg[103, :] = hexc('#3a2a1e') * 0.9 + bg[103, :] * 0.1
    # 코타츠
    top = poly(W, H, [(48, 84), (112, 84), (118, 90), (42, 90)])
    quilt = poly(W, H, [(40, 90), (120, 90), (126, 110), (34, 110)])
    bg[quilt] = hexc('#c8503a')
    bg[quilt & ((xx + yy) % 6 < 2)] = hexc('#a83c2e')
    bg[quilt & (yy > 106)] = hexc('#8a2e24')
    bg[top] = hexc('#8a5a3a')
    bg[84, 48:112] = hexc('#b07a4a')
    # 귤 바구니
    bg[ellipse(W, H, 70, 83, 8, 2.5)] = hexc('#6a4a2a')
    for mx, my in ((66, 80), (72, 80), (69, 77), (75, 81)):
        bg[disc(W, H, mx, my, 2.6)] = hexc('#ff9a2a')
        put(bg, mx - 1, my - 1, hexc('#ffd07a'))
        put(bg, mx, my - 3, hexc('#4a8a3a'))
    # 카세트 플레이어
    bg[78:84, 90:104] = hexc('#c8c4c0')
    bg[79:82, 92:102] = hexc('#3a3a44')
    bg[disc(W, H, 94.5, 80.5, 1.2)] = hexc('#c8c4c0')
    bg[disc(W, H, 99.5, 80.5, 1.2)] = hexc('#c8c4c0')
    # TV 장식장
    bg[66:86, 124:156] = hexc('#5a3a28')
    bg[66, 124:156] = hexc('#7a5238')
    bg[76, 126:154] = hexc('#3a2418')
    tvb = (xx >= 126) & (xx < 154) & (yy >= 44) & (yy < 66)
    bg[tvb] = hexc('#3a3640')
    bg[44, 126:154] = hexc('#5a5664')
    scr = ellipse(W, H, 138, 55, 9.5, 8) & (xx >= 129) & (xx < 148) & (yy >= 47) & (yy < 63)
    bg[47:63, 149:153] = hexc('#2a2630')
    for ky in (50, 54, 58):
        put(bg, 151, ky, hexc('#8a8a90'))
    line(bg, 134, 44, 128, 34, hexc('#8a8a90'))
    line(bg, 142, 44, 150, 32, hexc('#8a8a90'))
    cord_x = 92
    tv_land = fbm(64, 32, rng, (8, 4))

    def frame(t):
        img = bg.copy()
        stars.draw(img, t)
        for x, y, ph in lights:
            if (t + ph) % 1 < 0.1:
                img[y:y + 2, x:x + 2] = hexc('#1a1430')
        # TV 화면: 옆으로 흐르는 게임 화면
        f = 0.85 + 0.15 * math.sin(TAU * t * 4)
        sx = int(t * 64)
        sc = np.zeros((H, W, 3), np.float32)
        sc[:] = vgrad(W, H, pal('#4a8aff', '#8ac8ff', '#c8e8ff'), 47, 63)
        for x in range(129, 148):
            hh = int(56 + tv_land[(x * 2) % 32, (x + sx) % 64] * 6)
            sc[hh:63, x] = hexc('#3aa05a')
            sc[hh, x] = hexc('#8ae07a')
        hero_y = 55 + (1 if (int(t * N) // 4) % 2 else 0)
        sc[hero_y - 3:hero_y, 134:136] = hexc('#ff4a4a')
        sc[hero_y - 4, 134:136] = hexc('#ffd0a0')
        img[scr] = sc[scr] * f
        img[scr & (yy % 2 == 0)] *= 0.82
        glow = qa(radial(W, H, 138, 58, 60) ** 2 * 0.5 * f, 5)
        add(img, glow * ~scr, hexc('#3a6ad0') * 0.6)
        # 형광등 끈
        sw = math.sin(TAU * t) * 1.5
        line(img, cord_x, 6, cord_x + sw, 26, hexc('#c8c0b0'))
        put(img, cord_x + sw, 27, hexc('#ff8a4a'))
        put(img, cord_x + sw, 28, hexc('#ff8a4a'))
        return img

    return dict(id='y_tatami_room', title='다다미방의 겨울밤', fps=8, N=N, fn=frame,
                desc='코타츠 위에 귤과 카세트 플레이어. 브라운관 TV 속 게임 화면이 흘러가고 그 푸른빛이 방을 비춥니다. 창밖엔 도시의 밤이 보입니다.')


# 3. 자판기가 있는 골목 ---------------------------------------------------
def vending():
    W, H, N = 128, 160, 32
    rng = np.random.default_rng(103)
    xx, yy = grid(W, H)
    bg = vgrad(W, H, pal('#0a0c1e', '#141832', '#1e2040'), 0, 60)
    stars = Stars(rng, 18, W, 40)
    wall = (yy >= 34) & (yy < 128)
    bg[wall] = ramp(0.3 + fbm(W, H, rng, (6, 3)) * 0.35, pal('#1a1a24', '#22222e', '#2a2a38'))[wall]
    for y in range(40, 128, 7):
        bg[y, :] = bg[y, :] * 0.8
    bg[34:37, :] = hexc('#3a3444')
    # 옆집 창문 하나
    bg[46:58, 90:108] = hexc('#ffc47a')
    bg[52, 90:108] = hexc('#7a5a3a')
    bg[46:58, 99] = hexc('#7a5a3a')
    ground = yy >= 128
    bg[ground] = ramp((yy - 128) / 32 + fbm(W, H, rng, (6, 2)) * 0.2, pal('#2a2a34', '#22222a', '#1a1a20'))[ground]
    bg[128, :] = hexc('#3a3a48')
    # 전선과 가로등
    bg[0:128, 112:114] = hexc('#1a1820')
    bg[18, 100:114] = hexc('#1a1820')
    wire(bg, 0, 14, 113, 20, 6, hexc('#1a1820'))
    wire(bg, 0, 26, 113, 24, 5, hexc('#1a1820'))
    # 자판기 두 대
    machines = [(14, '#e8eef4', '#2a6ad0'), (52, '#d83a3a', '#ffe0d0')]
    cans = []
    for mx, body, accent in machines:
        bg[66:128, mx:mx + 34] = hexc(body)
        bg[66:128, mx + 32:mx + 34] = hexc(body) * 0.7
        bg[66:72, mx + 2:mx + 32] = hexc(accent)
        bg[74:104, mx + 3:mx + 31] = hexc('#f4f8ff')
        for r in range(3):
            for c in range(6):
                col = ['#ff5a4a', '#ffd04a', '#4ab0ff', '#5ad07a', '#ffffff', '#8a5a3a'][(r * 2 + c + mx) % 6]
                cx = mx + 5 + c * 4
                cy = 76 + r * 10
                bg[cy:cy + 6, cx:cx + 3] = hexc(col)
                bg[cy, cx:cx + 3] = hexc('#c8c8c8')
                bg[cy + 7, cx:cx + 3] = hexc('#ff4a3a') if (r + c) % 3 else hexc('#3aff6a')
                cans.append((cx + 1, cy + 7, rng.random()))
        bg[106:112, mx + 22:mx + 30] = hexc('#2a2a30')
        bg[118:124, mx + 6:mx + 26] = hexc('#1a1a20')
        bg[108, mx + 5:mx + 15] = hexc('#3a3a44')
    moths = [(rng.random(), rng.random() * 0.5 + 0.5, int(rng.integers(1, 3))) for _ in range(5)]

    def frame(t):
        img = bg.copy()
        stars.draw(img, t)
        flick = 0.25 if 0.62 < t < 0.66 or 0.7 < t < 0.72 else 1.0
        add(img, qa(radial(W, H, 50, 100, 70) ** 2 * 0.55, 5), hexc('#c8e4ff'))
        add(img, qa(ellipse(W, H, 50, 134, 46, 8) * 0.25, 3) * ground, hexc('#e0f0ff'))
        if flick > 0.5:
            add(img, qa(radial(W, H, 106, 22, 30) ** 2 * 0.6, 4), hexc('#ffe8b0'))
        img[19:22, 100:108] = hexc('#fff4d0') * flick + hexc('#3a3a30') * (1 - flick)
        for x, y, ph in cans:
            if (t * 2 + ph) % 1 < 0.15:
                put(img, x, y, hexc('#ffffff'))
        # 나방
        for ph, r, k in moths:
            a = TAU * (t * k + ph)
            put(img, 50 + math.cos(a) * 26 * r, 92 + math.sin(a * 2) * 14 * r, hexc('#f0e8d8'))
            put(img, 106 + math.cos(-a) * 6, 26 + math.sin(-a) * 3, hexc('#e0d8c8'))
        # 고양이 (자판기 옆)
        cx, cy = 96, 127
        img[ellipse(W, H, cx, cy - 4, 5, 4)] = hexc('#0e0e14')
        img[disc(W, H, cx - 1, cy - 10, 3.2)] = hexc('#0e0e14')
        img[poly(W, H, [(cx - 4, cy - 11), (cx - 3.5, cy - 15), (cx - 1.5, cy - 12)])] = hexc('#0e0e14')
        img[poly(W, H, [(cx - 0.5, cy - 12), (cx + 1.5, cy - 15), (cx + 2, cy - 11)])] = hexc('#0e0e14')
        put(img, cx - 2, cy - 10, hexc('#d8f04a'))
        put(img, cx, cy - 10, hexc('#d8f04a'))
        sw = math.sin(TAU * t) * 3
        for j in range(8):
            put(img, cx + 4 + j, cy - 1 - j * 0.3 + math.sin(j * 0.6) * sw * j / 8, hexc('#0e0e14'))
        return img

    return dict(id='y_vending', title='자판기 불빛 골목', fps=8, N=N, fn=frame,
                desc='한밤 주택가 골목에 자판기 두 대가 환하게 켜져 있습니다. 나방이 불빛을 맴돌고, 옆에 앉은 고양이가 꼬리를 흔듭니다.')


# 4. 비 오는 편의점 -------------------------------------------------------
def konbini():
    W, H, N = 192, 128, 24
    rng = np.random.default_rng(104)
    xx, yy = grid(W, H)
    bg = vgrad(W, H, pal('#0c0e1c', '#161a30', '#20243e'), 0, 40)
    # 건물
    bldg = (xx >= 24) & (xx < 172) & (yy >= 14) & (yy < 96)
    bg[bldg] = ramp(0.3 + fbm(W, H, rng, (8, 4)) * 0.3, pal('#2a2a38', '#32323e', '#3a3a48'))[bldg]
    for y in range(14, 40, 9):
        for x in range(30, 168, 12):
            if rng.random() < 0.4:
                bg[y:y + 5, x:x + 8] = hexc('#ffd8a0') if rng.random() < 0.7 else hexc('#a8d0ff')
    # 간판 띠 (세 가지 색 줄무늬)
    bg[42:52, 24:172] = hexc('#f4f4f0')
    bg[44:46, 24:172] = hexc('#3aa05a')
    bg[46:48, 24:172] = hexc('#ff8a2a')
    bg[48:50, 24:172] = hexc('#2a6ad0')
    # 유리창과 진열대
    glass = (xx >= 28) & (xx < 168) & (yy >= 54) & (yy < 94)
    bg[glass] = hexc('#f4f8ec')
    for sy in (62, 72, 82):
        bg[sy:sy + 2, 30:120] = hexc('#a8b0b8')
        for x in range(31, 119, 3):
            bg[sy - 5:sy, x:x + 2] = hexc(['#ff6a5a', '#ffd04a', '#5ab0ff', '#7ad07a', '#ff9ad0', '#ffffff'][(x // 3 + sy) % 6])
    bg[56:94, 124:126] = hexc('#8a9098')
    bg[56:94, 146:148] = hexc('#8a9098')
    bg[58:66, 150:164] = hexc('#ffe070')  # 포스터
    bg[68:90, 128:144] = hexc('#e0e8f0')  # 자동문
    bg[54, 28:168] = hexc('#8a9098')
    bg[94:96, 24:172] = hexc('#5a5a64')
    ground = yy >= 96
    bg[ground] = ramp((yy - 96) / 32, pal('#2a2a34', '#1e1e28', '#16161e'))[ground]
    # 자전거
    for cx in (40, 54):
        rim = disc(W, H, cx, 104, 5) & ~disc(W, H, cx, 104, 4)
        bg[rim] = hexc('#c8c8d0')
    line(bg, 40, 104, 47, 97, hexc('#d83a3a'))
    line(bg, 47, 97, 54, 104, hexc('#d83a3a'))
    line(bg, 44, 97, 51, 97, hexc('#d83a3a'))
    line(bg, 51, 97, 53, 94, hexc('#c8c8d0'))
    bg[96, 43:47] = hexc('#1a1a20')
    drops = [(rng.random() * W, rng.random() * H, int(rng.integers(1, 3))) for _ in range(120)]
    ripples = [(int(rng.integers(0, W)), int(rng.integers(100, 127)), rng.random()) for _ in range(20)]

    def frame(t):
        img = bg.copy()
        add(img, qa(radial(W, H, 96, 96, 90) ** 2 * 0.45, 4) * ground, hexc('#e8f4ff'))
        # 젖은 바닥에 비친 가게
        src = np.clip((2 * 95 - yy).astype(int), 0, H - 1)
        rip = np.round(np.sin(yy * 0.9 + TAU * t * 2) * 1.2).astype(int)
        sxm = np.clip((xx + rip).astype(int), 0, W - 1)
        refl = ground & (yy > 97)
        img[refl] = img[refl] * 0.75 + img[src, sxm][refl] * 0.22 * (1 - (yy[refl] - 96)[:, None] / 40)
        # 우산 쓴 손님이 걸어간다
        px = (t * (W + 30)) - 15
        bob = 1 if (int(t * N) % 2) else 0
        img[poly(W, H, [(px - 2, 100 + bob), (px + 2, 100 + bob), (px + 3, 116), (px - 3, 116)])] = hexc('#0e0e16')
        img[114:118, int(px) - 2:int(px)] = hexc('#0e0e16')
        umb = mask(W, H, lambda d, s: d.pieslice([((px - 9) * s, 90 * s + bob * s), ((px + 9) * s, 104 * s + bob * s)], 180, 360, fill=255), 4) > 0.5
        img[umb] = hexc('#3a8ad0')
        img[umb & (yy < 94)] = hexc('#6ab0f0')
        for dx, dy, s in drops:
            y = (dy + t * H * (s + 1)) % H
            x = (dx - y * 0.15) % W
            for j in range(2 + s * 2):
                put(img, x + j * 0.15, y - j, hexc('#a8bce8') if s == 2 else hexc('#6a7aa8'), 0.6 - j * 0.08)
        for x, y, ph in ripples:
            p = (t * 2 + ph) % 1
            if p < 0.3:
                r = 1 + p * 8
                put(img, x - r, y, hexc('#a8bce8'), 0.6)
                put(img, x + r, y, hexc('#a8bce8'), 0.6)
        return img

    return dict(id='y_konbini', title='비 오는 밤의 편의점', fps=12, N=N, fn=frame,
                desc='비 내리는 밤, 동네 편의점만 환하게 불을 밝혔습니다. 젖은 바닥에 가게 불빛이 번지고 우산 쓴 손님이 지나갑니다.')


# 5. 바닷가를 달리는 전철 ---------------------------------------------------
def seaside_train():
    W, H, N = 192, 112, 48
    rng = np.random.default_rng(105)
    xx, yy = grid(W, H)
    bg = vgrad(W, H, pal('#2a7ad8', '#4a9ae8', '#7ac0f4', '#b8e0fa'), 0, 54)
    for cx, cy, s in ((40, 22, 1.4), (120, 16, 1.0), (168, 30, 0.8)):
        cl = np.zeros((H, W), bool)
        for dx, dy, r in ((-8, 2, 5), (-2, -3, 7), (6, -1, 6), (12, 3, 4), (0, 3, 6)):
            cl |= disc(W, H, cx + dx * s, cy + dy * s, r * s)
        bg[cl] = hexc('#ffffff')
        bg[cl & (yy > cy + 2 * s)] = hexc('#d8e8f8')
    bg[poly(W, H, [(0, 54), (30, 46), (60, 50), (80, 54)])] = hexc('#6a9ab8')
    sea = (yy >= 54) & (yy < 76)
    bg[sea] = vgrad(W, H, pal('#3aa0d8', '#2a88c8', '#1a70b0'), 54, 76)[sea]
    # 제방과 선로
    bg[76:84, :] = hexc('#a89a88')
    bg[76, :] = hexc('#c8bca8')
    for x in range(0, W, 4):
        bg[80:84, x] = hexc('#8a7c6a')
    bg[84:86, :] = hexc('#6a5a50')
    bg[84, :] = hexc('#d0c8c0')
    ground = yy >= 86
    bg[ground] = ramp((yy - 86) / 26, pal('#5aa04a', '#4a8a3e', '#3a7432'))[ground]
    gulls = [(rng.random() * W, 20 + rng.random() * 20, rng.random()) for _ in range(3)]
    flowers = [(x, 92 + int(rng.integers(0, 14)), rng.random()) for x in range(4, W, 11)]

    def frame(t):
        img = bg.copy()
        w = np.sin(xx * 0.5 + yy * 2.1 + TAU * t * 2) + 0.6 * np.sin(xx * 0.13 - TAU * t)
        img[sea & (w > 1.25)] = hexc('#8ad0f0')
        img[sea & (w > 1.45) & (np.abs(xx - 120) < 30)] = hexc('#ffffff')
        # 전철 (2량, 크림색+초록 띠), 왼쪽에서 오른쪽으로
        ox = -140 + t * (W + 140)
        for c in range(2):
            x0 = ox + c * 64
            body = (xx >= x0) & (xx < x0 + 62) & (yy >= 62) & (yy < 80)
            img[body] = hexc('#f0e8c8')
            img[body & (yy >= 72)] = hexc('#3a8a4a')
            img[body & (yy == 62)] = hexc('#c8c0a8')
            for wx in range(int(x0) + 6, int(x0) + 58, 8):
                wm = (xx >= wx) & (xx < wx + 5) & (yy >= 65) & (yy < 70)
                img[wm] = hexc('#4a7aa0')
                img[wm & (yy == 65)] = hexc('#a8d8f0')
            for wx in (x0 + 8, x0 + 50):
                img[80:83, max(0, int(wx)):max(0, int(wx) + 5)] = hexc('#2a2a2a')
        for gx, gy, ph in gulls:
            x = (gx - t * W) % W
            up = math.sin(TAU * (t * 6 + ph)) > 0
            put(img, x, gy, hexc('#ffffff'))
            put(img, x - 1, gy - (1 if up else 0), hexc('#ffffff'))
            put(img, x + 1, gy - (1 if up else 0), hexc('#ffffff'))
            put(img, x - 2, gy - (1 if up else -1), hexc('#e0e8f0'))
            put(img, x + 2, gy - (1 if up else -1), hexc('#e0e8f0'))
        # 해바라기
        for fx, fy, ph in flowers:
            sw = math.sin(TAU * (t + ph)) * 1
            line(img, fx, 112, fx + sw, fy, hexc('#2a6a2a'))
            c = disc(W, H, fx + sw, fy, 2.4)
            img[c] = hexc('#ffd02a')
            put(img, fx + sw, fy, hexc('#6a3a1a'))
        return img

    return dict(id='y_seaside_train', title='여름 바닷가 전철', fps=12, N=N, fn=frame,
                desc='뭉게구름이 피어오른 한여름. 바닷가 제방 위로 크림색과 초록색의 작은 전철이 달려갑니다.')


# 6. 라멘 포장마차 ---------------------------------------------------------
def yatai():
    W, H, N = 160, 120, 24
    rng = np.random.default_rng(106)
    xx, yy = grid(W, H)
    bg = vgrad(W, H, pal('#0a0a18', '#121428', '#1a1c34'), 0, 80)
    for x in range(0, W, 18):
        hh = int(rng.integers(20, 50))
        bg[80 - hh:80, x:x + 16] = hexc('#14142a')
        lit_windows(bg, rng, x + 2, x + 14, 82 - hh, 78, (4, 5), 0.25, ('#5a5a8a', '#c8a06a'))
    ground = yy >= 92
    bg[80:92, :] = hexc('#1a1a2a')
    bg[ground] = ramp((yy - 92) / 28, pal('#2a2430', '#221e28', '#1a1620'))[ground]
    # 수레
    roof = poly(W, H, [(40, 34), (124, 34), (130, 42), (34, 42)])
    bg[roof] = hexc('#6a3a2a')
    bg[34, 40:124] = hexc('#8a5a3a')
    for px in (42, 120):
        bg[42:96, px:px + 3] = hexc('#5a3a28')
    counter = (xx >= 36) & (xx < 128) & (yy >= 74) & (yy < 96)
    bg[counter] = hexc('#7a4a2e')
    for y in range(76, 96, 4):
        bg[y, 36:128] = hexc('#5a3420')
    bg[74:77, 34:130] = hexc('#a8703e')
    for wx in (50, 112):
        rim = disc(W, H, wx, 100, 6) & ~disc(W, H, wx, 100, 4.5)
        bg[rim] = hexc('#3a2a20')
        bg[disc(W, H, wx, 100, 1.5)] = hexc('#3a2a20')
    # 노렌 (천막)
    nor = (xx >= 44) & (xx < 120) & (yy >= 42) & (yy < 56)
    bg[nor] = hexc('#e8e0d0')
    for sx in range(44, 120, 15):
        bg[46:56, sx] = hexc('#1a1414')
    # 노렌 글씨: 단순한 국그릇 모양
    bowl = ellipse(W, H, 82, 50, 7, 3.5) & (yy >= 50)
    bg[bowl] = hexc('#c83a3a')
    line(bg, 78, 44, 80, 48, hexc('#c83a3a'))
    line(bg, 83, 44, 85, 48, hexc('#c83a3a'))
    # 냄비
    bg[64:74, 96:110] = hexc('#a8a8b0')
    bg[64, 96:110] = hexc('#d0d0d8')
    # 의자와 손님
    for sx in (60, 84):
        bg[96:110, sx:sx + 2] = hexc('#3a2a20')
        bg[95:97, sx - 4:sx + 6] = hexc('#8a5a3a')
    cust = poly(W, H, [(78, 95), (92, 95), (90, 68), (80, 68)])
    lanterns = [(36, 44), (128, 44)]

    def frame(t):
        img = bg.copy()
        for j, (lx, ly) in enumerate(lanterns):
            sw = math.sin(TAU * t + j * 1.7) * 1.5
            x = lx + sw
            f = 0.85 + 0.15 * math.sin(TAU * t * 3 + j)
            add(img, qa(radial(W, H, x, ly + 10, 28) ** 2 * 0.7 * f, 5), hexc('#ff6a3a'))
            line(img, lx, 42, x, ly, hexc('#2a1a14'))
            m = ellipse(W, H, x, ly + 8, 5, 7)
            img[m] = hexc('#ff4a2a') * f
            img[m & ((yy.astype(int) - int(ly)) % 3 == 0)] = hexc('#c82a1a')
            img[m & (np.abs(xx - x) < 1.5)] = hexc('#ffb070')
            img[int(ly), int(x) - 3:int(x) + 4] = hexc('#1a1414')
            img[int(ly) + 15, int(x) - 3:int(x) + 4] = hexc('#1a1414')
        add(img, qa(radial(W, H, 82, 70, 50) ** 2 * 0.5, 4), hexc('#ffb05a'))
        img[cust] = hexc('#14101a')
        img[disc(W, H, 85, 64, 5)] = hexc('#14101a')
        # 김
        for i in range(4):
            for j in range(20):
                p = j / 20
                x = 100 + i * 3 + math.sin(TAU * t + j * 0.4 + i * 1.5) * (1 + p * 2.5)
                a = (1 - p) * 0.7 * (0.6 + 0.4 * math.sin(TAU * (t + i / 4) - j * 0.25))
                put(img, x, 63 - j, hexc('#e8e8f0'), round(a * 4) / 4)
        return img

    return dict(id='y_yatai', title='라멘 포장마차', fps=10, N=N, fn=frame,
                desc='늦은 밤 길가의 작은 포장마차. 빨간 초롱이 흔들리고 냄비에서 김이 피어오릅니다. 손님 하나가 조용히 앉아 있습니다.')


# 7. 옥상의 노을 ----------------------------------------------------------
def rooftop():
    W, H, N = 160, 120, 32
    rng = np.random.default_rng(107)
    xx, yy = grid(W, H)
    bg = vgrad(W, H, pal('#3a3070', '#7a4a8a', '#d0607a', '#f8946a', '#ffc87a', '#ffe8a8'), 0, 78)
    sun = disc(W, H, 112, 70, 12)
    bg[sun] = hexc('#fff0c0')
    add(bg, qa(radial(W, H, 112, 70, 40) ** 2 * 0.5, 4), hexc('#ffb070'))
    skyline = np.zeros((H, W), bool)
    x = 0
    while x < W:
        bw = int(rng.integers(6, 16))
        bh = int(rng.integers(8, 30))
        skyline |= (xx >= x) & (xx < x + bw) & (yy >= 80 - bh) & (yy < 82)
        x += bw
    skyline |= (np.abs(xx - 40) < 1) & (yy > 30) & (yy < 60)  # 철탑
    skyline |= poly(W, H, [(34, 62), (40, 34), (46, 62)])
    bg[skyline] = hexc('#4a3048')
    # 고가 선로
    bg[74:76, :] = hexc('#3a2840')
    for px in range(4, W, 22):
        bg[76:82, px:px + 2] = hexc('#3a2840')
    # 옥상 바닥과 난간
    roof = yy >= 92
    bg[roof] = ramp((yy - 92) / 28 + fbm(W, H, rng, (6, 3)) * 0.2, pal('#8a7a7a', '#6a5a62', '#52464e'))[roof]
    bg[82:92, :] = hexc('#a8909a')
    bg[82, :] = hexc('#d8c0b8')
    for x in range(0, W, 2):
        bg[84:92, x] = bg[84:92, x] * 0.94
    # 물탱크
    tank = (xx >= 6) & (xx < 30) & (yy >= 54) & (yy < 80)
    bg[tank] = ramp(np.clip((xx - 6) / 24, 0, 1), pal('#d8d0d8', '#b8b0bc', '#8a8290'))[tank]
    bg[ellipse(W, H, 18, 54, 12, 2.5)] = hexc('#e8e0e8')
    for lx in (8, 27):
        bg[80:92, lx:lx + 2] = hexc('#4a4050')
    # 안테나
    bg[40:82, 140] = hexc('#2a2030')
    for k, y in enumerate((44, 50, 56)):
        bg[y, 132 + k * 2:148 - k * 2] = hexc('#2a2030')
    # 빨랫줄
    pole_l, pole_r = 46, 124
    bg[58:92, pole_l] = hexc('#5a4a50')
    bg[58:92, pole_r] = hexc('#5a4a50')
    clothes = [(54, 10, 12, '#ffffff'), (68, 9, 14, '#6ab0e8'), (82, 12, 10, '#ff9ab0'), (98, 8, 16, '#ffe07a'), (110, 10, 11, '#f4f0e8')]
    crows = [(rng.random(), 20 + rng.random() * 20) for _ in range(3)]

    def frame(t):
        img = bg.copy()
        # 멀리 고가를 지나는 전철
        ox = W - t * (W + 70)
        tr = (xx >= ox) & (xx < ox + 64) & (yy >= 68) & (yy < 74)
        img[tr] = hexc('#3a2840')
        img[tr & (yy == 70) & ((xx.astype(int) % 5) < 3)] = hexc('#ffd88a')
        wire(img, pole_l, 60, pole_r, 60, 4, hexc('#2a2030'))
        for i, (cx, cw, ch, col) in enumerate(clothes):
            k = (cx - pole_l) / (pole_r - pole_l)
            y0 = 60 + 16 * k * (1 - k)
            sw = math.sin(TAU * t + i * 0.9) * 2
            m = poly(W, H, [(cx, y0), (cx + cw, y0), (cx + cw + sw, y0 + ch), (cx + sw, y0 + ch)])
            img[m] = hexc(col)
            img[m & (xx > cx + cw * 0.6 + sw * 0.5)] = hexc(col) * 0.82
            put(img, cx + 1, y0, hexc('#3a3040'))
            put(img, cx + cw - 1, y0, hexc('#3a3040'))
        for ph, cy in crows:
            x = (ph * W - t * W * 1.0) % W
            up = math.sin(TAU * (t * 6 + ph * 5)) > 0
            put(img, x, cy, hexc('#1a1020'))
            for d in (-1, 1):
                put(img, x + d, cy - (1 if up else 0), hexc('#1a1020'))
                put(img, x + 2 * d, cy - (1 if up else -1), hexc('#1a1020'))
        return img

    return dict(id='y_rooftop', title='옥상의 저녁', fps=10, N=N, fn=frame,
                desc='맨션 옥상에 널린 빨래가 저녁 바람에 흔들립니다. 해가 지는 하늘 아래로 고가 위 전철이 지나가고 까마귀가 날아갑니다.')


# 8. 시티팝 드라이브 -------------------------------------------------------
def city_pop_drive():
    W, H, N = 192, 112, 24
    rng = np.random.default_rng(108)
    xx, yy = grid(W, H)
    bg = vgrad(W, H, pal('#2a1450', '#6a2a7a', '#c84a8a', '#ff7a7a', '#ffb07a'), 0, 52)
    stars = Stars(rng, 20, W, 24)
    sun = disc(W, H, 140, 48, 16)
    sg = ramp(np.clip((yy - 32) / 20, 0, 1), pal('#fff27a', '#ffb05a', '#ff6a8a'))
    gap = (yy > 42) & ((yy % 4) < 1 + (yy - 42) / 6)
    bg[sun & ~gap] = sg[sun & ~gap]
    sea = (yy >= 52) & (yy < 72)
    bg[sea] = vgrad(W, H, pal('#7a3a8a', '#4a2a6a', '#2a1a4a'), 52, 72)[sea]
    refl = sea & (np.abs(xx - 140) < 12 - (yy - 52) * 0.3)
    road_top = 72

    palms = [(x, int(rng.integers(0, 2))) for x in range(0, W, 48)]

    def palm(img, px):
        trunk_top = 30
        for y in range(trunk_top, road_top + 2):
            bx = px + (road_top - y) * 0.12
            img[y, int(bx):int(bx) + 3] = hexc('#1a0e24')
        tx = px + (road_top - trunk_top) * 0.12 + 1
        for ang in (-2.6, -2.0, -1.2, -0.5, 0.2, 0.8):
            for r in range(16):
                put(img, tx + math.cos(ang) * r, trunk_top + math.sin(ang) * r * 0.6 + r * r * 0.03, hexc('#1a0e24'))
                put(img, tx + math.cos(ang) * r, trunk_top + 1 + math.sin(ang) * r * 0.6 + r * r * 0.03, hexc('#1a0e24'))

    def frame(t):
        img = bg.copy()
        stars.draw(img, t)
        w = np.sin(xx * 0.7 + yy * 2.3 + TAU * t * 2)
        img[refl & (w > 0)] = hexc('#ffc07a')
        img[sea & (w > 1.0 - 0.02) & ~refl & ((xx + yy) % 7 == 0)] = hexc('#a85a9a')
        # 도로
        img[road_top:H, :] = hexc('#1e1a2a')
        img[road_top, :] = hexc('#ff7ab0')
        img[road_top + 1, :] = hexc('#8a3a7a')
        off = int(t * 48) % 24
        for x in range(-24, W, 24):
            img[96:98, x + 24 - off:x + 36 - off] = hexc('#ffe08a')
        # 야자수가 지나간다 (가까운 풍경)
        for px, _ in palms:
            palm(img, (px - t * 96) % (W + 48) - 24)
        # 차 (빨간 쿠페, 옆모습)
        cx, cy = 60, 92
        body = poly(W, H, [(cx - 30, cy), (cx - 28, cy - 7), (cx - 12, cy - 8), (cx - 4, cy - 15), (cx + 14, cy - 15),
                           (cx + 22, cy - 8), (cx + 30, cy - 7), (cx + 31, cy), (cx - 30, cy + 1)])
        img[body] = hexc('#e8344a')
        img[body & (yy < cy - 8)] = hexc('#c82a3e')
        glass = poly(W, H, [(cx - 2, cy - 9), (cx - 1, cy - 13), (cx + 12, cy - 13), (cx + 18, cy - 9)])
        img[glass] = hexc('#6a5aa0')
        img[glass & (xx < cx + 4)] = hexc('#a89ad0')
        img[cy - 5, cx - 28:cx + 30] = hexc('#ff7a8a')
        img[cy - 3:cy, cx + 28:cx + 31] = hexc('#fff0a0')
        img[cy - 4:cy - 1, cx - 30:cx - 28] = hexc('#ff2a2a')
        add(img, qa(radial(W, H, cx - 31, cy - 3, 8) * 0.6, 3), hexc('#ff2a4a'))
        rot = int(t * N) % 4
        for wx in (cx - 18, cx + 18):
            img[disc(W, H, wx, cy + 1, 5)] = hexc('#14101a')
            img[disc(W, H, wx, cy + 1, 2.5)] = hexc('#b8b0c8')
            a = rot * math.pi / 4
            put(img, wx + math.cos(a) * 3.5, cy + 1 + math.sin(a) * 3.5, hexc('#6a6478'))
            put(img, wx - math.cos(a) * 3.5, cy + 1 - math.sin(a) * 3.5, hexc('#6a6478'))
        return img

    return dict(id='y_city_pop_drive', title='시티팝 드라이브', fps=12, N=N, fn=frame,
                desc='줄무늬 해가 지는 해안 도로를 빨간 쿠페가 달립니다. 야자수가 휙휙 지나가고 바다엔 노을이 길게 비칩니다.')


PIECES_C = [crossing, tatami_room, vending, konbini, seaside_train, yatai, rooftop, city_pop_drive]
