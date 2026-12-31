# Osteo-Fit CMF Catalog

단일 HTML 카탈로그(다크/화이트 통합, OS 테마 추종 + 토글)를 Flask로 서빙하고, 링크 버전과 단일 파일 버전으로 내보내는 프로젝트.

```
catalog/        Flask 패키지 (templates, static/css, static/js, static/img = 빌드 산출물)
assets_src/     빌드 입력: legacy/(구 HTML에서 추출), banners.json, overrides.json, required_keys.txt
tools/          import_renders.py, build_assets.py, make_template.py, freeze.py, inline.py, release.py, extract_legacy.py
tests/          pytest
ref/            2025-10-15 구 카탈로그 2종 (보관)
dist/           내보내기 결과 (git 제외)
```

화면의 그림은 모두 3D 렌더다. `tools/import_renders.py`가 저장소 밖 렌더 폴더들(기본 목록 `..\catalog_시안_261229` + 나중에 바꾼 폴더들)을 순서대로 합쳐 `catalog/static/img/render/`, `set/`에 해시 이름으로 복사하고 `renders.json`을 쓴다. 자세한 내용은 `docs/DEV_NOTES.md` 13번.

아래 제품 사진 파이프라인은 로고와 이전 사진 보관용으로만 남아 있다. 원본 제품 사진은 이 저장소와 같은 상위 폴더의 `company_db\Product_img\final_product_img` (읽기 전용). 빌드는 이를 읽어 `catalog/static/img/products/`에 400/800/full webp를 만든다.

## 실행

```powershell
python -m venv .venv; .venv\Scripts\activate; pip install -r requirements.txt
$env:PYTHONUTF8=1

python tools/import_renders.py          # 바뀔 그림을 보여 주기만 한다
python tools/import_renders.py --apply  # 3D 렌더·포장 그림 복사 + renders.json (한 번에)
python tools/build_assets.py            # 이미지 파생 + manifest.json (증분)
flask --app catalog run --debug         # http://127.0.0.1:5000/
pytest
python tools/freeze.py                  # dist/index.html + dist/static/  (file:// 가능)
python tools/inline.py                  # dist/Osteo-Fit_CMF_Catalog.html (단일 파일)
python tools/release.py [--public]      # build → pytest → freeze → inline
```

`tools/extract_legacy.py`와 `tools/make_template.py`는 구 HTML에서 1회 변환할 때만 쓴 도구다(`make_template.py`는 지금 실행하면 중단된다). 마크업을 바꾸려면 `catalog/templates/catalog.html`을 직접 편집한다.

## 배포 (GitHub Pages, catalogv2.gssem.kr)

저장소: https://github.com/gssemkorea/catalog — `main`에 push하면 `.github/workflows/pages.yml`이
`tools/freeze.py` + `tools/inline.py`로 `dist/`를 만들고 GitHub Pages에 배포한다
(company_db 불필요: `catalog/static/img`가 커밋되어 있음). 단일 파일은
https://catalogv2.gssem.kr/Osteo-Fit_CMF_Catalog.html 로 받을 수 있다.

1회 설정: Settings → Pages → Build and deployment → Source = **GitHub Actions**,
Custom domain = `catalogv2.gssem.kr` (Enforce HTTPS 체크).
DNS: `catalogv2.gssem.kr` → CNAME `gssemkorea.github.io`.

새 렌더 반영 순서: 새 렌더 폴더를 `tools/import_renders.py`의 `LAYERS`에 추가 → `python tools/import_renders.py`로
바뀔 그림 확인 → `--apply` → `pytest` → commit(`catalog/static/img` 포함) → push.

## 3D 샘플 페이지 (`/3d`)

`catalog/templates/sample3d.html` — `<model-viewer>`로 Draco GLB를 마우스/터치 360° 회전해 보는 검토용 페이지.
모델은 `catalog/static/models/sample_star_plate.glb`(원본 69.9 MB → 2.06 MB, AI 생성 모델이라 형상 참고용).
경량화: `npx @gltf-transform/cli simplify in.glb simp.glb --ratio 0.05 --error 0.005` →
`npx @gltf-transform/cli optimize simp.glb out.glb --compress draco --texture-compress webp --texture-size 2048 --simplify false`.
배포본은 `dist/3d.html`(https://catalogv2.gssem.kr/3d). 원본 `.glb`는 저장소 루트에서 제외(`/*.glb`).

## 이미지 키 해석 순서

1. `assets_src/overrides.json` (명시 매핑)
2. `final_product_img/**/<key>.png`
3. `tools/config.py` MIRROR (좌우 반전 생성)
4. ALIAS (스프레드 이미지와 동일한 키)
5. `assets_src/legacy/products/<key>.webp`
6. → `catalog/static/img/missing.txt`

결과 요약은 `catalog/static/img/build_report.txt`. 히어로/밴드 사진은 `assets_src/banners.json`에서 교체한다(현재 전부 `license: unverified` → `release.py --public` 차단).

## 데이터

Phase 1(현재)은 마크업 고정. 품목 마스터 CSV(`Gssem_Solution\DB\16_OsteoFit CMF 품목.csv`, 272종)와 카탈로그(335종) 정합 후 Phase 2에서 CSV 구동으로 전환한다.
