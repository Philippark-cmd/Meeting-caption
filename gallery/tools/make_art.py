"""갤러리 작품을 모두 만든다.

사용법: python3 make_art.py [출력 폴더] [작품id ...]
결과: <id>.gif (다운로드용), <id>_sheet.png (3D 갤러리용), art.json (목록)
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pixlib import save  # noqa: E402
from art_a import PIECES_A  # noqa: E402
from art_b import PIECES_B  # noqa: E402
from art_c import PIECES_C  # noqa: E402
from sourced import SOURCED  # noqa: E402
from user_art import USER  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'art')
ONLY = set(sys.argv[2:])
os.makedirs(OUT, exist_ok=True)

def main():
    manifest_path = os.path.join(OUT, 'art.json')
    old = {}
    if os.path.exists(manifest_path):
        old = {a['id']: a for a in json.load(open(manifest_path, encoding='utf-8'))}
    items = []
    for make in PIECES_A + PIECES_B + PIECES_C + SOURCED + USER:
        p = make()
        if ONLY and p['id'] not in ONLY:
            if p['id'] in old:
                items.append(old[p['id']])
            continue
        if 'save' in p:   # 받은 움짤: 자체 변환
            meta = p['save'](OUT)
        else:
            frames = p['frames'] if 'frames' in p else [p['fn'](i / p['N']) for i in range(p['N'])]
            meta = save(frames, OUT, p['id'], p['fps'])
        item = dict(id=p['id'], title=p['title'], desc=p['desc'], **meta)
        if 'credit' in p:
            item['credit'] = p['credit']
        items.append(item)
        print('ok', p['id'], meta['w'], meta['h'], meta['frames'])
    json.dump(items, open(manifest_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(items), 'items')


if __name__ == '__main__':
    main()
