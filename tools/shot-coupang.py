#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""쿠팡 단독 링크 개편 검수용 스크린샷

  LD_LIBRARY_PATH=/workspace/.libs/chromium python3 tools/shot-coupang.py

모바일 390×844: 첫 화면 · 상품 그리드 · 상세 시트 · 푸터
데스크톱 1280×800: 첫 화면 · 상품 그리드 · 상세 시트
"""
import http.server
import json
import os
import socketserver
import threading

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREVIEW = os.path.join(ROOT, "preview")
VISIT_GLOB = "https://abacus.jasoncameron.dev/**"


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


def stub(pg):
    pg.route(
        VISIT_GLOB,
        lambda route: route.fulfill(
            status=200, content_type="application/json", body=json.dumps({"value": 1234})
        ),
    )


def main():
    os.makedirs(PREVIEW, exist_ok=True)
    httpd, port = serve()
    url = f"http://127.0.0.1:{port}/index.html"
    shot = lambda pg, name: pg.screenshot(path=os.path.join(PREVIEW, name))

    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox"])

        # ── 모바일 390×844 ──────────────────────────────────────────
        ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                  is_mobile=True, has_touch=True)
        pg = ctx.new_page()
        stub(pg)
        pg.goto(url, wait_until="networkidle")
        pg.wait_for_timeout(900)
        shot(pg, "coupang-mobile-01-first.png")

        pg.evaluate("document.querySelector('#collection').scrollIntoView({block:'start'})")
        pg.wait_for_timeout(800)
        shot(pg, "coupang-mobile-02-grid.png")

        pg.evaluate("document.querySelector('.grid').scrollIntoView({block:'center'})")
        pg.wait_for_timeout(600)
        shot(pg, "coupang-mobile-03-cards.png")

        pg.locator(".card__media").first.click()
        pg.wait_for_timeout(800)
        shot(pg, "coupang-mobile-04-modal.png")
        pg.evaluate("document.querySelector('#modalScroll').scrollTo(0, 99999)")
        pg.wait_for_timeout(600)
        shot(pg, "coupang-mobile-05-modal-buy.png")
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(600)

        pg.evaluate("document.querySelector('.footer').scrollIntoView({block:'end'})")
        pg.wait_for_timeout(700)
        shot(pg, "coupang-mobile-06-footer.png")

        # 다크 톤에서도 버튼이 자연스러운지
        pg.evaluate("document.querySelector('#themeToggle').click()")
        pg.evaluate("document.querySelector('#collection').scrollIntoView({block:'start'})")
        pg.wait_for_timeout(700)
        shot(pg, "coupang-mobile-07-grid-dark.png")
        ctx.close()

        # ── 데스크톱 1280×800 ──────────────────────────────────────
        ctx = browser.new_context(viewport={"width": 1280, "height": 800})
        pg = ctx.new_page()
        stub(pg)
        pg.goto(url, wait_until="networkidle")
        pg.wait_for_timeout(900)
        shot(pg, "coupang-desktop-01-first.png")

        pg.evaluate("document.querySelector('#collection').scrollIntoView({block:'start'})")
        pg.wait_for_timeout(800)
        shot(pg, "coupang-desktop-02-grid.png")

        pg.evaluate("document.querySelector('.grid').scrollIntoView({block:'center'})")
        pg.wait_for_timeout(600)
        shot(pg, "coupang-desktop-03-cards.png")

        pg.locator(".card__media").first.click()
        pg.wait_for_timeout(900)
        shot(pg, "coupang-desktop-04-modal.png")
        ctx.close()

        browser.close()

    httpd.shutdown()
    print("saved coupang-*.png in", PREVIEW)


if __name__ == "__main__":
    main()
