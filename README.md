# Osteo-Fit CMF Catalog

단일 HTML 카탈로그(다크/화이트 통합, OS 테마 추종 + 토글)를 Flask로 서빙하고, 링크 버전과 단일 파일 버전으로 내보내는 프로젝트.

```
catalog/        Flask 패키지 (templates, static/css, static/js, static/img = 빌드 산출물)
tools/          import_renders.py, freeze.py, inline.py, release.py
tests/          pytest
dist/           내보내기 결과 (git 제외)
```

화면의 그림은 모두 3D 렌더다. `tools/import_renders.py`가 저장소 밖 렌더 폴더들(기본 목록 `..\catalog_시안_261229` + 나중에 바꾼 폴더들)을 순서대로 합쳐 `catalog/static/img/render/`, `set/`에 해시 이름으로 복사하고 `renders.json`을 쓴다. 자세한 내용은 `docs/DEV_NOTES.md` 13번.

이 저장소는 공개다. 화면에 쓰는 그림만 두고, 사진 원본과 사내 메모는 올리지 않는다.

## 실행

```powershell
python -m venv .venv; .venv\Scripts\activate; pip install -r requirements.txt
$env:PYTHONUTF8=1

python tools/import_renders.py          # 바뀔 그림을 보여 주기만 한다
python tools/import_renders.py --apply  # 3D 렌더·포장 그림 복사 + renders.json (한 번에)
flask --app catalog run --debug         # http://127.0.0.1:5000/
pytest
python tools/freeze.py                  # dist/index.html + dist/static/  (file:// 가능)
python tools/inline.py                  # dist/Osteo-Fit_CMF_Catalog.html (단일 파일)
python tools/release.py                 # freeze → inline → pytest
```

마크업을 바꾸려면 `catalog/templates/catalog.html`을 직접 편집한다.

## 배포 (GitHub Pages, catalogv2.gssem.kr)

저장소: https://github.com/gssemkorea/catalog — `main`에 push하면 `.github/workflows/pages.yml`이
`tools/freeze.py` + `tools/inline.py`로 `dist/`를 만들고 GitHub Pages에 배포한다
(필요한 그림은 모두 `catalog/static/img`에 커밋되어 있다). 단일 파일은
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
