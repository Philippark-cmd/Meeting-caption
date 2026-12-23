"""5관: 사용자가 보내 준 움짤 12점.

원본(tools/sources/user/)은 그대로 내려받기 파일로 복사하고,
3D 갤러리용 스프라이트 시트는 휴대폰 메모리를 생각해 크기를 줄여 JPEG로 만든다.
원작자는 알 수 없어 '원작자 미상 · 사용자 제공'으로 표기한다.
"""
import math
import os
import shutil

from PIL import Image, ImageSequence

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'sources', 'user')

BUDGET = 2.4e6      # 시트 하나의 최대 픽셀 수 (약 9.6MB GPU 메모리)
MIN_SCALE = 0.62    # 이보다 작아져야 하면 프레임을 하나 걸러 쓴다

CREDIT = {'author': '원작자 미상', 'license': '사용자 제공', 'url': None, 'original': None}

WORKS = [
    ('z_moss_forest', 'IMG_4248.gif', '이끼 낀 고목의 숲',
     '굵은 고목 아래 이끼가 덮인 숲. 바닥을 따라 개울물이 흐르고 작은 폭포가 떨어집니다.'),
    ('z_sea_stacks', 'IMG_4243.gif', '안개 낀 바위섬',
     '안개 속에 솟은 바위섬과 구멍 뚫린 절벽. 앞바다의 물결이 쉬지 않고 밀려옵니다.'),
    ('z_snow_forest', 'IMG_9880.gif', '눈 내리는 삼나무 숲',
     '키 큰 삼나무 사이로 눈이 내립니다. 눈 덮인 바위 사이로 길이 나 있습니다.'),
    ('z_night_falls', 'IMG_4236.gif', '밤의 폭포 마을',
     '절벽에 기대 지은 집들에 불이 켜진 밤. 다리 아래로 폭포가 쏟아집니다.'),
    ('z_crystal_cave', 'IMG_4244.gif', '자수정 동굴',
     '보랏빛 수정이 가득한 동굴 속 작은 마을. 수정이 반짝이고 가운데로 물줄기가 떨어집니다.'),
    ('z_cliff_temple', 'IMG_4240.webp', '절벽 사원과 폭포',
     '밀림 속 절벽에 붙은 사원과 돌다리. 다리 뒤로 큰 폭포가 흘러내립니다.'),
    ('z_dark_mountain', 'IMG_4247.gif', '구름 아래 산',
     '어두운 산 위로 구름이 흘러가고, 산 아래 호수의 물빛이 일렁입니다.'),
    ('z_cave_sea', 'IMG_4245.gif', '동굴에서 본 바다',
     '바닷가 동굴 안에서 내다본 푸른 바다. 바위섬 쪽으로 파도가 밀려옵니다.'),
    ('z_violet_castle', 'IMG_4239.gif', '보랏빛 숲 너머의 성',
     '붉은 잎의 숲길 끝에 오래된 성이 서 있습니다. 숲 위로 비가 내립니다.'),
    ('z_hill_ruins', 'IMG_9911.gif', '비 내리는 언덕의 폐허',
     '흐린 하늘 아래 언덕 위에 무너진 성터가 있습니다. 비가 비스듬히 쏟아집니다.'),
    ('z_desert_gate', 'IMG_4241.gif', '바위산의 문',
     '눈이 남은 황금빛 바위산에 돌문이 나 있습니다. 앞 물웅덩이에 비친 모습이 흔들립니다.'),
    ('z_night_ruins', 'IMG_4238.gif', '밤의 수로 유적',
     '밤하늘 아래 거대한 돌 유적. 무너진 수로에서 푸른 물이 쏟아져 내립니다.'),
]


def read_frames(path):
    im = Image.open(path)
    frames, durs = [], []
    for f in ImageSequence.Iterator(im):
        frames.append(f.convert('RGB'))
        durs.append(f.info.get('duration') or 100)
    return frames, durs


def build(aid, fname, out_dir):
    frames, durs = read_frames(os.path.join(SRC, fname))
    w0, h0 = frames[0].size
    ms = sum(durs) / len(durs)
    step = 1
    while True:
        n = math.ceil(len(frames) / step)
        s = min(1.0, math.sqrt(BUDGET / (n * w0 * h0)))
        if s >= MIN_SCALE or n <= 4:
            break
        step += 1
    use = frames[::step]
    n = len(use)
    w, h = round(w0 * s), round(h0 * s)
    cols = max(1, math.ceil(math.sqrt(n * h / w)))
    rows = math.ceil(n / cols)
    sheet = Image.new('RGB', (cols * w, rows * h))
    for i, f in enumerate(use):
        sheet.paste(f.resize((w, h), Image.LANCZOS), ((i % cols) * w, (i // cols) * h))
    sheet.save(os.path.join(out_dir, f'{aid}_sheet.jpg'), quality=90)

    ext = os.path.splitext(fname)[1]
    shutil.copy(os.path.join(SRC, fname), os.path.join(out_dir, aid + ext))
    return {'w': w, 'h': h, 'frames': n, 'cols': cols, 'rows': rows,
            'fps': round(1000 / (ms * step), 2), 'gifW': w0, 'gifH': h0,
            'sheet': f'{aid}_sheet.jpg', 'file': aid + ext, 'smooth': True}


def _maker(aid, fname, title, desc):
    def make():
        return {'id': aid, 'title': title, 'desc': desc, 'credit': dict(CREDIT),
                'save': lambda out: build(aid, fname, out)}
    return make


USER = [_maker(*w) for w in WORKS]
