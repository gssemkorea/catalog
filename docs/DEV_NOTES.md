# 개발 노트 (Osteo-Fit CMF 카탈로그)

기준일 2026-10-23. 카탈로그 데이터·이미지에서 아직 해결되지 않은 항목을 기록한다. 해결되면 이 파일과 `tools/config.py`의 해당 표를 같이 갱신한다.

## 1. 사진이 없는 모델 → 유사 모델 사진으로 임시 대체

카드에 "사진 없음" 빈 칸이 남지 않도록 비슷한 모델의 사진을 대신 보여준다. 페이지에는 표시하지 않는다(사용자 결정 2026-10-23). `tools/config.py`의 `SUBSTITUTE` 표가 원천이고, 템플릿의 해당 카드 앞에 Jinja 주석(`{# 160-3003 … #}`)으로 위치를 남겨 두었다. 빌드 리포트 `SUBSTITUTE_PHOTOS` 항목으로 감사할 수 있다.

| 품번 | 품명 | 대체 사진 | 비고 |
|---|---|---|---|
| 160-3003 | Mid Plate Straight 2 Hole large | 160-3002 (2 Hole medium) | 2013판 160-2001/2002 → 2026판 3001/3002/3003. large 실촬영 필요 |
| 160-4050 | Mid Plate Square small | 160-4051 (Square) | small 실촬영 필요 |

실제 사진이 생기면: `final_product_img\Osteo-Mid Plates\<품번>.png`에 넣고 `SUBSTITUTE`에서 해당 줄을 지운 뒤 `tools/build_assets.py` 실행. 템플릿의 Jinja 주석은 `catalog.html`과 `tools/make_template.py`의 `CONTENT_FIXES`에서 함께 지운다.

## 2. 구 HTML에서 추출한 사진만 있는 품번 (legacy, 장변 ≤800px)

`160-OR-090 / 160-OR-100 / 160-OR-145`(Right 앵커 플레이트 실촬영본), `dim_gs1~4`(치수도, 흰 배경·알파 없음 → 다크 모드에서 흰 사각형), `new_case`, `new_visidisk`. 1254px 원본 PNG 확보 시 `final_product_img` 해당 폴더에 넣으면 빌드가 자동으로 우선 사용한다.

## 3. 좌우 반전으로 생성한 사진

`160-0000` ← `160-1000` 좌우 반전(구 HTML과 동일). 레이저 마킹 글자가 뒤집히므로 실촬영본으로 교체 권장.

## 4. 배너 사진 라이선스

`assets_src/banners.json`의 사진은 전부 `license: unverified`(AdobeStock, iStock 등 스톡). 외부 공개 전 확인. `tools/release.py --public`은 미확인 상태에서 중단된다. band_mini(2560px)·band_maxi(3500px)는 4K에서 1.5배 이하 확대된다.

## 5. 품번 수 불일치

카탈로그 HTML 335종 vs 품목 마스터 CSV(`Gssem_Solution\DB\16_OsteoFit CMF 품목.csv`) 272종. CSV 구동 렌더링(Phase 2) 전에 정합 필요.

## 6. 카탈로그 원문 오탈자 (2026-12-29 수정)

Complation→Compression, Calvanium→Calvarium, Retactor→Retractor. 근거는 `카탈로그_기준표_대조_261228` 엑셀의 "카탈로그 고칠 것"이다(이전 노트의 Completion은 틀림). 이미지 키 `222-1038_Cheek_Retactor`는 원본 파일 이름이라 그대로 둔다.

## 7. 품번·품명 정정 (2026-12-29)

근거: `카탈로그_기준표_대조_261228` 엑셀, `상품구성표_카탈로그섹션_261229.xlsx`의 CFS 전사. 템플릿에 직접 고쳤으므로 `tools/make_template.py`를 다시 돌리면 사라진다. 회귀 방지: `tests/test_part_numbers.py`.

반영 완료 (사용자 승인):

| 이전 | 현재 | 근거 |
|---|---|---|
| 160-2013 (Mid L-type Left 4 Hole 13mm) | 160-0213 | CFS 11쪽과 사진 키 |
| 200-1008 (1.0t) | 210-1008 | CFS에 둘 다 있음. 1.0t 3D는 210-1008 |
| 200-0010 (1.0t) | 210-0010 | CFS에 둘 다 있음. 1.0t 3D는 210-0010 |
| 160-3050 medium / 160-3060 small | small / medium | 3D 크기 13.7×8.7 / 17.6×10.6 |

결정 대기:

- 206-1010 (0.6t 10 Hole)이 206-0010과 같은 제품인지. CFS와 사진 키는 206-0010.
- "335 Part numbers"(2곳)와 제품군별 수: 335는 항목 수, 고유 품번은 322.

## 8. 3D 렌더로 교체 (2026-12-29)

페이지의 제품 그림, 배너, 첫 화면, 두개골, 포장이 모두 3D 렌더다. 사진(`img/products`, `img/banners`)은 저장소에 남아 있지만 페이지와 `dist/`에는 쓰이지 않는다. 그래서 1~4번(대체 사진, legacy 사진, 반전 사진, 배너 라이선스)은 화면에 더는 영향이 없다. `release.py --public`의 라이선스 검사는 사진 기준이라 아직 중단된다.

- 배너 배경: `renders.json`의 `bg_*` 6장(흑백 3D 렌더, 투명 유지). 진하기는 `catalog.css` 끝의 `.band-bg` 투명도로 조절한다. 예전 배너 사진은 쓰지 않는다.
- 데이터: `catalog/static/img/renders.json`. `parts`는 품번별 방향 목록이고 첫 번째가 카드 그림(플레이트·기구는 사선 Angle, 스크류 94종은 정면 Front, 뚜껑이 있는 222-1216·222-2001·222-2010은 닫힌 Closed, 마우스를 올리면 Open), `sets`는 세트·두개골·포장·배너.
- 마크업: 카드·표 줄·확대 버튼의 `data-r`이 렌더 품번이다. 222-1038은 부품 4개라 `222-1038|cannula`처럼 나눈다. 새 구역은 `_sections.html`, 앵커 치수도는 `catalog/anchor.py`(품번마다 한 장, 표 줄을 고르면 바뀜).
- 앵커 치수도의 숫자는 기존 카탈로그 값 그대로다(3D에서 잰 값이 아니다).
- 단일 파일판은 9 MB 제한 때문에 품번마다 사선 그림 한 장(최대 400 px)만 담는다.
- 두개골 그림: BodyParts3D, CC BY 4.0 출처 표시를 지우면 안 된다.
- 회귀 방지: `tests/test_renders.py`.

## 9. 플레이트 확대창: 색 선택과 3D (2026-12-31)
- 플레이트를 누르면 `templates/_plate_modal.html` 창이 열린다(`js/plate.js`, `css/plate.css`). 스크류·기구·세트는 예전 `#modal` 그대로. `catalog.js`의 `openPart`가 먼저 `openPlate`를 부른다.
- 색: 원 4개(Silver 기본·Gold·Green·Blue). 정지 그림은 SVG 필터(`#pm-gold` 등, 밝기별 색 표), 3D는 금속 색을 바꾼다. 화면용 색이며 실물 측정값이 아니다.
- `static/models/plates.json`: `std` = 품번의 표준 마감(`silver` = 양극산화 안 함, `null` = 확인 안 됨), `az` = 3D 첫 방위(3D 파일이 있을 때만). 창은 은색으로 열리고, 표준색은 "Standard: ..." 글과 색 단추 아래 점으로 알린다(`null`이면 표시 없음). 표준색이 아니면 Concept 문구가 나온다.
- 3D: `static/models/plates/<품번>.bin` 161종(gzip, 크기를 같은 값으로 맞춘 모양 데이터, 실제 치수 없음). 읽는 법은 `js/viewer3d.js`의 `load`. 없는 33종은 모양이나 치수를 확인하기 전이다. 그 품번의 창에는 "3D view in preparation"이 나온다.
- three.js 0.188.0·three-mesh-bvh 0.10.1은 `base.html`의 importmap(jsdelivr)에서 받는다. 단일 파일에서는 `inline.py`가 3D를 빼고 색만 남긴다.
- 느린 기기는 `plate.js`의 `cost()`가 한 장 계산 시간을 재서 해상도와 표본을 낮춘다. 3D를 못 여는 기기는 정지 그림과 안내 문구.

## 10. 첫 화면 케이스 연출의 그림 크기 (2026-12-31)
- `static/img/motion/`: `h` = 고해상도 화면(2560x1133, 마지막 장면만 3840x1700, 96장), `f` = 일반 화면(1600x708, 96장), `m` = 휴대폰(1200x531, 49장). 셋 다 투명 WebP이고 위아래 빈 여백은 잘라 두었다.
- 방문자는 한 벌만 받는다. 그려지는 폭이 1700픽셀을 넘고 회선이 느리지 않으면 `h`, 창 폭 760 이하면 `m`, 나머지는 `f`(`catalog.js`).
- 내려받기: `Download video` 단추(`.mo-dl`)가 `static/video/osteo-fit-cmf-case.mp4`(8초, 2560x1440, 소리 없음)를 준다. 같은 그림 96장으로 만든 별도 파일이라, 연출 그림을 바꾸면 이 영상도 다시 만든다. 단일 파일판에는 단추가 없다.
- 큰 그림은 그리는 순간에 풀면 끊긴다. `pick()`이 앞으로 쓸 몇 장을 미리 풀어 두고 지난 것은 버린다.

## 11. 본 화면의 두 방식: 넘김과 스크롤 (2026-12-31)
- 위쪽 막대의 `넘김`·`스크롤` 단추로 고른다. 처음 온 방문자는 넘김이고, 고른 방식은 브라우저에 저장된다(`localStorage`의 `osteofit.page` = `pages`/`scroll`).
- 넘김: `html.pg`일 때만. `main`이 가로 틀이고 `.ch` 하나가 한 화면이다(8개). 메뉴·아래 막대·좌우 화살표·밀기로 넘긴다. 제품군 안의 묶음 목록(`.gidx`)은 `js/chapters.js`가 만든다.
- 스크롤: 예전 한 장짜리 페이지. 구역 순서와 메뉴도 예전 그대로다. Complete Sets(`#sets`)는 스크롤에서는 첫 구역 묶음 끝, 넘김에서는 Packaging 화면에 놓이도록 `arrange()`가 옮긴다.
- 메뉴에서 `.one`은 스크롤에서만, `.turned`는 넘김에서만 보인다. `#system`, `#sets`, `#packaging` 같은 예전 주소는 두 방식에서 모두 열린다.
- 스크립트가 없거나 인쇄할 때는 항상 한 장짜리다(`css/chapters.css`의 넘김 규칙은 `@media screen` 안에만 둔다).
- 그림 칸 제목 높이: `.set`의 그림 위 여백은 `--pad` 하나로 정한다. 꽉 찬 그림(`.full`)은 그만큼 높아서 옆 칸과 제목 줄이 맞는다.
- 회귀 방지: `tests/test_chapters.py`.

## 12. 포장 그림과 확대 (2026-12-31)
- 품번마다 봉투 하나에 하나씩 든 그림이 마지막 보기(`Packed`)다. 3840픽셀 화면으로 렌더해 빈 여백만 잘라 낸 투명 WebP(봉투 긴 변 3400픽셀 이상)이고 카드에는 쓰지 않는다.
- 넣는 법: 13번. 포장 그림도 `tools/import_renders.py`가 같이 넣는다(예전 `import_packs.py`는 없앴다).
- 봉투 크기는 그림용으로 정한 값이다(실제 포장 규격이 아니다). 라벨과 인쇄는 넣지 않았다. 앵커 스크류는 캡에 넣은 모습이다.
- 없는 품번: 키트·케이스·디스크, 모양을 확인하기 전인 플레이트.
- 확대: `js/zoom.js`의 `picZoom(view, alt)`. 휠, 두 손가락, 두 번 누르기, 단추, 키보드(+ - 0, 화살표). 두 창(`plate.js`의 `still`, `catalog.js`의 `show`)이 같이 쓴다. 최대 배율은 그림의 원래 픽셀을 조금 넘는 데까지다.
- 단일 파일판에는 포장 그림이 들어가지 않는다.
- 회귀 방지: `tests/test_packs.py`.

## 13. 그림 가져오기는 한 단계 (2027-01-01)
- `python tools/import_renders.py`는 바뀔 그림만 보여 주고, `--apply`를 붙여야 쓴다. 원본을 모두 확인한 뒤에 쓰므로, 폴더나 그림이 빠져 있으면 아무것도 바꾸지 않고 멈춘다.
- 기본 목록(`BASE`) 위에 나중에 만든 폴더를 순서대로 덮는다. 뒤에 적은 폴더가 이긴다: 스크류 M08 94종(정면이 첫 그림) → 좌우 짝 사선 20종 → 160-4052L~4056L 정면 5종 → 포장 그림. 배너 5장(`b_micro`·`b_mid`·`b_mini`·`b_maxi`·`b_anchor`)은 `SET_LAYERS`.
- **새 그림을 저장소에 직접 넣지 않는다.** 폴더를 `LAYERS`(세트는 `SET_LAYERS`)에 더한다. 직접 넣으면 다음 가져오기 때 예전 그림으로 돌아간다. 2026-12-31까지 위 그림들이 그런 상태였다.
- 파일 이름: `<품번><접미사>-c.webp`(480픽셀), `-f.webp`(큰 그림). 접미사가 여러 개인 폴더는 품번의 보기 전체(포장 제외)를 바꾸고, 하나인 폴더는 그 보기만 바꾼다.
- 확인: 아무것도 바꾸지 않았는데 `no change to the published pictures`가 나오지 않으면, 저장소와 원본 폴더가 어긋난 것이다.
- 원본 폴더는 이 저장소에 없다. 폴더를 옮기거나 지우면 가져오기가 멈춘다(공개된 사이트에는 영향 없음).
- 회귀 방지: `tests/test_import_renders.py`.
