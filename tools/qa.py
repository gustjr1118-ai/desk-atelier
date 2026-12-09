#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DESK ATELIER — 검수 스크립트

정적 서버를 띄우고 Playwright로 실제 화면을 촬영·검증합니다.
  python3 tools/qa.py            # 서버 자동 기동/종료
"""
import http.server
import json
import os
import socketserver
import subprocess
import sys
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREVIEW = os.path.join(ROOT, "preview")


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def log_message(self, *a):
        pass


def serve():
    httpd = socketserver.TCPServer(("127.0.0.1", 0), Handler)
    httpd.allow_reuse_address = True
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    time.sleep(0.3)
    return httpd, port


SETTLE_JS = """() => {
  document.querySelectorAll('[data-reveal]').forEach(el => el.classList.add('is-in'));
}"""

BROKEN_JS = """() => Array.from(document.images)
  .filter(i => {
    const src = i.getAttribute('src');
    if (!src) return false;
    if (i.src === location.href) return false;
    if (!i.offsetWidth && !i.offsetHeight) return false; // 화면에 그려지지 않는 이미지(모바일 숨김 카드 등)
    return !i.complete || i.naturalWidth === 0;
  })
  .map(i => i.currentSrc || i.src)"""


def settle(pg, wait=700):
    pg.evaluate(SETTLE_JS)
    pg.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    pg.wait_for_timeout(500)
    pg.evaluate("window.scrollTo(0, 0)")
    pg.wait_for_timeout(wait)


def main():
    os.makedirs(PREVIEW, exist_ok=True)
    httpd, port = serve()
    base = f"http://127.0.0.1:{port}/"
    print("serving", base)

    from playwright.sync_api import sync_playwright

    report = {"console": [], "pageerrors": [], "requests_failed": [], "checks": {}}

    with sync_playwright() as p:
        browser = p.chromium.launch()

        def new_page(width, height, dsf=1, mobile=False):
            ctx = browser.new_context(
                viewport={"width": width, "height": height},
                device_scale_factor=dsf,
                is_mobile=mobile,
                has_touch=mobile,
                locale="ko-KR",
            )
            pg = ctx.new_page()
            pg.on("console", lambda m: report["console"].append({"type": m.type, "text": m.text})
                  if m.type in ("error", "warning") else None)
            pg.on("pageerror", lambda e: report["pageerrors"].append(str(e)))
            pg.on("requestfailed", lambda r: report["requests_failed"].append(
                {"url": r.url, "error": r.failure})) 
            return ctx, pg

        # ---------------- desktop ----------------
        ctx, pg = new_page(1280, 800)
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_timeout(1400)

        report["checks"]["cards"] = pg.eval_on_selector_all(".card", "els => els.length")
        report["checks"]["visibleCards"] = pg.eval_on_selector_all(
            ".card:not(.is-filtered)", "els => els.length")
        report["checks"]["pins"] = pg.eval_on_selector_all(".pin", "els => els.length")
        report["checks"]["setups"] = pg.eval_on_selector_all(".setup", "els => els.length")
        report["checks"]["accordion"] = pg.eval_on_selector_all(".acc", "els => els.length")

        # broken images
        settle(pg)
        report["checks"]["brokenImages"] = pg.evaluate(BROKEN_JS)
        report["checks"]["countVsCard"] = pg.evaluate(
            """() => {
                const c = document.querySelector('#resultCount').getBoundingClientRect();
                const card = document.querySelector('.card:not(.is-filtered)').getBoundingClientRect();
                return {countBottom: Math.round(c.bottom), cardTop: Math.round(card.top),
                        overlap: c.bottom > card.top + 2};
            }"""
        )
        report["checks"]["noHScroll"] = pg.evaluate(
            "() => document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1")
        report["checks"]["scrollW"] = pg.evaluate(
            "() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]")

        pg.screenshot(path=os.path.join(PREVIEW, "desktop-01-hero.png"))

        # hero hover pin preview
        pg.hover(".pin[data-open='xiaomi-mijia-1s']")
        pg.wait_for_timeout(600)
        pg.screenshot(path=os.path.join(PREVIEW, "desktop-02-hero-pin.png"))

        # full page
        pg.mouse.move(5, 5)
        pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(PREVIEW, "desktop-03-full.png"), full_page=True)

        # scroll mid for reveal states
        pg.evaluate("window.scrollTo({top: document.querySelector('#collection').offsetTop - 40})")
        pg.wait_for_timeout(900)
        pg.screenshot(path=os.path.join(PREVIEW, "desktop-04-collection.png"))

        # filter: 카테고리 충전/허브/선정리
        pg.click(".cat[data-cat='power']")
        pg.wait_for_timeout(900)
        report["checks"]["filterPowerVisible"] = pg.eval_on_selector_all(
            ".card:not(.is-filtered)", "els => els.length")
        pg.screenshot(path=os.path.join(PREVIEW, "desktop-05-filter-power.png"))

        # price chip + search combined
        pg.click(".chip[data-price='mid']")
        pg.wait_for_timeout(500)
        pg.fill("#searchInput", "충전")
        pg.wait_for_timeout(600)
        report["checks"]["filterSearchVisible"] = pg.eval_on_selector_all(
            ".card:not(.is-filtered)", "els => els.length")
        report["checks"]["resultCount"] = pg.inner_text("#resultCount")
        pg.screenshot(path=os.path.join(PREVIEW, "desktop-06-filter-search.png"))

        # reset
        pg.click("#resetFilters")
        pg.wait_for_timeout(700)
        report["checks"]["afterReset"] = pg.eval_on_selector_all(
            ".card:not(.is-filtered)", "els => els.length")

        # modal from card
        pg.click(".card[data-id='xiaomi-mijia-1s']")
        pg.wait_for_timeout(900)
        report["checks"]["modalOpen"] = pg.eval_on_selector("#modal", "el => !el.hidden && el.classList.contains('is-open')")
        report["checks"]["modalTitle"] = pg.inner_text("#modalTitle")
        report["checks"]["modalBuyHref"] = pg.get_attribute("#modalBuy", "href")
        report["checks"]["modalBodyNoHScroll"] = pg.evaluate(
            "() => { const s = document.querySelector('.modal__scroll'); return s.scrollWidth <= s.clientWidth + 1; }")
        pg.screenshot(path=os.path.join(PREVIEW, "desktop-07-modal.png"))

        # modal scrolled to checkpoints + combo
        pg.evaluate("document.querySelector('.modal__scroll').scrollTop = 520")
        pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(PREVIEW, "desktop-08-modal-body.png"))

        # combo switch
        pg.click("#modalCombo .combo__item")
        pg.wait_for_timeout(700)
        report["checks"]["modalTitleAfterCombo"] = pg.inner_text("#modalTitle")
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(600)
        report["checks"]["modalClosed"] = pg.eval_on_selector("#modal", "el => el.hidden")

        # keyboard: focus a card and press Enter
        pg.focus(".card[data-id='manrep-3in1']")
        pg.keyboard.press("Enter")
        pg.wait_for_timeout(700)
        report["checks"]["keyboardOpen"] = pg.inner_text("#modalTitle")
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(500)

        # guide accordion
        pg.evaluate("window.scrollTo({top: document.querySelector('#guide').offsetTop - 60})")
        pg.wait_for_timeout(800)
        pg.click(".acc__btn >> nth=1")
        pg.wait_for_timeout(800)
        report["checks"]["accOpenHeight"] = pg.eval_on_selector(
            ".acc:nth-child(2) .acc__panel", "el => el.style.height")
        pg.screenshot(path=os.path.join(PREVIEW, "desktop-09-guide.png"))

        # setups section
        pg.evaluate("window.scrollTo({top: document.querySelector('#setup').offsetTop - 40})")
        pg.wait_for_timeout(900)
        pg.screenshot(path=os.path.join(PREVIEW, "desktop-10-setups.png"))

        # dark mode
        pg.evaluate("window.scrollTo({top:0})")
        pg.wait_for_timeout(400)
        pg.click("#themeToggle")
        pg.wait_for_timeout(900)
        report["checks"]["theme"] = pg.evaluate("document.documentElement.dataset.theme")
        pg.screenshot(path=os.path.join(PREVIEW, "desktop-11-dark-hero.png"))
        pg.evaluate("window.scrollTo({top: document.querySelector('#collection').offsetTop - 40})")
        pg.wait_for_timeout(800)
        pg.screenshot(path=os.path.join(PREVIEW, "desktop-12-dark-collection.png"))
        pg.click("#themeToggle")
        pg.wait_for_timeout(600)
        ctx.close()

        # ---------------- mobile ----------------
        ctx, pg = new_page(390, 844, dsf=2, mobile=True)
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_timeout(1200)
        report["checks"]["m_noHScroll"] = pg.evaluate(
            "() => document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1")
        report["checks"]["m_scrollW"] = pg.evaluate(
            "() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]")
        settle(pg)
        report["checks"]["m_brokenImages"] = pg.evaluate(BROKEN_JS)
        pg.screenshot(path=os.path.join(PREVIEW, "mobile-01-hero.png"))

        pg.evaluate("window.scrollTo({top: document.querySelector('#collection').offsetTop - 20})")
        pg.wait_for_timeout(900)
        pg.screenshot(path=os.path.join(PREVIEW, "mobile-03-collection.png"))

        pg.click(".cat[data-cat='storage']")
        pg.wait_for_timeout(800)
        pg.screenshot(path=os.path.join(PREVIEW, "mobile-04-filter.png"))

        pg.click(".card[data-id='clamp-pegboard']")
        pg.wait_for_timeout(900)
        report["checks"]["m_modalOpen"] = pg.eval_on_selector("#modal", "el => el.classList.contains('is-open')")
        pg.screenshot(path=os.path.join(PREVIEW, "mobile-05-modal.png"))
        pg.evaluate("document.querySelector('.modal__scroll').scrollTop = 460")
        pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(PREVIEW, "mobile-06-modal-body.png"))
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(500)

        # mobile menu
        pg.evaluate("window.scrollTo({top:0})")
        pg.wait_for_timeout(300)
        pg.click("#menuBtn")
        pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(PREVIEW, "mobile-07-menu.png"))
        pg.click("#menuBtn")
        pg.wait_for_timeout(300)

        # 모바일 섹션별 촬영
        for name, sel in [("mobile-09-setup", "#setup"), ("mobile-10-guide", "#guide"),
                          ("mobile-11-about", "#about"), ("mobile-12-footer", ".footer")]:
            pg.evaluate(f"""() => {{
                const el = document.querySelector('{sel}');
                window.scrollTo(0, el.offsetTop - 70);
            }}""")
            pg.wait_for_timeout(800)
            pg.screenshot(path=os.path.join(PREVIEW, f"{name}.png"))

        # 320px narrow check
        ctx.close()
        ctx, pg = new_page(320, 700, dsf=2, mobile=True)
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_timeout(1000)
        report["checks"]["sm_noHScroll"] = pg.evaluate(
            "() => document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1")
        pg.screenshot(path=os.path.join(PREVIEW, "mobile-08-320.png"), full_page=True)
        ctx.close()

        # 태블릿 (768)
        ctx, pg = new_page(768, 1024, dsf=1)
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_timeout(1000)
        settle(pg)
        report["checks"]["t_noHScroll"] = pg.evaluate(
            "() => document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1")
        pg.screenshot(path=os.path.join(PREVIEW, "tablet-01-hero.png"))
        pg.evaluate("window.scrollTo(0, document.querySelector('#collection').offsetTop - 30)")
        pg.wait_for_timeout(700)
        pg.screenshot(path=os.path.join(PREVIEW, "tablet-02-collection.png"))
        ctx.close()

        browser.close()

    httpd.shutdown()

    report["checks"]["consoleErrors"] = [c for c in report["console"] if c["type"] == "error"]
    report["checks"]["consoleWarnings"] = [c for c in report["console"] if c["type"] == "warning"]
    print(json.dumps(report, ensure_ascii=False, indent=2))

    ok = (
        not report["checks"]["consoleErrors"]
        and not report["pageerrors"]
        and not report["checks"]["brokenImages"]
        and report["checks"]["noHScroll"]
        and report["checks"]["m_noHScroll"]
        and report["checks"]["sm_noHScroll"]
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
