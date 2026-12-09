# DESK ATELIER — 데스크테리어 편집숍

쿠팡 파트너스 상품을 모아 소개하는 정적 큐레이션 사이트입니다.
빌드 도구 없이 `HTML + CSS + Vanilla JS`만으로 동작하며, 상품은 `data/products.json` 한 파일에서 관리합니다.

- 콘셉트: **화이트·블랙 + 탠저린 포인트의 영한 셀렉트숍** (모바일 퍼스트)
- 타이포그래피: **Pretendard**(본문·한글) + **Space Grotesk**(영문·숫자). 헤드라인 700~800 굵기, 좁은 자간
- 모바일: 2열 상품 그리드, 상단 고정(스티키) 카테고리 바 + **필터 바텀시트**, 상세는 **바텀시트**(하단 CTA 고정)
- 데스크톱: 3~4열 그리드, 히어로 쇼룸 일러스트 + 핫스팟 핀, 상세는 중앙 다이얼로그
- 라이트/다크 톤 전환 (토글, `localStorage` 저장 · 기본 라이트)
- 20개 셀렉션 · 5개 카테고리 · 3개 셋업 제안

---

## 1. 폴더 구조

```
desk-atelier/
├── index.html                  # 페이지 마크업 (상품은 여기에 없습니다)
├── assets/
│   ├── css/styles.css          # 디자인 토큰·레이아웃·컴포넌트 (모바일 퍼스트)
│   ├── js/app.js               # 데이터 로드 → 렌더 → 필터·검색·바텀시트
│   ├── img/products/*.svg      # 상품별 편집 일러스트 20점 (= plate)
│   └── products/               # ★ 실물 상품 사진을 두는 곳 (직접 추가)
├── data/
│   ├── products.json           # ★ 상품 데이터 원본
│   └── products.fallback.js    # file:// 대비 내장 사본 (자동 생성)
├── tools/
│   ├── make-plates.py          # 상품 일러스트(SVG) 생성기
│   ├── build-fallback.py       # products.json → products.fallback.js
│   ├── qa.py                   # 로컬 서버 + Playwright 검수·v2 스크린샷
│   └── publish.sh              # GitHub push + Pages 활성화
├── preview/                    # 검수 스크린샷 (git에는 올리지 않음)
└── README.md
```

## 2. 로컬에서 보기

```bash
# 프로젝트 폴더에서
python3 -m http.server 8000
# → http://localhost:8000
```

`index.html`을 `file://`로 바로 열어도 됩니다. 이때 `fetch()`가 차단되면
`data/products.fallback.js`의 내장 데이터로 자동 렌더링됩니다(콘솔에 안내 로그 1회).

> 상품 데이터(`products.json`)를 수정한 뒤에는 **반드시** 아래를 실행해 주세요.
> ```bash
> python3 tools/build-fallback.py     # 내장 사본 갱신
> ```

## 3. 상품 추가하기 (30개·50개로 늘리기)

### 3-1. 상품 객체 한 개 추가

`data/products.json`의 `products` 배열에 아래 형식으로 추가합니다. **배열 순서가 곧 노출 순서(추천순)** 입니다.

```json
{
  "id": "logitech-k380",
  "name": "로지텍 K380 블루투스 키보드",
  "brand": "LOGITECH",
  "category": "input",
  "price": 39900,
  "badge": "가성비",
  "tagline": "세 대를 오가는 가장 조용한 키보드",
  "summary": "한 줄 소개. 모달 상단에는 tagline이, 카드에는 이 문장이 쓰입니다.",
  "reasons": ["이 제품을 고른 이유 1", "이유 2", "이유 3"],
  "checkpoints": [
    { "title": "확인 항목 이름", "text": "왜 확인해야 하는지 2~3문장." },
    { "title": "두 번째 항목", "text": "…" },
    { "title": "세 번째 항목", "text": "…" }
  ],
  "specs": [
    { "label": "연결", "value": "블루투스" },
    { "label": "전환", "value": "3대" }
  ],
  "combo": ["pu-desk-mat-8040", "led-digital-clock"],
  "image": "assets/products/21-k380.jpg",
  "plate": "assets/img/products/21-k380.svg",
  "link": {
    "partners": null,
    "search": "https://www.coupang.com/np/search?q=로지텍+K380"
  }
}
```

| 필드 | 필수 | 설명 |
|---|---|---|
| `id` | ✅ | 고유 문자열. 앵커(`#id`), 셋업 구성, 조합 추천에서 참조됩니다. |
| `name` | ✅ | 상품명. 카드·모달 제목 |
| `brand` | ✅ | 카드·모달의 브랜드 표기 |
| `category` | ✅ | `categories[].id` 중 하나 |
| `price` | ✅ | 숫자(원). 가격 필터(2만/2~5만/5만 이상)와 셋업 합계에 쓰입니다. |
| `badge` | – | `"BEST"`, `"가성비"`, `"EDITOR'S PICK"` 등 카드 상단 배지 |
| `tagline` | ✅ | 카드·모달의 한 줄 카피 |
| `summary` | – | 검색 대상에 포함되는 소개문 |
| `reasons` | ✅ | 모달 "이 제품을 고른 이유" (2~3개 권장) |
| `checkpoints` | ✅ | 모달 "구매 전 체크포인트" (3~4개 권장) |
| `specs` | – | 모달 "한눈에 보기" 칩. 제조사 공개 정보만 적으세요. |
| `combo` | – | "함께 두면 좋은 조합"에 노출할 다른 상품 `id` 2개 |
| `image` | – | **실물 상품 사진** 경로 또는 `https://` URL. **비워 두면 일러스트가 표시됩니다.** |
| `plate` | ✅ | **편집 일러스트** 경로 (사진이 없거나 실패했을 때의 폴백) |
| `link.partners` | – | `https://link.coupang.com/a/…` 파트너스 링크. 있으면 이 링크가 우선! |
| `link.search` | ✅ | 파트너스 링크가 없을 때 쓰는 쿠팡 검색 URL |

히어로 상단 "이번 주 픽"에 띄울 상품은 `meta.heroPicks` 배열에 `id`를 순서대로 적습니다(최대 4개 권장).

```json
"meta": { "heroPicks": ["xiaomi-mijia-1s", "logitech-mx-master4", "manrep-3in1", "toast-mood-light"] }
```

### 3-2. 실물 사진 넣기 (`image` 필드) — 자동 반영

`image` 값이 비어 있지 않고 로드되면 **카드 · 히어로 픽 · 핀 미리보기 · 상세 바텀시트**가 모두 실제 사진으로 바뀝니다.
값이 비어 있거나(빈 문자열), 파일이 없거나, URL이 깨져 로드에 실패하면 **자동으로 `plate`(일러스트)로 폴백**합니다. 코드 수정은 필요 없습니다.

**(a) 파일로 넣기 — 권장**

1. 사진을 `assets/products/` 폴더에 저장합니다. (폴더가 없으면 만드세요)
   - 파일명 예: `assets/products/01-xiaomi-1s.jpg`
2. `products.json`의 해당 상품에 경로를 적습니다.
   ```json
   "image": "assets/products/01-xiaomi-1s.jpg",
   "plate": "assets/img/products/01-xiaomi-lightbar.svg"
   ```
3. `python3 tools/build-fallback.py` 실행 → 새로고침.

**(b) 외부 URL로 넣기**

```json
"image": "https://example.com/images/k380.jpg"
```

- 바로 반영되지만, 남의 이미지를 그대로 쓰면 권리가 문제될 수 있고 핫링크가 깨질 수 있습니다.
  **직접 다운로드해 `assets/products/`에 두는 쪽을 권장**합니다.
- 쿠팡 상품 이미지를 쓸 때는 쿠팡 파트너스/판매처의 이미지 이용 조건을 확인하세요.

**(c) 사진 규격**

| 항목 | 권장 |
|---|---|
| 비율 | **4:3 가로**(예: 1200×900). 1:1 정사각도 잘 맞습니다. |
| 크기 | 가로 1200px 내외, 300KB 이하 (WebP/JPG) |
| 구도 | 상품이 프레임 가운데, 배경은 단순하게 |
| 크롭 | 카드·모달은 `object-fit: cover`로 **가운데 기준 크롭**됩니다. 여백이 크면 `plate`처럼 여백 없이 꽉 차게 보이도록 미리 잘라 두세요. |

> 사진과 일러스트를 섞어 써도 됩니다. 아직 사진이 없는 상품은 `"image": ""`로 두면 그대로 일러스트가 나옵니다.
> `image`가 비어 있는 상품의 `plate`는 지우지 마세요. 폴백이 사라집니다.

### 3-3. 마무리

```bash
python3 tools/build-fallback.py   # 내장 사본 갱신
python3 tools/qa.py               # 검수 + preview/ v2 스크린샷 재생성 (선택)
```

### 3-4. 카테고리·셋업 추가

- 카테고리: `categories` 배열에 `{ "id", "no", "label", "en", "desc" }` 추가 → 탭과 필터가 자동 생성됩니다.
- 셋업: `bundles` 배열에 `{ "id", "no", "name", "subtitle", "items": [id…], "note" }` 추가. 합계 금액은 자동 계산됩니다.
- 히어로 핀: `assets/js/app.js`의 `PINS` 배열에서 상품 `id`와 위치(%)를 지정합니다. (핀은 데스크톱 히어로에만 표시)

## 4. 쿠팡 파트너스 링크로 교체하기

지금은 모든 상품이 **쿠팡 검색 URL**(`link.search`)로 연결됩니다.
파트너스에서 상품별 링크를 발급받으면:

1. `data/products.json`에서 해당 상품의 `"partners": null` → `"partners": "https://link.coupang.com/a/XXXXXX"` 로 교체
2. `python3 tools/build-fallback.py` 실행

`link.partners`가 있으면 상세 바텀시트의 **쿠팡에서 보기** 버튼이 자동으로 그 링크를 사용합니다
(`rel="nofollow sponsored noopener"`, 새 창). 링크가 없을 때만 "지금은 쿠팡 검색 결과로 연결됩니다" 안내가 표시됩니다.

> 공정위 문구는 상단 고지 바, 아틀리에 섹션, 푸터 3곳에 들어 있습니다. 문구를 바꿀 때는 `index.html`에서 일괄 검색하세요.

## 5. 배포

### GitHub Pages (현재 저장소)

```bash
# 저장소: https://github.com/gustjr1118-ai/desk-atelier.git
git push -u origin main
```

Pages: 저장소 → Settings → Pages → Source `Deploy from a branch` / `main` / `/ (root)`
→ `https://gustjr1118-ai.github.io/desk-atelier/`

페이지 설정을 켠 뒤에는 아래 스크립트로 push + Pages 활성화를 한 번에 처리할 수 있습니다.
(저장소는 미리 만들어져 있어야 하며, GitHub 앱에 Pages 권한이 없으면 Settings에서 한 번만 켜 주세요.)

```bash
bash tools/publish.sh gustjr1118-ai/desk-atelier
```

### Vercel / Netlify

- **Vercel**: New Project → 저장소 선택 → Framework Preset `Other`, Build Command 비움, Output Directory `.`
- **Netlify**: Add new site → Import an existing project → Build command 비움, Publish directory `.`

## 6. 검수

```bash
python3 tools/qa.py
```

- 로컬 HTTP 서버를 임시로 띄우고 Playwright로 **모바일(390×844) 우선**, 데스크톱(1280×800), 태블릿(768), 320px를 촬영합니다.
- 검사 항목: 콘솔 에러, 페이지 에러, 깨진 이미지, 가로 스크롤, 2열/3열/4열 그리드, 스티키 카테고리 바 위치,
  필터 바텀시트 열림·적용·초기화, 상세 바텀시트 위치·하단 CTA 노출, 터치 타깃 최소 높이, 사진→일러스트 폴백.
- 스크린샷: `preview/v2-mobile-hero.png`, `v2-mobile-collection.png`, `v2-mobile-filter.png`,
  `v2-mobile-modal.png`, `v2-desktop-hero.png` 등. 서버는 스크립트가 끝나면 자동 종료됩니다.
- `preview/`는 `.gitignore`에 들어 있어 저장소에는 올라가지 않습니다.

## 7. 참고

- 가격은 작성 시점의 판매가를 참고한 대략값이며, 화면에도 그렇게 고지합니다. 실제 가격은 판매처·옵션·시점에 따라 달라집니다.
- `plate` 이미지는 **편집용 일러스트**입니다(실제 상품과 다를 수 있음). 사이트 하단에도 같은 문구가 표시됩니다.
- 폰트는 CDN(Pretendard · Space Grotesk)을 쓰며, 로드되지 않아도 시스템 산세리프로 정상 표시됩니다.
