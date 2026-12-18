#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""AI-DESK — 아카이브 허브 검수 스크립트

정적 서버를 띄우고 Playwright로 실제 화면을 촬영·검증합니다.
  python3 tools/qa.py

v6 = AI-DESK 리브랜딩 · AI 가이드 아카이브 2줄 선반 · 무료 PDF 6종
     (1줄: AI 툴 실전 가이드 = Meta Muse 200% · ChatGPT dot · 나노바나나3 200% / 2줄: 피클 활용 플레이북 = VOL.01~03, 가로 스크롤)
v7 = 구매 링크를 쿠팡 파트너스 단독으로 정리(네이버 링크·버튼·대체 안내 제거)

검사 항목
  · 콘솔/페이지 에러, 가로 스크롤, 깨진 이미지
  · 390×844 첫 화면: 아카이브(헤더 + 2줄 카드) 아래로 상품 1열 2장이 함께 보임
  · 2줄 구성: 1줄 2장(넘김 없음) · 2줄 3장(가로 스크롤 + '더 보기' 힌트), 데스크톱은 스크롤 없이 전부 노출
  · PDF 6종 HTTP 200 · 표지 썸네일 로드 · download 속성 · 순서(Meta Muse → ChatGPT dot → 나노바나나3 → VOL.01~03)
  · 필터 바텀시트 열기/적용/초기화, 상세 바텀시트, 카드 구매 버튼 새 탭
  · 1280×800 / 768 / 320 레이아웃과 스크린샷
"""
import http.server
import json
import os
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREVIEW = os.path.join(ROOT, "preview")
SHOTS = {
    "390": "ai-desk-mobile-first.png",
    "1280": "ai-desk-desktop.png",
    "768": "ai-desk-tablet.png",
    "320": "ai-desk-mobile-320.png",
}


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def log_message(self, *a):
        pass


def serve():
    httpd = socketserver.TCPServer(("127.0.0.1", 0), Handler)
    httpd.allow_reuse_address = True
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, port


LAYOUT_JS = """() => {
  const de = document.documentElement;
  const vh = innerHeight;
  const cards = [...document.querySelectorAll('.card')].map(c => {
    const r = c.getBoundingClientRect();
    return {top: Math.round(r.top), bottom: Math.round(r.bottom)};
  });
  const pick = s => document.querySelector(s);
  return {
    scrollW: de.scrollWidth, clientW: de.clientWidth,
    vh,
    topbarH: Math.round(pick('.topbar').getBoundingClientRect().height),
    dockH: Math.round(pick('.archive').getBoundingClientRect().height),
    archiveTop: Math.round(pick('.archive').getBoundingClientRect().top),
    archiveHeadH: Math.round(pick('.archive__head').getBoundingClientRect().height),
    gridTop: Math.round(pick('.grid').getBoundingClientRect().top),
    h1: (pick('h1') || {}).textContent ? pick('h1').textContent.trim() : '',
    brand: pick('.brand__name').textContent.trim(),
    title: document.title,
    bodyHasOldBrand: document.body.innerText.includes('DESK ATELIER'),
    firstRow: [...document.querySelectorAll('.card')].slice(0, 2).map(c => {
      const r = c.getBoundingClientRect();
      const media = c.querySelector('.card__media').getBoundingClientRect();
      const name = c.querySelector('.card__name').getBoundingClientRect();
      return {
        top: Math.round(r.top), mediaBottom: Math.round(media.bottom),
        nameBottom: Math.round(name.bottom), inView: media.top < vh,
        mediaInView: media.bottom <= vh, nameInView: name.bottom <= vh
      };
    }),
    columns: getComputedStyle(pick('.grid')).gridTemplateColumns.split(' ').length,
    pdfCards: document.querySelectorAll('.pdfcard').length,
    pdfSingle: pick('#pdf').classList.contains('is-single'),
    pdfRows: [...document.querySelectorAll('.pdfrow')].map(row => {
      const rail = row.querySelector('.pdfrail');
      const more = row.querySelector('.pdfrow__more');
      const label = row.querySelector('.pdfrow__label');
      const card = rail.querySelector('.pdfcard');
      return {
        group: row.getAttribute('data-group'),
        label: label ? label.textContent.trim() : '',
        n: rail.querySelectorAll('.pdfcard').length,
        more: more ? !more.hidden : false,
        overflow: rail.scrollWidth > rail.clientWidth + 1,
        cardH: card ? Math.round(card.getBoundingClientRect().height) : 0
      };
    }),
    cardCount: cards.length,
    fullyVisible: cards.filter(c => c.top < vh && c.bottom <= vh).length,
    touched: cards.filter(c => c.top < vh).length,
    categoryChips: document.querySelectorAll('.cat').length,
    filterBtnVisible: pick('.filter-btn') ? getComputedStyle(pick('.filter-btn')).display !== 'none' : false,
    // 구매 링크는 쿠팡 단독이어야 합니다.
    naverLinks: [...document.querySelectorAll('a[href]')].filter(a => (a.getAttribute('href') || '').toLowerCase().includes('naver')).length,
    naverText: /네이버/.test(document.body.innerText),
    naverNodes: document.querySelectorAll('#modalNaver, #modalAlt, .card__nv').length,
    buyPerCard: [...document.querySelectorAll('.card')].map(c => c.querySelectorAll('.card__buy a').length),
    buyHrefs: [...document.querySelectorAll('.card__buy a')].map(a => a.getAttribute('href') || ''),
  };
}"""

BROKEN_JS = """() => Array.from(document.images)
  .filter(i => {
    const src = i.getAttribute('src');
    if (!src) return false;
    if (i.src === location.href) return false;
    if (!i.offsetWidth && !i.offsetHeight) return false;
    if (i.dataset.fallback === '1') return false;
    return i.complete && i.naturalWidth === 0;
  })
  .map(i => i.currentSrc || i.src)"""

TOUCH_JS = """() => {
  const sel = ['.cat', '.filter-btn', '.chip', '.pdfcard__dl', '.card__buy a', '.modal__close'];
  const out = [];
  sel.forEach(s => {
    document.querySelectorAll(s).forEach(el => {
      if (el.offsetParent === null) return;
      const r = el.getBoundingClientRect();
      if (r.height < 24) out.push({sel: s, h: Math.round(r.height), w: Math.round(r.width)});
    });
  });
  return out;
}"""


VISIT_GLOB = "https://abacus.jasoncameron.dev/**"


def stub_visits(pg, calls, total=1234, today=56, status=200):
    """QA 중에는 실제 방문자 카운터를 건들지 않도록 응답을 가로챕니다."""

    def handler(route):
        u = route.request.url
        calls.append("hit" if "/hit/" in u else "get")
        if status != 200:
            route.fulfill(status=status, content_type="application/json", body='{"error":"qa"}')
            return
        value = total if u.rstrip("/").endswith("/visits") else today
        route.fulfill(status=200, content_type="application/json", body=json.dumps({"value": value}))

    pg.route(VISIT_GLOB, handler)


VISIT_JS = """() => {
  const box = document.querySelector('#footerStats');
  const t = s => { const el = document.querySelector(s); return el ? el.textContent.trim() : null; };
  const tw = document.querySelector('#visitTodayWrap');
  return {
    hidden: !box || box.hidden,
    total: t('#visitTotal'),
    today: t('#visitToday'),
    todayHidden: tw ? tw.hidden : null,
    text: box ? box.textContent.replace(/\\s+/g, ' ').trim() : '',
    height: box ? Math.round(box.getBoundingClientRect().height) : 0
  };
}"""


def check(pg, viewport, name, shot, url, ctx):
    errs, cons = [], []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: cons.append((m.type, m.text)))
    calls = []
    stub_visits(pg, calls)
    pg.goto(url, wait_until="networkidle")
    pg.wait_for_timeout(700)

    info = pg.evaluate(LAYOUT_JS)
    info["brokenImages"] = pg.evaluate(BROKEN_JS)
    info["consoleErrors"] = [c for c in cons if c[0] == "error"]
    info["pageErrors"] = errs
    info["touchSmall"] = pg.evaluate(TOUCH_JS)
    info["visitCalls"] = calls[:]
    info["visitors"] = pg.evaluate(VISIT_JS)
    info["pdfs"] = pg.evaluate(
        """() => [...document.querySelectorAll('.pdfcard')].map(c => ({
            vol: c.querySelector('.pdfcard__vol').textContent.trim(),
            title: c.querySelector('.pdfcard__title').textContent.trim(),
            thumb: c.querySelector('.pdfcard__thumb img').getAttribute('src'),
            thumbW: c.querySelector('.pdfcard__thumb img').naturalWidth,
            href: c.querySelector('.pdfcard__dl').getAttribute('href'),
            download: c.querySelector('.pdfcard__dl').getAttribute('download'),
            previewTarget: c.querySelector('.pdfcard__preview').getAttribute('target'),
            height: Math.round(c.getBoundingClientRect().height)
        }))"""
    )
    info["pdfStatus"] = {}
    for p in info["pdfs"]:
        r = ctx.request.get(url.replace("/index.html", "") + "/" + p["href"])
        info["pdfStatus"][p["href"]] = {
            "status": r.status,
            "type": r.headers.get("content-type"),
            "bytes": int(r.headers.get("content-length") or 0),
        }
    pg.screenshot(path=os.path.join(PREVIEW, shot))
    return info


def main():
    os.makedirs(PREVIEW, exist_ok=True)
    httpd, port = serve()
    base = f"http://127.0.0.1:{port}"
    report, fails = {}, []

    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox"])

        for width, height, label, mobile in [
            (390, 844, "390", True),
            (1280, 800, "1280", False),
            (768, 1024, "768", False),
            (320, 700, "320", True),
        ]:
            ctx = browser.new_context(
                viewport={"width": width, "height": height},
                device_scale_factor=2 if width <= 390 else 1,
                is_mobile=mobile,
                has_touch=mobile,
                accept_downloads=True,
            )
            pg = ctx.new_page()
            info = check(pg, width, label, SHOTS[label], f"{base}/index.html", ctx)
            report[label] = info

            if info["bodyHasOldBrand"]:
                fails.append(f"{label}: 본문에 옛 브랜드 'DESK ATELIER' 잔존")
            if info["brand"] != "AI-DESK" or "AI-DESK" not in info["title"]:
                fails.append(f"{label}: 브랜드/타이틀 {info['brand']!r} {info['title']!r}")
            if info["consoleErrors"] or info["pageErrors"]:
                fails.append(f"{label}: console/page error {info['consoleErrors']} {info['pageErrors']}")
            if info["scrollW"] > info["clientW"]:
                fails.append(f"{label}: 가로 스크롤 {info['scrollW']}>{info['clientW']}")
            if info["brokenImages"]:
                fails.append(f"{label}: 깨진 이미지 {info['brokenImages']}")
            if info["naverLinks"] or info["naverNodes"]:
                fails.append(f"{label}: 네이버 링크/요소 잔존 links={info['naverLinks']} nodes={info['naverNodes']}")
            if info["naverText"]:
                fails.append(f"{label}: 화면 문구에 '네이버' 잔존")
            if info["buyPerCard"] != [1] * len(info["buyPerCard"]) or len(info["buyPerCard"]) != 30:
                fails.append(f"{label}: 카드 구매 버튼 구성 {info['buyPerCard']}")
            bad_hrefs = [h for h in info["buyHrefs"] if not h.startswith("https://link.coupang.com/")]
            if bad_hrefs:
                fails.append(f"{label}: 쿠팡 파트너스가 아닌 카드 링크 {bad_hrefs}")
            if info["pdfCards"] != 6:
                fails.append(f"{label}: PDF 카드 {info['pdfCards']}장 (6장이어야 함)")
            if info["pdfSingle"]:
                fails.append(f"{label}: PDF 선반이 is-single 상태")
            titles = [p["title"] for p in info["pdfs"]]
            want_order = ["Meta Muse", "ChatGPT", "나노바나나3", "캐릭터·화풍", "모션 카드뉴스", "바이브 코딩"]
            if [w in t for w, t in zip(want_order, titles)] != [True] * 6:
                fails.append(f"{label}: PDF 순서/제목 {titles}")
            rows = info["pdfRows"]
            if [r["n"] for r in rows] != [3, 3]:
                fails.append(f"{label}: 2줄 구성 {[(r['label'], r['n']) for r in rows]}")
            if [r["label"] for r in rows] != ["AI 툴 실전 가이드", "피클 활용 플레이북"]:
                fails.append(f"{label}: 줄 라벨 {[r['label'] for r in rows]}")
            if width >= 761:
                if any(r["overflow"] for r in rows) or any(r["more"] for r in rows):
                    fails.append(f"{label}: 데스크톱인데 PDF 레일이 스크롤/힌트 {rows}")
            else:
                if not rows[0]["overflow"] or not rows[0]["more"]:
                    fails.append(f"{label}: 1줄(3장) 가로 스크롤·힌트 없음 {rows[0]}")
                if not rows[1]["overflow"] or not rows[1]["more"]:
                    fails.append(f"{label}: 2줄(3장) 가로 스크롤·힌트 없음 {rows[1]}")
            for href, st in info["pdfStatus"].items():
                if st["status"] != 200 or st["type"] != "application/pdf":
                    fails.append(f"{label}: PDF 응답 {href} {st}")
            for pc in info["pdfs"]:
                if pc["thumbW"] == 0:
                    fails.append(f"{label}: 썸네일 미로드 {pc['thumb']}")
                if not pc["download"]:
                    fails.append(f"{label}: download 속성 없음 {pc['href']}")
                if pc["previewTarget"] != "_blank":
                    fails.append(f"{label}: 미리보기 새 탭 아님 {pc['href']}")
            if width == 390:
                if not (1 <= info["fullyVisible"] <= 4):
                    fails.append(f"390: 첫 화면 카드 {info['fullyVisible']}장")
                if not (50 <= info["topbarH"] <= 54):
                    fails.append(f"390: 상단바 높이 {info['topbarH']}")
                if not (70 <= info["pdfs"][0]["height"] <= 90):
                    fails.append(f"390: PDF 카드 높이 {info['pdfs'][0]['height']}")
                # 핵심 조건: 아카이브 아래로 상품 1열 2장의 이미지·제목이 첫 화면에 보여야 함
                if len(info["firstRow"]) < 2 or not all(r["mediaInView"] and r["nameInView"] for r in info["firstRow"]):
                    fails.append(f"390: 첫 화면에 상품 1열 2장(이미지+제목) 미노출 {info['firstRow']}")
                if info["gridTop"] > 535:
                    fails.append(f"390: 그리드 시작 {info['gridTop']}px (아카이브가 너무 큼)")

            # 푸터 방문자 카운터
            vis = info["visitors"]
            if vis["hidden"]:
                fails.append(f"{label}: 방문자 카운터 숨김")
            if vis["total"] != "1,234":
                fails.append(f"{label}: 누적 카운터 {vis['total']!r}")
            if vis["today"] != "56":
                fails.append(f"{label}: 오늘 카운터 {vis['today']!r}")
            if "undefined" in vis["text"] or "NaN" in vis["text"] or "null" in vis["text"]:
                fails.append(f"{label}: 카운터 문자 이상 {vis['text']!r}")
            if vis["height"] < 30:
                fails.append(f"{label}: 카운터 영역 높이 {vis['height']}")

            # 상호작용 (모바일)
            if width == 390:
                pg.locator(".pdfcard__dl").first.click()
                # 다운로드는 accept_downloads 컨텍스트에서 자동 처리
                pg.wait_for_timeout(400)

                rail_before = pg.evaluate("document.querySelectorAll('.pdfrail')[1].scrollLeft")
                pg.locator(".pdfrow").nth(1).locator(".pdfrow__more").click()
                pg.wait_for_timeout(700)
                rail_after = pg.evaluate("document.querySelectorAll('.pdfrail')[1].scrollLeft")
                report["railScroll"] = [rail_before, rail_after]
                if rail_after <= rail_before:
                    fails.append(f"390: '더 보기' 클릭해도 2줄이 안 넘어감 {rail_before}->{rail_after}")

                pg.click("#filterOpen")
                pg.wait_for_timeout(450)
                if not pg.evaluate("document.querySelector('#filterSheet').classList.contains('is-open')"):
                    fails.append("390: 필터 시트 안 열림")
                pg.click("#priceChips [data-price='low']")
                pg.wait_for_timeout(300)
                low = pg.evaluate("document.querySelectorAll('.card:not(.is-filtered)').length")
                if low >= 20:
                    fails.append("390: 가격 필터 미적용")
                pg.screenshot(path=os.path.join(PREVIEW, "ai-desk-mobile-filter.png"))
                pg.click("#filterApply")
                pg.wait_for_timeout(350)
                pg.click("#resetFilters")
                pg.wait_for_timeout(250)

                pg.click(".card__media")
                pg.wait_for_timeout(550)
                modal = pg.evaluate(
                    """() => {
                        const buy = document.querySelector('#modalBuy');
                        const foot = document.querySelector('.modal__foot');
                        const fine = document.querySelector('.modal__fine');
                        const b = buy.getBoundingClientRect();
                        const f = foot.getBoundingClientRect();
                        return {
                            open: !document.querySelector('#modal').hidden,
                            title: document.querySelector('#modalTitle').textContent,
                            buy: buy.getAttribute('href'),
                            buyText: buy.textContent.replace(/\\s+/g, ' ').trim(),
                            buyW: Math.round(b.width), footW: Math.round(f.width),
                            naverButton: !!document.querySelector('#modalNaver'),
                            altBox: !!document.querySelector('#modalAlt'),
                            fine: fine ? fine.textContent.trim() : '',
                        };
                    }"""
                )
                report["modal"] = modal
                if not modal["open"] or not (modal["buy"] or "").startswith("https://link.coupang.com/"):
                    fails.append(f"390: 상세 시트/쿠팡 버튼 {modal}")
                if modal["naverButton"] or modal["altBox"]:
                    fails.append(f"390: 상세 시트에 네이버 버튼/대체 안내 잔존 {modal}")
                if "네이버" in modal["fine"]:
                    fails.append(f"390: 상세 하단 문구에 네이버 언급 {modal['fine']!r}")
                if "쿠팡" not in modal["buyText"]:
                    fails.append(f"390: 구매 버튼 라벨 {modal['buyText']!r}")
                if modal["buyW"] < modal["footW"] * 0.85:
                    fails.append(f"390: 구매 버튼이 폭을 채우지 못함 {modal['buyW']}/{modal['footW']}")
                pg.screenshot(path=os.path.join(PREVIEW, "ai-desk-mobile-detail.png"))
                pg.keyboard.press("Escape")
                pg.wait_for_timeout(500)

                with ctx.expect_page() as newp:
                    pg.click(".card__buy .card__cp")
                report["cardBuyOpensNewTab"] = newp.value.url.startswith("https://www.coupang.com")
                newp.value.close()
                if not report["cardBuyOpensNewTab"]:
                    fails.append("390: 카드 쿠팡 버튼 새 탭 아님")

            ctx.close()

        # ── OG·메타 태그 (AI-DESK B안) ────────────────────────────────
        ctx = browser.new_context(viewport={"width": 1280, "height": 800})
        pg = ctx.new_page()
        pg.goto(f"{base}/index.html", wait_until="domcontentloaded")
        meta = pg.evaluate(
            """() => {
              const m = (sel, attr='content') => { const el = document.querySelector(sel); return el ? el.getAttribute(attr) : null; };
              return {
                title: document.title,
                desc: m('meta[name="description"]'),
                canonical: m('link[rel="canonical"]', 'href'),
                ogTitle: m('meta[property="og:title"]'),
                ogDesc: m('meta[property="og:description"]'),
                ogUrl: m('meta[property="og:url"]'),
                ogImage: m('meta[property="og:image"]'),
                ogType: m('meta[property="og:type"]'),
                twitterCard: m('meta[name="twitter:card"]'),
                twitterImage: m('meta[name="twitter:image"]'),
                favicon: m('link[rel="icon"]', 'href'),
              };
            }"""
        )
        report["meta"] = meta
        want_title = "AI-DESK — AI 가이드 아카이브 · 실전 활용 노트"
        want_desc = "직접 써본 AI 기능 요약, 복붙 프롬프트, 작업실 세팅까지 한 곳에 모아둔 무료 자료실."
        if meta["title"] != want_title:
            fails.append(f"title 불일치 {meta['title']!r}")
        if meta["desc"] != want_desc:
            fails.append(f"description 불일치 {meta['desc']!r}")
        for key in ("ogTitle", "ogDesc"):
            if meta[key] != (want_title if key == "ogTitle" else want_desc):
                fails.append(f"{key} 불일치 {meta[key]!r}")
        if meta["ogUrl"] != "https://desk-atelier.pages.dev/":
            fails.append(f"og:url {meta['ogUrl']!r}")
        if meta["canonical"] != "https://desk-atelier.pages.dev/":
            fails.append(f"canonical {meta['canonical']!r}")
        if meta["twitterCard"] != "summary_large_image":
            fails.append(f"twitter:card {meta['twitterCard']!r}")
        og_path = (meta["ogImage"] or "").replace("https://desk-atelier.pages.dev/", "")
        if not og_path.startswith("assets/thumbs/"):
            fails.append(f"og:image 경로 {meta['ogImage']!r}")
        else:
            r = ctx.request.get(f"{base}/{og_path}")
            st = {"status": r.status, "type": r.headers.get("content-type"), "bytes": int(r.headers.get("content-length") or 0)}
            report["ogImage"] = st
            if st["status"] != 200 or st["type"] != "image/png" or st["bytes"] < 20000:
                fails.append(f"og:image 파일 {og_path} {st}")
        if meta["twitterImage"] != meta["ogImage"]:
            fails.append(f"twitter:image {meta['twitterImage']!r}")

        # ── 방문자 카운터: 같은 탭 새로고침 시 중복 +1 없음(/get만) ─────────
        ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = ctx.new_page()
        calls = []
        stub_visits(pg, calls)
        pg.goto(f"{base}/index.html", wait_until="networkidle")
        pg.wait_for_timeout(700)
        first = calls[:]
        pg.reload(wait_until="networkidle")
        pg.wait_for_timeout(700)
        second = calls[len(first):]
        report["visitFirstLoad"] = first
        report["visitReload"] = second
        if sorted(first) != ["hit", "hit"]:
            fails.append(f"카운터 첫 진입 호출 {first}")
        if "hit" in second:
            fails.append(f"새로고침에도 /hit 호출(중복 증가) {second}")
        if sorted(second) != ["get", "get"]:
            fails.append(f"새로고침 호출 {second}")
        report["visitAfterReload"] = pg.evaluate(VISIT_JS)

        # 푸터 스크린샷 (모바일)
        pg.evaluate("document.querySelector('.footer').scrollIntoView({block:'end'})")
        pg.wait_for_timeout(500)
        pg.locator("#footerStats").screenshot(path=os.path.join(PREVIEW, "ai-desk-counter-mobile.png"))
        pg.locator(".footer").screenshot(path=os.path.join(PREVIEW, "ai-desk-mobile-footer.png"))
        ctx.close()

        # ── API 실패 시: 오류 없이 조용히 숨기기 ─────────────────
        ctx = browser.new_context(viewport={"width": 1280, "height": 800})
        pg = ctx.new_page()
        cons, errs = [], []
        pg.on("console", lambda m: cons.append((m.type, m.text)))
        pg.on("pageerror", lambda e: errs.append(str(e)))
        stub_visits(pg, [], status=503)
        pg.goto(f"{base}/index.html", wait_until="networkidle")
        pg.wait_for_timeout(900)
        bad = pg.evaluate(VISIT_JS)
        report["visitOnFailure"] = bad
        if not bad["hidden"]:
            fails.append(f"API 실패해도 카운터 노출 {bad}")
        if errs or [c for c in cons if c[0] == "error" and "Failed to load resource" not in c[1]]:
            fails.append(
                f"API 실패 시 콘솔/페이지 에러 {errs} "
                f"{[c for c in cons if c[0] == 'error' and 'Failed to load resource' not in c[1]]}"
            )
        ctx.close()

        # 데스크톱 푸터 카운터 스크린샷
        ctx = browser.new_context(viewport={"width": 1280, "height": 800})
        pg = ctx.new_page()
        stub_visits(pg, [])
        pg.goto(f"{base}/index.html", wait_until="networkidle")
        pg.wait_for_timeout(800)
        pg.evaluate("document.querySelector('.footer').scrollIntoView({block:'end'})")
        pg.wait_for_timeout(500)
        pg.locator("#visitTotal").scroll_into_view_if_needed()
        pg.locator("#footerStats").screenshot(path=os.path.join(PREVIEW, "ai-desk-counter-desktop.png"))
        pg.locator(".footer").screenshot(path=os.path.join(PREVIEW, "ai-desk-desktop-footer.png"))
        ctx.close()

        browser.close()

    httpd.shutdown()

    print(json.dumps({"checks": report, "failures": fails}, ensure_ascii=False, indent=1))
    if fails:
        print(f"\n❌ {len(fails)}건 실패")
        sys.exit(1)
    print("\n✅ 검수 통과")


if __name__ == "__main__":
    main()
