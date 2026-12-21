"""3관·4관의 외부 작품 (OpenGameArt.org, CC0 / CC-BY / OGA-BY).

원래 움직이는 GIF는 프레임을 그대로 쓰고, 정지된 배경은 레이어를 천천히 움직이거나
불빛·물결·비를 더해 반복 애니메이션으로 만든다. 출처는 sources/README.md 참고.
"""
import glob
import math
import os
import re

import numpy as np
from PIL import Image

from pixlib import TAU, bayer, hexc, put

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sources')


def P(*parts):
    return os.path.join(SRC, *parts)


def rgba(path):
    return np.asarray(Image.open(path).convert('RGBA'), np.float32)


def comp(dst, layer, ox=0, oy=0, wrap=True):
    """layer(RGBA)를 dst(RGB)에 알파 합성. wrap이면 가로로 이어 붙인다."""
    H, W = dst.shape[:2]
    lh, lw = layer.shape[:2]
    ox = int(round(ox))
    oy = int(round(oy))
    if wrap:
        xs = (np.arange(W) - ox) % lw
    else:
        xs = np.arange(W) - ox
    ys = np.arange(H) - oy
    vy = (ys >= 0) & (ys < lh)
    vx = (xs >= 0) & (xs < lw)
    if not vy.any() or not vx.any():
        return
    sub = layer[np.ix_(ys[vy], xs[vx])]
    a = sub[..., 3:4] / 255.0
    region = dst[np.ix_(np.where(vy)[0], np.where(vx)[0])]
    dst[np.ix_(np.where(vy)[0], np.where(vx)[0])] = region * (1 - a) + sub[..., :3] * a


def half(img):
    """2배로 그려진 도트를 원래 크기로 줄인다."""
    return np.asarray(Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize(
        (img.shape[1] // 2, img.shape[0] // 2), Image.BOX), np.float32)


def gif_frames(path):
    im = Image.open(path)
    out = []
    for i in range(im.n_frames):
        im.seek(i)
        out.append(np.asarray(im.convert('RGB'), np.float32))
    return out


def twinkle_mask(layer, rng, frac=0.25):
    """건물 레이어에서 밝은 창문 픽셀을 골라 깜빡일 후보로 쓴다."""
    rgb = layer[..., :3]
    lum = rgb.mean(-1)
    cand = (layer[..., 3] > 200) & (lum > np.percentile(lum[layer[..., 3] > 200], 92))
    ph = rng.random(layer.shape[:2])
    return cand & (rng.random(layer.shape[:2]) < frac), ph


def credit(author, lic, url, title):
    return {'author': author, 'license': lic, 'url': url, 'original': title}


# ---------------------------------------------------------------------------
def sakura_city():
    files = sorted(glob.glob(P('sakura_city', '*.png')), key=lambda f: int(re.findall(r'(\d+)\.png', f)[0]))
    frames = [np.asarray(Image.open(f).convert('RGB'), np.float32) for f in files]
    return dict(id='x_sakura_city', title='벚꽃 강변의 오후', fps=5, frames=frames,
                desc='벚나무 아래 강변 난간에 기대 도시를 바라보는 사람들. 물결이 반짝이고 꽃잎이 날립니다. 파스텔 색감의 로파이 도시 풍경입니다.',
                credit=credit('kotnaszynce', 'CC0', 'https://opengameart.org/content/animated-cityscape-backgroundwallpaper',
                              'animated cityscape background/wallpaper'))


def neon_city():
    return dict(id='x_neon_city', title='비 내리는 네온 도시', fps=8, frames=gif_frames(P('neon_city', 'neon_city.gif')),
                desc='한밤의 빌딩 숲에 비가 내리고, 창문마다 색색의 네온이 켜졌다 꺼집니다.',
                credit=credit('cottonball', 'CC0', 'https://opengameart.org/content/neon-city-0', 'neon city'))


def rainy_window():
    files = sorted(glob.glob(P('rainy_window', 'f*.png')))
    frames = [np.asarray(Image.open(f).convert('RGB'), np.float32) for f in files]
    return dict(id='x_rainy_window', title='비 오는 창가의 촛불', fps=10, frames=frames,
                desc='오래된 서재의 아치형 창밖으로 비가 내립니다. 앙상한 나무 너머 안개가 끼고 촛불이 일렁입니다.',
                credit=credit('jaymeehuynh (Fading Pixels)', 'CC0',
                              'https://opengameart.org/content/animated-lofi-pixel-art-background-320x180',
                              'Animated Lofi Pixel Art Background (320x180)'))


def mountain_dusk():
    return dict(id='x_mountain_dusk', title='해 질 녘 산길', fps=12, frames=gif_frames(P('mountain_dusk', 'mountain.gif')),
                desc='보랏빛 노을 아래 달이 뜬 산. 숲이 겹겹이 흘러가며 차창 밖 풍경처럼 지나갑니다.',
                credit=credit('ansimuz (Luis Zuno)', 'CC0', 'https://opengameart.org/content/mountain-at-dusk-background',
                              'Mountain at Dusk Background'))


def _skyline(variant, sky, cloud, back, front, water, N=32):
    L = {k: rgba(P('skyline', f'Background_City_Skyline_{v}.png')) for k, v in
         dict(sky=sky, back=back, front=front, water=water).items()}
    stars = rgba(P('skyline', 'Background_City_Skyline_Stars_01.png'))
    cl = rgba(P('skyline', f'Background_City_Skyline_{cloud}.png')) if cloud else None
    rng = np.random.default_rng(31 + variant)
    tw, ph = twinkle_mask(L['front'], rng, 0.35)
    H, W = L['sky'].shape[:2]
    wy = np.where(L['water'][..., 3].max(1) > 0)[0]
    frames = []
    for i in range(N):
        t = i / N
        img = np.zeros((H, W, 3), np.float32)
        comp(img, L['sky'])
        st = stars.copy()
        st[..., 3] *= 0.55 + 0.45 * np.sin(TAU * (t * 2 + ph))
        comp(img, st)
        if cl is not None:
            comp(img, cl, ox=math.sin(TAU * t) * 3)
        comp(img, L['back'], ox=math.sin(TAU * t) * 1)
        fr = L['front'].copy()
        off = np.sin(TAU * (t + ph)) < -0.55
        fr[tw & off, :3] *= 0.35
        comp(img, fr)
        # 물결: 물 레이어 줄마다 조금씩 좌우로 흔든다
        wl = L['water'].copy()
        for y in wy:
            s = int(round(math.sin(TAU * t * 2 + y * 0.9) * 1.5))
            wl[y] = np.roll(wl[y], s, 0)
        comp(img, wl)
        frames.append(img)
    return frames


def skyline_night():
    return dict(id='x_skyline_night', title='항구 도시의 밤', fps=8,
                frames=_skyline(0, 'Atmosfere_03', None, 'Back_03', 'Front_01', 'Water_01'),
                desc='푸른 밤하늘 아래 고층 빌딩이 늘어선 항구 도시. 창문 불빛이 깜빡이고 바다 위 반사가 일렁입니다.',
                credit=credit('FabinhoSC', 'CC0', 'https://opengameart.org/content/skyline-background', 'Skyline Background'))


def skyline_sunset():
    return dict(id='x_skyline_sunset', title='노을 진 도시의 수면', fps=8,
                frames=_skyline(1, 'Atmosfere_02', 'Cloud_02', 'Back_02', 'Front_02', 'Water_04'),
                desc='주황빛 노을에 뭉게구름이 물든 저녁. 도시의 실루엣과 물 위의 빛줄기가 천천히 흔들립니다.',
                credit=credit('FabinhoSC', 'CC0', 'https://opengameart.org/content/skyline-background', 'Skyline Background'))


def monorail():
    L = {k: rgba(P('city4', f'sCity{k}.png')) for k in ('Sky', 'Far', 'Mid', 'Close', 'CarsFar', 'CarsClose')}
    H, W = L['Sky'].shape[:2]
    N = 80
    rng = np.random.default_rng(44)
    tw, ph = twinkle_mask(L['Mid'], rng, 0.4)
    frames = []
    for i in range(N):
        t = i / N
        img = np.zeros((H, W, 3), np.float32)
        comp(img, L['Sky'])
        comp(img, L['Far'], ox=-t * W)
        md = L['Mid'].copy()
        md[tw & (np.sin(TAU * (t * 3 + ph)) < -0.6), :3] *= 0.5
        comp(img, md, ox=-t * W * 2)
        comp(img, L['CarsFar'], ox=t * W * 2)
        comp(img, L['Close'], ox=-t * W * 3)
        comp(img, L['CarsClose'], ox=t * W * 4)
        frames.append(img)
    return dict(id='x_monorail', title='모노레일이 지나는 밤', fps=12, frames=frames,
                desc='보랏빛 밤하늘 아래 겹겹이 선 빌딩 사이로 모노레일이 오갑니다. 네 가지 색만으로 그린 도시입니다.',
                credit=credit('FisherG', 'CC0', 'https://opengameart.org/content/parallax-city-night-4-colors',
                              'Parallax City - Night (4 Colors)'))


def warped():
    sky = rgba(P('warped', 'skyline-b.png'))
    bld = rgba(P('warped', 'buildings-bg.png'))
    near = rgba(P('warped', 'near-buildings-bg.png'))

    def anim(name, n):
        return [rgba(P('warped', 'props', f'banner-{name}', f'banner-{name}-{k}.png')) for k in range(1, n + 1)]
    sushi, neon, side, big = anim('sushi', 3), anim('neon', 4), anim('side', 4), anim('big', 4)
    W, H = 256, 208
    N = 48
    frames = []
    for i in range(N):
        t = i / N
        img = np.zeros((H, W, 3), np.float32)
        comp(img, sky, oy=H - sky.shape[0])
        comp(img, bld, ox=math.sin(TAU * t) * 4 - 10, oy=H - bld.shape[0] - 40)
        nx = -118 + math.sin(TAU * t) * 10
        comp(img, near, ox=nx, oy=H - near.shape[0], wrap=False)
        k = i // 4
        comp(img, big[k % 4], ox=nx + 312, oy=H - near.shape[0] + 40, wrap=False)
        comp(img, neon[k % 4], ox=nx + 160, oy=H - near.shape[0] + 70, wrap=False)
        comp(img, side[(k + 1) % 4], ox=nx + 236, oy=H - near.shape[0] + 96, wrap=False)
        comp(img, sushi[(i // 6) % 3], ox=nx + 150, oy=H - 44, wrap=False)
        frames.append(img)
    return dict(id='x_warped_city', title='초밥집 간판이 빛나는 거리', fps=10, frames=frames,
                desc='네온 간판이 촘촘한 미래 도시의 밤. 초밥집과 전광판 간판이 저마다 깜빡이고, 멀리 붉은 지평선이 보입니다.',
                credit=credit('ansimuz (Luis Zuno)', 'CC0', 'https://opengameart.org/content/warped-city', 'Warped City'))


def cp_street():
    src = rgba(P('cp_street', 'cyberpunk-street.png'))
    H, SW = src.shape[:2]
    W = 320
    N = 64
    rng = np.random.default_rng(55)
    drops = [(rng.random() * W, rng.random() * H, int(rng.integers(1, 3))) for _ in range(110)]
    frames = []
    for i in range(N):
        t = i / N
        k = 0.5 - 0.5 * math.cos(TAU * t)
        x0 = int(round(k * (SW - W)))
        img = src[:, x0:x0 + W, :3].copy()
        for dx, dy, s in drops:
            y = (dy + t * H * (s + 2)) % H
            x = (dx - y * 0.25) % W
            for j in range(3 + s * 2):
                put(img, x + j * 0.25, y - j, hexc('#9fb8ff') if s == 2 else hexc('#6a7aba'), 0.55 - j * 0.06)
        frames.append(img)
    return dict(id='x_cp_street', title='네온 골목의 비', fps=12, frames=frames,
                desc='한자와 네온 간판이 겹친 골목을 천천히 훑어봅니다. 원본은 정지된 그림이고, 시선 이동과 빗줄기는 갤러리에서 더했습니다.',
                credit=credit('ansimuz (Luis Zuno)', 'CC-BY 3.0', 'https://opengameart.org/content/cyberpunk-street-environment',
                              'Cyberpunk Street Environment'))


def _parallax(folder, names, N, amp, twinkle_from=None, seed=0, extra=None):
    L = [rgba(P(folder, n)) for n in names]
    rng = np.random.default_rng(seed)
    tws = {}
    if twinkle_from is not None:
        for j in range(twinkle_from, len(L)):
            tws[j] = twinkle_mask(L[j], rng, 0.3)
    H, W = L[0].shape[:2]
    frames = []
    for i in range(N):
        t = i / N
        img = np.zeros((H, W, 3), np.float32)
        for j, lay in enumerate(L):
            d = j / max(1, len(L) - 1)
            lay2 = lay
            if j in tws:
                m, ph = tws[j]
                lay2 = lay.copy()
                lay2[m & (np.sin(TAU * (t * 2 + ph)) < -0.5), :3] *= 0.4
            comp(img, lay2, ox=math.sin(TAU * t) * amp * d)
        if extra:
            extra(img, t)
        frames.append(half(img))
    return frames


def cp_sunset_city():
    return dict(id='x_cp_sunset_city', title='분홍빛 도시의 저녁', fps=10,
                frames=_parallax('cp_sunset_city', [f'{k}.png' for k in range(1, 7)], 40, 24, seed=61),
                desc='분홍 노을 속에 빌딩이 겹겹이 서 있는 도시. 가까운 건물일수록 크게 움직여 깊이가 느껴집니다. 원본은 레이어로 나뉜 정지 배경입니다.',
                credit=credit('CraftPix.net', 'OGA-BY 3.0',
                              'https://opengameart.org/content/city-parallax-background-with-buildings-pixel-art',
                              'City Parallax Background with Buildings Pixel Art'))


def cp_night_city():
    return dict(id='x_cp_night_city', title='구름 낀 밤의 빌딩가', fps=10,
                frames=_parallax('cp_night_city', [f'{k}.png' for k in range(1, 6)], 40, 24, twinkle_from=1, seed=62),
                desc='푸른 밤하늘에 구름이 걸린 빌딩가. 창문 불빛이 하나둘 켜졌다 꺼집니다. 원본은 레이어로 나뉜 정지 배경입니다.',
                credit=credit('CraftPix.net', 'OGA-BY 3.0', 'https://opengameart.org/content/night-city-pixel-art-background',
                              'Night city pixel art background'))


def cp_sea():
    base = rgba(P('cp_sea', '1.png'))
    H = base.shape[0]
    horizon = int(np.argmax(np.abs(np.diff(base[:, 10, :3].mean(-1))) > 18)) or int(H * 0.68)

    def extra(img, t):
        # 수평선 아래 바다에 잔물결을 더한다
        for y in range(horizon + 2, H):
            s = int(round(math.sin(TAU * t * 2 + y * 0.35) * (1 + (y - horizon) * 0.03)))
            img[y] = np.roll(img[y], s, 0)

    return dict(id='x_cp_sea', title='바다 위의 뭉게구름', fps=10,
                frames=_parallax('cp_sea', ['1.png', '3.png', '2.png'], 40, 30, seed=63, extra=extra),
                desc='저녁 햇살에 물든 커다란 뭉게구름이 바다 위에 떠 있습니다. 구름이 천천히 흐르고 수면이 잔잔히 흔들립니다.',
                credit=credit('CraftPix.net', 'OGA-BY 3.0',
                              'https://opengameart.org/content/sunset-clouds-over-the-sea-pixel-background',
                              'Sunset Clouds Over The Sea Pixel Background'))


SOURCED = [sakura_city, neon_city, rainy_window, mountain_dusk, skyline_night, skyline_sunset, monorail, warped,
           cp_street, cp_sunset_city, cp_night_city, cp_sea]
