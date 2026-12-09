#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DESK ATELIER — v3 슬림 허브 검수 스크립트

정적 서버를 띄우고 Playwright로 실제 화면을 촬영·검증합니다.
  python3 tools/qa.py

검사 항목
  · 콘솔/페이지 에러, 가로 스크롤, 깨진 이미지
  · 390×844 첫 화면: PDF 도크 3장 + 카드 2~4장 완전 노출
  · PDF 3종 HTTP 200 · 표지 썸네일 로드 · download 속성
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
    "390": "v3-mobile-first.png",
    "1280": "v3-desktop.png",
    "768": "v3-tablet.png",
    "320": "v3-mobile-320.png",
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
    dockH: Math.round(pick('.pdfdock').getBoundingClientRect().height),
    gridTop: Math.round(pick('.grid').getBoundingClientRect().top),
    columns: getComputedStyle(pick('.grid')).gridTemplateColumns.split(' ').length,
    pdfCards: document.querySelectorAll('.pdfcard').length,
    pdfRailScroll: pick('.pdfrail').scrollWidth > pick('.pdfrail').clientWidth,
    cardCount: cards.length,
    fullyVisible: cards.filter(c => c.top < vh && c.bottom <= vh).length,
    touched: cards.filter(c => c.top < vh).length,
    categoryChips: document.querySelectorAll('.cat').length,
    filterBtnVisible: pick('.filter-btn') ? getComputedStyle(pick('.filter-btn')).display !== 'none' : false,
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


def check(pg, viewport, name, shot, url, ctx):
    errs, cons = [], []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: cons.append((m.type, m.text)))
    pg.goto(url, wait_until="networkidle")
    pg.wait_for_timeout(700)

    info = pg.evaluate(LAYOUT_JS)
    info["brokenImages"] = pg.evaluate(BROKEN_JS)
    info["consoleErrors"] = [c for c in cons if c[0] == "error"]
    info["pageErrors"] = errs
    info["touchSmall"] = pg.evaluate(TOUCH_JS)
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

            if info["consoleErrors"] or info["pageErrors"]:
                fails.append(f"{label}: console/page error {info['consoleErrors']} {info['pageErrors']}")
            if info["scrollW"] > info["clientW"]:
                fails.append(f"{label}: 가로 스크롤 {info['scrollW']}>{info['clientW']}")
            if info["brokenImages"]:
                fails.append(f"{label}: 깨진 이미지 {info['brokenImages']}")
            if info["pdfCards"] != 3:
                fails.append(f"{label}: PDF 카드 {info['pdfCards']}장")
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
                if not (2 <= info["fullyVisible"] <= 4):
                    fails.append(f"390: 첫 화면 카드 {info['fullyVisible']}장")
                if not (50 <= info["topbarH"] <= 54):
                    fails.append(f"390: 상단바 높이 {info['topbarH']}")
                if not (88 <= info["pdfs"][0]["height"] <= 96):
                    fails.append(f"390: PDF 카드 높이 {info['pdfs'][0]['height']}")

            # 상호작용 (모바일)
            if width == 390:
                pg.click(".pdfcard__dl")
                # 다운로드는 accept_downloads 컨텍스트에서 자동 처리
                pg.wait_for_timeout(400)

                pg.click("#filterOpen")
                pg.wait_for_timeout(450)
                if not pg.evaluate("document.querySelector('#filterSheet').classList.contains('is-open')"):
                    fails.append("390: 필터 시트 안 열림")
                pg.click("#priceChips [data-price='low']")
                pg.wait_for_timeout(300)
                low = pg.evaluate("document.querySelectorAll('.card:not(.is-filtered)').length")
                if low >= 20:
                    fails.append("390: 가격 필터 미적용")
                pg.screenshot(path=os.path.join(PREVIEW, "v3-mobile-filter.png"))
                pg.click("#filterApply")
                pg.wait_for_timeout(350)
                pg.click("#resetFilters")
                pg.wait_for_timeout(250)

                pg.click(".card__media")
                pg.wait_for_timeout(550)
                modal = pg.evaluate(
                    """() => ({
                        open: !document.querySelector('#modal').hidden,
                        title: document.querySelector('#modalTitle').textContent,
                        buy: document.querySelector('#modalBuy').getAttribute('href'),
                        naver: document.querySelector('#modalNaver').getAttribute('href'),
                        naverHidden: document.querySelector('#modalNaver').hidden,
                    })"""
                )
                report["modal"] = modal
                if not modal["open"] or not modal["buy"] or not modal["naver"]:
                    fails.append(f"390: 상세 시트/듀얼 버튼 {modal}")
                pg.screenshot(path=os.path.join(PREVIEW, "v3-mobile-detail.png"))
                pg.keyboard.press("Escape")
                pg.wait_for_timeout(500)

                with ctx.expect_page() as newp:
                    pg.click(".card__buy .card__cp")
                report["cardBuyOpensNewTab"] = newp.value.url.startswith("https://www.coupang.com")
                newp.value.close()
                if not report["cardBuyOpensNewTab"]:
                    fails.append("390: 카드 쿠팡 버튼 새 탭 아님")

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
