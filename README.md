# AI-DESK — AI 가이드 아카이브 · 작업실 장비

직접 써본 AI 기능·프롬프트를 PDF로 묶은 **무료 자료실**과, 쿠팡 파트너스·네이버 쇼핑 커넥트 제휴 링크로 소개하는 **작업실 장비 20선**을 한 페이지에 담은 정적 사이트입니다.
빌드 도구 없이 `HTML + CSS + Vanilla JS`만으로 동작하며, 상품은 `data/products.json`, 무료 PDF는 `data/pdfs.json` 한 파일씩에서 관리합니다.

- 콘셉트: **화이트·블랙 + 탠저린 포인트의 자료실/작업실 아카이브** (모바일 퍼스트)
- 타이포그래피: **Pretendard**(본문·한글) + **Space Grotesk**(영문·숫자). 헤드라인 700~800 굵기, 좁은 자간
- 모바일: **아카이브형 첫 화면** — 52px 컴팩트 상단바 → **AI 가이드 아카이브**(헤더 + 자료 카드 2종 가로 스와이프) → 카테고리 칩 + **2열 장비 그리드**의 1열 2장이 스크롤 없이 함께 보입니다. 상세는 **바텀시트**(하단 CTA 고정)
- 데스크톱: 3~4열 그리드, 아카이브는 좌측 소개 + 우측 카드 그리드(auto-fit 250px), 상세는 중앙 다이얼로그
- 공유 카드(og:image)는 `tools/make-og.py`가 `tools/og.html`을 1200×630으로 촬영해 만듭니다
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
│   ├── pdfs/*.pdf              # 무료 PDF 원본 (Vol.01~05)
│   ├── thumbs/*.webp           # PDF 표지 썸네일 (폭 240px)
│   ├── thumbs/og-ai-desk.png   # 공유 카드 1200×630 (make-og.py 생성)
│   └── products/               # ★ 실물 상품 사진을 두는 곳 (직접 추가)
├── data/
│   ├── products.json           # ★ 상품 데이터 원본
│   ├── pdfs.json               # ★ 무료 PDF 목록 (Vol.05 추가 지점)
│   └── products.fallback.js    # file:// 대비 내장 사본 (자동 생성)
├── tools/
│   ├── make-plates.py          # 상품 일러스트(SVG) 생성기
│   ├── build-fallback.py       # products.json → products.fallback.js
│   ├── qa.py                   # 로컬 서버 + Playwright 검수·스크린샷
│   ├── og.html · make-og.py    # 공유 카드(og:image) 템플릿·촬영 스크립트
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
    "search": "https://www.coupang.com/np/search?q=로지텍+K380",
    "naver": ""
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
| `link.naver` | – | 네이버 쇼핑 커넥트 링크. 값이 있으면 상세 시트에 **네이버에서 보기** 버튼이 함께 노출되고, 비어 있으면 버튼이 숨습니다. |

히어로 상단 "이번 주 픽"은 v3 슬림 도크 개편에서 사라졌습니다. `meta.heroPicks` 값은 남아 있지만 화면에는 쓰이지 않습니다.

```json
"meta": { "heroPicks": ["xiaomi-mijia-1s", "logitech-mx-master4", "manrep-3in1", "toast-mood-light"] }
```

### 3-2. 실물 사진 넣기 (`image` 필드) — 자동 반영

`image` 값이 비어 있지 않고 로드되면 **카드 · 상세 바텀시트**가 모두 실제 사진으로 바뀝니다.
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

- 카테고리: `categories` 배열에 `{ "id", "no", "label", "short", "en", "desc" }` 추가 → 탭과 필터가 자동 생성됩니다. `short`는 모바일 칩에 쓰는 짧은 이름입니다.
- 셋업: `bundles` 배열에 `{ "id", "no", "name", "subtitle", "items": [id…], "note" }` 추가. 합계 금액은 자동 계산됩니다.
- 푸터 방문자 카운터: `abacus.jasoncameron.dev`(무료·키 불필요·CORS 허용)의 `hit`/`get`을 씁니다. 같은 탭 새로고침 시 중복 +1을 막으려고 `sessionStorage`(`desk-atelier-visit`)로 한 번만 `hit` 합니다. 키는 `desk-atelier/visits`(누적), `desk-atelier/day-YYYYMMDD`(오늘)이고, API가 죽으면 푸터 카운터가 조용히 숨습니다.

### 3-5. 무료 PDF 추가 (Vol.05 …)

1. PDF를 `assets/pdfs/`에 넣고, 표지 이미지를 폭 240px WebP로 만들어 `assets/thumbs/`에 둡니다.
2. `data/pdfs.json`의 `items` 배열에 항목을 추가합니다. 노출 순서는 `order` 값(없으면 배열 순서)을 따릅니다. 카드 개수는 아카이브 헤더의 `2종 공개` 표시(`#archiveCount`)에 자동 반영되고, 항목이 1개면 단독 카드 레이아웃(`.archive.is-single`)으로 자동 전환됩니다.

```json
{
  "id": "vol05",
  "order": 2,
  "vol": "VOL.05",
  "pages": 8,
  "title": "카드에 보이는 제목",
  "short": "짧은 제목",
  "subtitle": "데스크톱 카드에 한 줄로 보이는 설명",
  "file": "assets/pdfs/새파일.pdf",
  "thumb": "assets/thumbs/vol04-cover.webp",
  "accent": "#2B31D6",
  "accentSoft": "#EDEEFB",
  "size": "1.2MB"
}
```

`accent`는 VOL 표기와 다운로드 버튼 호버 색, `accentSoft`는 카드 배경입니다.
`PDF 받기 ↓` 버튼은 `href` + `download`라서 클릭 즉시 내려받고, `미리보기`는 새 탭에서 PDF를 엽니다.

## 4. 제휴 링크(쿠팡 파트너스 · 네이버 쇼핑 커넥트) 넣기

지금은 모든 상품이 **쿠팡 검색 URL**(`link.search`)과 **네이버 쇼핑 검색 URL**(자동 생성)로 연결됩니다.
링크를 발급받으면 `data/products.json`의 해당 상품 `link`에 넣고 `python3 tools/build-fallback.py`만 다시 실행하면 됩니다.

| 넣는 곳 | 칸 | 결과 |
|---|---|---|
| 쿠팡 파트너스 | `"link": { "partners": "https://link.coupang.com/a/XXXXXX" }` | 카드·상세의 **쿠팡** 버튼이 파트너스 링크로 이동 |
| 네이버 쇼핑 커넥트 | `"link": { "naver": "https://naver.me/XXXXXX" }` | 카드·상세의 **네이버** 버튼이 쇼핑 커넥트 링크로 이동 |

카드와 상세 바텀시트 모두 두 버튼을 나란히 배치합니다(모바일 390px·데스크톱 1280px 모두 한 줄).
`link.naver`가 비어 있어도 버튼은 숨지 않고 **네이버 쇼핑 검색 결과**로 연결됩니다. `link.partners`가 없으면 쿠팡 검색 결과로 연결됩니다.
두 버튼 모두 `rel="nofollow sponsored noopener"`, 새 창으로 열립니다.

### 4-1. 링크 발급용 구글 시트

구글 드라이브에 **DESK_ATELIER_상품링크_마스터** 시트를 만들어 두었습니다(20개 상품, 열: 번호·id·카테고리·상품명·브랜드·참고가격·쿠팡 검색 URL·쿠팡파트너스 링크·네이버 쇼핑커넥트 링크·실물 이미지 URL·비고).
시트에 링크를 채운 뒤 `data/products.json`으로 옮기면 됩니다. "안내" 탭에 작성 방법과 공정위 고지 문구가 있습니다.

> 공정위 문구는 상단 고지 스트립, 아틀리에 섹션, 푸터 3곳(+`meta.disclosure`, 상세 시트 하단)에 들어 있습니다. 쿠팡 파트너스와 네이버 쇼핑 커넥트가 함께 쓰일 수 있는 문구로 되어 있으니, 문구를 바꿀 때는 `index.html`에서 일괄 검색하세요.

## 5. 배포

### Cloudflare Pages (현재 운영)

- 저장소 `gustjr1118-ai/desk-atelier`의 `main` 브랜치와 연결되어 있고, push하면 자동 배포됩니다.
- 빌드 명령·출력 폴더는 **비워 둡니다**(정적 파일 루트 배포).
- 도메인: `https://desk-atelier.pages.dev` (확정)
  (2026-12-10 확인 시점에 `ai-desk.pages.dev`는 **다른 Cloudflare Pages 프로젝트가 선점**하고 있어,
   사이트 주소는 기존 `desk-atelier.pages.dev`를 그대로 쓰기로 확정했습니다.
   `index.html`의 `canonical`·`og:url`·`og:image`·`twitter:image`와 `tools/og.html`의 도메인 표기도 `desk-atelier.pages.dev` 기준입니다.
   나중에 도메인을 바꾸면 이 네 곳(5줄)과 `tools/qa.py`의 기대값을 같이 고치고 `python3 tools/make-og.py`로 공유 카드를 다시 구우면 됩니다.)

### 공유 카드(og:image) 갱신

```bash
python3 tools/make-og.py     # tools/og.html → assets/thumbs/og-ai-desk.png (1200×630)
```

표지를 바꾸면 `tools/og.html`의 `<img src>`만 바꿔 다시 촬영하면 됩니다.

### GitHub Pages (예비)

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
- 검사 항목: 콘솔 에러, 페이지 에러, 깨진 이미지, 가로 스크롤, 2열/3열/4열 그리드,
  390×844 첫 화면에서 아카이브 아래 **장비 1열 2장(이미지+제목)이 함께 노출**되는지(그리드 시작 ≤430px),
  PDF 카드 2장·응답 200·표지 썸네일·`download` 속성·1번=Meta Muse/2번=ChatGPT dot,
  스티키 상단바 위치, 필터 바텀시트 열기·적용·초기화, 상세 바텀시트·듀얼 버튼, 카드 구매 버튼 새 탭,
  푸터 방문자 카운터(표시·새로고침 시 `hit` 없이 `get`만·API 실패 시 숨김).
   QA 중에는 카운터 응답을 가로채 실제 방문 수를 올리지 않습니다.
- 스크린샷: `preview/ai-desk-mobile-first.png`, `ai-desk-mobile-filter.png`, `ai-desk-mobile-detail.png`,
  `ai-desk-desktop.png`, `ai-desk-tablet.png`, `ai-desk-mobile-320.png`, `ai-desk-mobile-footer.png`,
  `ai-desk-desktop-footer.png`, `ai-desk-counter-mobile.png`, `ai-desk-counter-desktop.png`.
  서버는 스크립트가 끝나면 자동 종료됩니다.
- 이 작업 환경에서는 Playwright 브라우저가 시스템 라이브러리를 못 찾는 경우가 있어, 필요하면 아래처럼 실행합니다.
  ```bash
  LD_LIBRARY_PATH=/workspace/.libs/usr/lib/x86_64-linux-gnu python3 tools/qa.py
  ```
- `preview/`는 `.gitignore`에 들어 있어 저장소에는 올라가지 않습니다.

## 7. 참고

- 가격은 작성 시점의 판매가를 참고한 대략값이며, 화면에도 그렇게 고지합니다. 실제 가격은 판매처·옵션·시점에 따라 달라집니다.
- `plate` 이미지는 **편집용 일러스트**입니다(실제 상품과 다를 수 있음). 사이트 하단에도 같은 문구가 표시됩니다.
- 폰트는 CDN(Pretendard · Space Grotesk)을 쓰며, 로드되지 않아도 시스템 산세리프로 정상 표시됩니다.
