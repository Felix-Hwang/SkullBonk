# SKULL BONK

해골이 몰려오는 몬스터 10종을 10분 동안 버티는 three.js 캐주얼 3D 서바이버 게임.
한국어 · English · 简体中文 · Bahasa Melayu를 지원합니다.

## 페이지

| 경로 | 내용 |
| --- | --- |
| `/` | 시작 페이지 |
| `/game/` | 게임 본편 (PC, 모바일) |
| `/prototype/` | 첫 프로토타입 (박스 그래픽) |
| `/assets/map_demo.html` | 새 맵 + 캐릭터 에셋 걷기 데모 |
| `/assets/viewer.html` | 캐릭터 애니메이션, 소품, 아이템 뷰어 |
| `/assets/vat_demo.html` | 고블린 군중(VAT) 성능 테스트 |

## 조작

| | |
| --- | --- |
| PC | WASD 이동 · 마우스 드래그 또는 Q/E 카메라 · 휠 줌 · SPACE 점프 (공중에서 한 번 더: 이중 점프) |
| 모바일 | 왼쪽 드래그 이동 · 오른쪽 드래그 카메라 · 점프 버튼 (이중 점프) |
| 공통 | ESC / P 또는 상단바 버튼으로 일시정지, ESC · 브라우저 뒤로 가기로 창 닫기 |

`/game/?debug`로 열면 FPS 통계, BENCH 패널, `window.__sb`가 켜집니다.

## 코드 구조

- `game/css/`: `theme.css`(디자인 토큰, 랜딩 페이지와 공유) · `components.css` · `layout.css` · `hud.css` · `screens.css` · `fx.css`
- `game/js/i18n/`: `t(key, params)`와 언어별 사전(`ko`, `en`, `zh`, `ms`). 새 문구는 네 파일에 같은 키로 추가합니다.
- `game/js/screens.js`: 모달 스택. ESC와 뒤로 가기가 맨 위의 닫을 수 있는 창을 닫고, 게임 중 스택이 비어 있지 않으면 일시정지합니다.
- `game/js/boot.js`(로딩 화면) · `title.js` · `pause.js` · `settingsui.js` · `results.js` · `transition.js`(아이리스 전환)

## 아이콘과 공유 이미지

`game/icons/icon.svg`를 고친 뒤(공유 이미지 `og.png`는 Blender 렌더라 아래 에셋 단계에서 만듭니다):

```powershell
uv run tools/make_icons.py
```

## 배포 (GitHub Pages)

`main`에 push하면 `.github/workflows/pages.yml`이 `tools/build_site.py`로 `_site/`를 만들어 배포합니다.
공개되는 파일은 `build_site.py`의 `PUBLISH` 목록(게임, 랜딩, `404.html`, 데모)뿐이고, `.blend`와 Blender 스크립트는 저장소에만 남습니다.

처음 한 번: 저장소 **Settings → Pages → Build and deployment → Source** 를 **GitHub Actions** 로 설정.

로컬 확인:

```powershell
uv run --no-project python tools/build_site.py
uv run --no-project python -m http.server 8766 -d _site
```

## 에셋 다시 만들기

Blender 5.3에서 `assets/skull_bonk_assets.blend`를 열고 Python 콘솔에서:

```python
exec(open(r"C:/Source/SkullBonk/assets/blender/build_all.py", encoding="utf-8").read())
run(["characters", "props", "pickups", "boss", "map", "vat", "enemies"])
renders.build(r"C:/Source/SkullBonk/game/img")  # 도감 초상화 + og.png
```

결과물은 `assets/models/`에 저장됩니다. 해골과 고블린 원본은 `.blend` 안에만 있고(스크립트 없음),
`characters` 단계가 모서리를 둥글리고 눈을 키운 사본(`*_Cute`)을 만들어 `skeleton.glb`, `goblin.glb`로 내보냅니다.
몬스터 10종은 `enemy_rig.py`, `enemy_small.py`, `enemy_big.py`가 만들고 `enemies` 단계가 VAT(위치 + 법선)로 굽습니다.

## 에셋 규격

- 1 유닛 = 1 m, 원점은 발밑, 정면은 +Z (three.js 기준)
- `map.json`: 장애물(x, z, r, 절벽은 top), 지역 4곳, 성소 / `map_height.bin`: 321×321 float32 높이 (1 m 간격)
- `goblin_lod_vat.*`: 데모용 군중 고블린(423 삼각형). `assets/js/vat.js`로 InstancedMesh에서 재생
- `enemy_<id>_vat.*`: 몬스터 10종(정점 136–313개, 삼각형 400개 이하), Run 12프레임 반복 + Attack 20프레임. `_vat_nrm.bin`은 프레임별 법선, `_EMIT` 속성은 발광 마스크. 굽힌 목록은 `enemies.json`
