# 도트 갤러리

움직이는 도트 그림 40점이 걸린 3D 전시 공간입니다. 전시실은 네 곳입니다. 브라우저에서 바로 열립니다.

- 주소: `/gallery/`
- 조작: PC는 WASD·방향키로 걷고 마우스로 끌어서 둘러봅니다. 휴대폰은 왼쪽 아래 조이스틱으로 걷고 화면을 끌어서 둘러봅니다.
- 그림을 누르면 정면으로 다가가 제목과 설명이 나오고, GIF로 내려받을 수 있습니다.

## 구성

- `index.html`, `main.js`: 갤러리 화면 (Three.js r188, `vendor/`에 포함)
- `art/`: 작품 파일. `<id>.gif`는 내려받기용, `<id>_sheet.png`는 3D 공간에서 쓰는 프레임 묶음, `art.json`은 목록
- `tools/`: 작품을 만드는 파이썬 코드. 1·2관과 4관 8점은 이 코드로 직접 그렸습니다.
- `tools/sources/`: 3관·4관에 실은 외부 작품 원본 12점 (OpenGameArt.org, CC0·CC-BY 3.0·OGA-BY 3.0). 작가와 출처는 `tools/sources/README.md`와 각 작품 설명에 있습니다.

## 작품 다시 만들기

```
pip install numpy pillow
python3 gallery/tools/make_art.py gallery/art            # 전체
python3 gallery/tools/make_art.py gallery/art candle      # 한 점만
```
