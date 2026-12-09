# DESK ATELIER — 데스크테리어 편집숍

쿠팡 파트너스 상품을 모아 소개하는 정적 큐레이션 사이트입니다.
빌드 도구 없이 `HTML + CSS + Vanilla JS`만으로 동작하며, 상품은 `data/products.json` 한 파일에서 관리합니다.

- 콘셉트: 따뜻한 스톤·크림 / 월넛 우드 / 딥차콜 포인트의 **데스크테리어 편집숍 쇼룸**
- 라이트·다크 톤 전환 (토글, `localStorage` 저장)
- 인터랙티브 히어로 쇼룸(데스크 셋업 일러스트 + 핫스팟 핀), 스크롤 진행도 바, 스태거드 등장, 3D 카드 틸트, 필터 FLIP 전환, 상세 모달
- 20개 셀렉션 · 5개 카테고리 · 3개 셋업 제안

---

## 1. 폴더 구조

```
desk-atelier/
├── index.html                  # 페이지 마크업 (상품은 여기에 없습니다)
├── assets/
│   ├── css/styles.css          # 디자인 토큰·레이아웃·모션
│   ├── js/app.js               # 데이터 로드 → 렌더 → 필터·검색·모달
│   └── img/
│       ├── hero-desk.svg       # (선택) 히어로 일러스트는 index.html에 인라인
│       └── products/*.svg      # 상품별 편집 일러스트 20점
├── data/
│   ├── products.json           # ★ 상품 데이터 원본
│   └── products.fallback.js    # file:// 대비 내장 사본 (자동 생성)
├── tools/
│   ├── make-plates.py          # 상품 일러스트(SVG) 생성기
│   ├── build-fallback.py       # products.json → products.fallback.js
│   └── qa.py                   # 로컬 서버 + Playwright 검수·스크린샷
├── preview/                    # 검수 스크린샷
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

> 상품을 수정한 뒤에는 **반드시 아래 두 명령 중 하나**를 실행해 주세요.
> ```bash
> python3 tools/build-fallback.py     # 내장 사본 갱신 (서버 없이 열 때 필요)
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
  "reasons": [
    "이 제품을 고른 이유 1",
    "이유 2",
    "이유 3"
  ],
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
  "image": "assets/img/products/21-k380.svg",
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
| `brand` | ✅ | 모달 상단 `NO.01 · BRAND` 표기 |
| `category` | ✅ | `categories[].id` 중 하나 |
| `price` | ✅ | 숫자(원). 가격 필터(2만/2~5만/5만 이상)와 셋업 합계에 쓰입니다. |
| `badge` | – | `"BEST"`, `"가성비"`, `"EDITOR'S PICK"` 등 카드 상단 배지 |
| `tagline` | ✅ | 카드에 보이는 한 줄 카피 |
| `summary` | – | 검색 대상에 포함되는 소개문(현재 카드에는 tagline 우선) |
| `reasons` | ✅ | 모달 "이 제품을 고른 이유" (2~3개 권장) |
| `checkpoints` | ✅ | 모달 "구매 전 체크포인트" (3~4개 권장) |
| `specs` | – | 모달 "한눈에 보기" 칩. 제조사 공개 정보만 적으세요. |
| `combo` | – | "함께 두면 좋은 조합"에 노출할 다른 상품 `id` 2개 |
| `image` | ✅ | `assets/img/products/…` 경로 |
| `link.partners` | – | `https://link.coupang.com/a/…` 파트너스 링크. 있으면 이 링크가 우선! |
| `link.search` | ✅ | 파트너스 링크가 없을 때 쓰는 쿠팡 검색 URL |

### 3-2. 이미지 넣기

- **권장**: `tools/make-plates.py`에 그리기를 추가해 같은 톤의 SVG 일러스트를 생성 (외부 이미지 호스트에 의존하지 않아 깨질 일이 없습니다).
- 외부 이미지를 쓸 경우 반드시 **직접 다운로드해 `assets/img/products/`에 저장**하고 상대 경로로 연결하세요. (핫링크는 깨지기 쉽고, 남의 상품 이미지를 그대로 쓰면 권리 문제가 생깁니다.)
- 비율은 **640 × 440 (약 1.45:1)** 을 권장합니다. 다른 비율이어도 `object-fit`으로 채워집니다.

### 3-3. 마무리

```bash
python3 tools/build-fallback.py   # 내장 사본 갱신
python3 tools/qa.py               # 검수 + preview/ 스크린샷 재생성 (선택)
```

### 3-4. 카테고리·셋업 추가

- 카테고리: `categories` 배열에 `{ "id", "no", "label", "en", "desc" }` 추가 → 탭과 필터가 자동 생성됩니다.
- 셋업: `bundles` 배열에 `{ "id", "no", "name", "subtitle", "items": [id…], "note" }` 추가. 합계 금액은 자동 계산됩니다.
- 히어로 핀: `assets/js/app.js`의 `PINS` 배열에서 상품 `id`와 위치(%)를 지정합니다.

## 4. 쿠팡 파트너스 링크로 교체하기

지금은 모든 상품이 **쿠팡 검색 URL**(`link.search`)로 연결됩니다.
파트너스에서 상품별 링크를 발급받으면:

1. `data/products.json`에서 해당 상품의 `"partners": null` → `"partners": "https://link.coupang.com/a/XXXXXX"` 로 교체
2. `python3 tools/build-fallback.py` 실행

`link.partners`가 있으면 모달의 **쿠팡에서 보기** 버튼이 자동으로 그 링크를 사용합니다
(`rel="nofollow sponsored noopener"`, 새 창). 링크가 없을 때만 "지금은 쿠팡 검색 결과로 연결됩니다" 안내가 표시됩니다.

> 공정위 문구는 상단 고지 바, 아틀리에 섹션, 푸터 3곳에 들어 있습니다. 문구를 바꿀 때는 `index.html`에서 일괄 검색하세요.

## 5. 배포

### GitHub Pages (이 프로젝트 기준)

```bash
git init && git add -A && git commit -m "feat: DESK ATELIER"
git branch -M main
git remote add origin https://github.com/<user>/desk-atelier.git
git push -u origin main
```

저장소 → Settings → Pages → Source: `Deploy from a branch` / `main` / `/ (root)`.
→ `https://<user>.github.io/desk-atelier/`

페이지 설정을 켠 뒤에는 아래 스크립트로 push + Pages 활성화를 한 번에 처리할 수 있습니다.
(저장소는 미리 만들어져 있어야 하며, GitHub 앱에 Pages 권한이 없으면 Settings에서 한 번만 켜 주세요.)

```bash
bash tools/publish.sh gustjr1118-ai/desk-atelier
```

### Vercel / Netlify

- **Vercel**: New Project → 저장소 선택 → Framework Preset `Other`, Build Command 비움, Output Directory `.`
- **Netlify**: Add new site → Import an existing project → Build command 비움, Publish directory `.`
- 커스텀 도메인(`shop.example.com`)을 붙이면 레퍼런스처럼 독립 주소로 운영할 수 있습니다.

## 6. 검수

```bash
python3 tools/qa.py
```

- 로컬 HTTP 서버를 임시로 띄우고 Playwright로 데스크톱(1280×800)·태블릿(768)·모바일(390×844, 320×700) 화면을 촬영합니다.
- 검사 항목: 콘솔 에러, 페이지 에러, 깨진 이미지, 가로 스크롤, 카테고리/가격/검색 필터 결과 수, 모달 열림·조합 전환·Esc 닫기·키보드 진입, 아코디언 높이, 다크 톤 토글.
- 스크린샷은 `preview/`에 저장되고, 스크립트가 끝나면 서버는 자동 종료됩니다.

## 7. 참고

- 가격은 작성 시점의 판매가를 참고한 대략값이며, 화면에도 그렇게 고지합니다. 실제 가격은 판매처·옵션·시점에 따라 달라집니다.
- 상품 이미지는 **편집용 일러스트**입니다(실제 상품과 다를 수 있음). 사이트 하단에도 같은 문구가 표시됩니다.
- 폰트는 Google Fonts(Noto Serif KR / Noto Sans KR / Cormorant Garamond / JetBrains Mono)를 쓰며, 로드되지 않아도 시스템 폰트로 정상 표시됩니다.
