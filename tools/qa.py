#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DESK ATELIER — v2 검수 스크립트 (모바일 퍼스트)

정적 서버를 띄우고 Playwright로 실제 화면을 촬영·검증합니다.
  python3 tools/qa.py
"""
import http.server
import json
import os
import socketserver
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
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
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
    if (!i.offsetWidth && !i.offsetHeight) return false;
    if (i.dataset.fallback === '1') return false;
    return i.complete && i.naturalWidth === 0;
  })
  .map(i => i.currentSrc || i.src)"""

TOUCH_JS = """() => {
  const sel = ['.cat', '.filter-btn', '.chip', '.modal__close', '.fsheet__close', '.setup__item', '.card'];
  const out = {};
  sel.forEach(s => {
    const els = Array.from(document.querySelectorAll(s));
    const small = els
      .filter(el => el.offsetParent !== null)
      .map(el => { const r = el.getBoundingClientRect(); return {s, w: Math.round(r.width), h: Math.round(r.height)}; })
      .filter(x => x.h < 34);
    if (small.length) out[s] = small.slice(0, 3);
  });
  return out;
}"""


def settle(pg, wait=600):
    pg.evaluate(SETTLE_JS)
    pg.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    pg.wait_for_timeout(400)
    pg.evaluate("window.scrollTo(0, 0)")
    pg.wait_for_timeout(wait)


def main():
    os.makedirs(PREVIEW, exist_ok=True)
    httpd, port = serve()
    base = f"http://127.0.0.1:{port}/"
    print("serving", base)

    from playwright.sync_api import sync_playwright

    report = {"console": [], "pageerrors": [], "requestfailed": [], "checks": {}}

    with sync_playwright() as p:
        browser = p.chromium.launch()

        def new_page(width, height, dsf=1, mobile=False, track=True):
            ctx = browser.new_context(
                viewport={"width": width, "height": height},
                device_scale_factor=dsf,
                is_mobile=mobile,
                has_touch=mobile,
                locale="ko-KR",
            )
            pg = ctx.new_page()
            if not track:
                return ctx, pg
            pg.on("console", lambda m: report["console"].append({"type": m.type, "text": m.text})
                  if m.type in ("error", "warning") else None)
            pg.on("pageerror", lambda e: report["pageerrors"].append(str(e)))
            pg.on("requestfailed", lambda r: report["requestfailed"].append(
                {"url": r.url, "error": r.failure}))
            return ctx, pg

        # ---------------- desktop 1280×800 ----------------
        ctx, pg = new_page(1280, 800)
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_timeout(1200)

        c = report["checks"]
        c["desktop"] = {
            "cards": pg.eval_on_selector_all(".card", "els => els.length"),
            "visibleCards": pg.eval_on_selector_all(".card:not(.is-filtered)", "els => els.length"),
            "picks": pg.eval_on_selector_all(".pick", "els => els.length"),
            "pins": pg.eval_on_selector_all(".pin", "els => els.length"),
            "setups": pg.eval_on_selector_all(".setup", "els => els.length"),
            "accordion": pg.eval_on_selector_all(".acc", "els => els.length"),
            "heroH": pg.evaluate("() => Math.round(document.querySelector('#hero').getBoundingClientRect().height)"),
            "gridCols": pg.evaluate("() => getComputedStyle(document.querySelector('.grid')).gridTemplateColumns.split(' ').length"),
        }
        settle(pg)
        c["desktop"]["brokenImages"] = pg.evaluate(BROKEN_JS)
        c["desktop"]["noHScroll"] = pg.evaluate(
            "() => document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1")
        c["desktop"]["scrollW"] = pg.evaluate(
            "() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]")
        c["desktop"]["fonts"] = pg.evaluate(
            "() => ({ heading: getComputedStyle(document.querySelector('.hero__title')).fontFamily.split(',')[0], body: getComputedStyle(document.body).fontFamily.split(',')[0] })")
        pg.evaluate("window.scrollTo(0, 0)")
        pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(PREVIEW, "v2-desktop-hero.png"))

        # collection
        pg.evaluate("window.scrollTo(0, document.querySelector('#collection').offsetTop - 20)")
        pg.wait_for_timeout(800)
        pg.screenshot(path=os.path.join(PREVIEW, "v2-desktop-collection.png"))

        # filter inline + search
        pg.click(".cat[data-cat='power']")
        pg.wait_for_timeout(500)
        pg.click(".chip[data-price='mid']")
        pg.wait_for_timeout(500)
        c["desktop"]["filterPowerMid"] = pg.eval_on_selector_all(
            ".card:not(.is-filtered)", "els => els.length")
        pg.screenshot(path=os.path.join(PREVIEW, "v2-desktop-filter.png"))
        pg.click("#resetFilters")
        pg.wait_for_timeout(500)

        # modal
        pg.click(".card[data-id='xiaomi-mijia-1s']")
        pg.wait_for_timeout(800)
        c["desktop"]["modalOpen"] = pg.eval_on_selector("#modal", "el => !el.hidden && el.classList.contains('is-open')")
        c["desktop"]["modalTitle"] = pg.inner_text("#modalTitle")
        c["desktop"]["modalBuyHref"] = pg.get_attribute("#modalBuy", "href")
        pg.screenshot(path=os.path.join(PREVIEW, "v2-desktop-modal.png"))
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(600)
        c["desktop"]["modalClosed"] = pg.eval_on_selector("#modal", "el => el.hidden")

        # dark tone
        pg.click("#themeToggle")
        pg.wait_for_timeout(600)
        pg.evaluate("window.scrollTo(0, 0)")
        pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(PREVIEW, "v2-desktop-dark.png"))
        pg.click("#themeToggle")
        pg.wait_for_timeout(400)
        ctx.close()

        # ---------------- mobile 390×844 ----------------
        ctx, pg = new_page(390, 844, dsf=2, mobile=True)
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_timeout(1200)
        settle(pg)
        pg.evaluate("window.scrollTo(0, 0)")
        pg.wait_for_timeout(400)

        m = c["mobile"] = {}
        m["noHScroll"] = pg.evaluate(
            "() => document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1")
        m["scrollW"] = pg.evaluate(
            "() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]")
        m["brokenImages"] = pg.evaluate(BROKEN_JS)
        m["gridCols"] = pg.evaluate(
            "() => getComputedStyle(document.querySelector('.grid')).gridTemplateColumns.split(' ').length")
        m["heroH"] = pg.evaluate("() => Math.round(document.querySelector('#hero').getBoundingClientRect().height)")
        m["heroTitleSize"] = pg.evaluate(
            "() => getComputedStyle(document.querySelector('.hero__title')).fontSize")
        m["font"] = pg.evaluate(
            "() => getComputedStyle(document.body).fontFamily.split(',')[0]")
        pg.screenshot(path=os.path.join(PREVIEW, "v2-mobile-hero.png"))

        # collection (sticky shopbar)
        pg.evaluate("window.scrollTo({top: document.querySelector('#collection').offsetTop - 8})")
        pg.wait_for_timeout(700)
        m["shopbarTop"] = pg.evaluate(
            "() => Math.round(document.querySelector('#shopbar').getBoundingClientRect().top)")
        pg.screenshot(path=os.path.join(PREVIEW, "v2-mobile-collection.png"))

        # sticky shopbar — 그리드 안에서도 상단에 붙는지
        pg.evaluate("window.scrollTo(0, document.querySelector('#collection').offsetTop + 480)")
        pg.wait_for_timeout(600)
        m["stickyShopbarTop"] = pg.evaluate(
            "() => Math.round(document.querySelector('#shopbar').getBoundingClientRect().top)")
        m["headerH"] = pg.evaluate(
            "() => Math.round(document.querySelector('#header').getBoundingClientRect().height)")
        pg.screenshot(path=os.path.join(PREVIEW, "v2-mobile-sticky.png"))
        pg.evaluate("window.scrollTo(0, document.querySelector('#collection').offsetTop - 8)")
        pg.wait_for_timeout(400)

        # filter sheet
        pg.click("#filterOpen")
        pg.wait_for_timeout(600)
        m["sheetOpen"] = pg.eval_on_selector("#filterSheet", "el => el.classList.contains('is-open')")
        m["sheetBottom"] = pg.evaluate(
            "() => Math.round(window.innerHeight - document.querySelector('#filterSheet').getBoundingClientRect().bottom)")
        pg.screenshot(path=os.path.join(PREVIEW, "v2-mobile-filter.png"))
        pg.click(".chip[data-price='mid']")
        pg.wait_for_timeout(500)
        m["sheetCount"] = pg.inner_text("#sheetCount")
        pg.click("#filterApply")
        pg.wait_for_timeout(600)
        m["afterSheetApplyVisible"] = pg.eval_on_selector_all(".card:not(.is-filtered)", "els => els.length")
        m["filterBadge"] = pg.inner_text("#filterCount")
        pg.screenshot(path=os.path.join(PREVIEW, "v2-mobile-filtered.png"))
        pg.click("#resetFilters")
        pg.wait_for_timeout(500)

        # detail bottom sheet
        pg.click(".card[data-id='clamp-pegboard']")
        pg.wait_for_timeout(800)
        m["modalOpen"] = pg.eval_on_selector("#modal", "el => el.classList.contains('is-open')")
        m["modalTop"] = pg.evaluate(
            "() => Math.round(document.querySelector('.modal__panel').getBoundingClientRect().top)")
        m["modalFootVisible"] = pg.evaluate(
            "() => { const r = document.querySelector('.modal__foot').getBoundingClientRect(); return r.bottom <= window.innerHeight + 1 && r.top > 0; }")
        m["modalNoHScroll"] = pg.evaluate(
            "() => { const s = document.querySelector('.modal__scroll'); return s.scrollWidth <= s.clientWidth + 1; }")
        pg.screenshot(path=os.path.join(PREVIEW, "v2-mobile-modal.png"))
        pg.evaluate("document.querySelector('.modal__scroll').scrollTop = 420")
        pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(PREVIEW, "v2-mobile-modal-body.png"))
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(600)
        m["modalClosed"] = pg.eval_on_selector("#modal", "el => el.hidden")

        # scroll to deep sections
        for name, sel in [("v2-mobile-setups", "#setup"), ("v2-mobile-guide", "#guide"),
                          ("v2-mobile-about", "#about"), ("v2-mobile-footer", ".footer")]:
            pg.evaluate(f"""() => {{
                const el = document.querySelector('{sel}');
                window.scrollTo(0, el.offsetTop - 60);
            }}""")
            pg.wait_for_timeout(700)
            pg.screenshot(path=os.path.join(PREVIEW, f"{name}.png"))

        # menus
        pg.evaluate("window.scrollTo(0,0)")
        pg.wait_for_timeout(300)
        pg.click("#menuBtn")
        pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(PREVIEW, "v2-mobile-menu.png"))
        pg.click("#menuBtn")
        pg.wait_for_timeout(300)

        m["touchTargets"] = pg.evaluate(TOUCH_JS)
        m["heroAllIn400"] = pg.evaluate(
            "() => { const h = document.querySelector('#hero').getBoundingClientRect(); return h.height; }")
        ctx.close()

        # ---------------- 320px ----------------
        ctx, pg = new_page(320, 700, dsf=2, mobile=True)
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_timeout(900)
        settle(pg)
        c["sm320"] = {
            "noHScroll": pg.evaluate("() => document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1"),
            "scrollW": pg.evaluate("() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]"),
            "gridCols": pg.evaluate("() => getComputedStyle(document.querySelector('.grid')).gridTemplateColumns.split(' ').length"),
        }
        pg.screenshot(path=os.path.join(PREVIEW, "v2-mobile-320-hero.png"))
        ctx.close()

        # ---------------- tablet 768 ----------------
        ctx, pg = new_page(768, 1024)
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_timeout(900)
        settle(pg)
        c["tablet"] = {
            "noHScroll": pg.evaluate("() => document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1"),
            "gridCols": pg.evaluate("() => getComputedStyle(document.querySelector('.grid')).gridTemplateColumns.split(' ').length"),
        }
        pg.screenshot(path=os.path.join(PREVIEW, "v2-tablet-hero.png"))
        ctx.close()

        # ---------------- image fallback (사진 실패 → 일러스트) ----------------
        ctx, pg = new_page(390, 844, dsf=1, mobile=True, track=False)
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_timeout(900)
        c["imageFallback"] = pg.evaluate(
            """async () => {
                const card = document.querySelector('.card[data-id="camel-ca1"] img');
                const plate = card.dataset.plate;
                card.classList.remove('is-plate');
                card.classList.add('is-photo');
                card.src = '/no-such-photo.jpg';
                await new Promise(r => setTimeout(r, 700));
                return { src: card.getAttribute('src'), plate, fallback: card.dataset.fallback,
                         isPlate: card.classList.contains('is-plate') };
            }""")
        ctx.close()

        browser.close()

    httpd.shutdown()

    c = report["checks"]
    c["consoleErrors"] = [x for x in report["console"] if x["type"] == "error"]
    c["consoleWarnings"] = [x for x in report["console"] if x["type"] == "warning"]
    print(json.dumps(report, ensure_ascii=False, indent=2))

    ok = (
        not c["consoleErrors"]
        and not report["pageerrors"]
        and not c["desktop"]["brokenImages"]
        and not c["mobile"]["brokenImages"]
        and c["desktop"]["noHScroll"]
        and c["mobile"]["noHScroll"]
        and c["sm320"]["noHScroll"]
        and c["tablet"]["noHScroll"]
        and c["imageFallback"]["fallback"] == "1"
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
