#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v4 캡처 — 링크 기준 상품 업데이트 확인용 스크린샷
  · 390 모바일 첫 화면 / 그리드
  · 390 상세 시트(다른 상품 링크 안내: 카멜 CA1N)
  · 1280 데스크톱 그리드 / 320 그리드
"""
import http.server, os, socketserver, threading
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "preview")

class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw): super().__init__(*a, directory=ROOT, **kw)
    def log_message(self, *a): pass

def serve():
    s = socketserver.TCPServer(("127.0.0.1", 0), H)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s, f"http://127.0.0.1:{s.server_address[1]}/index.html"

srv, url = serve()
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    def shot(w, h, name, action=None, full=True):
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
        pg.goto(url, wait_until="networkidle")
        pg.wait_for_timeout(700)
        if action: action(pg)
        pg.screenshot(path=os.path.join(OUT, name), full_page=full)
        print("wrote", name)
        pg.close()

    def open03(pg):
        pg.click('[data-id="camel-ca1"]')
        pg.wait_for_timeout(900)

    def open14(pg):
        pg.click('[data-id="woodwell-shelf"]')
        pg.wait_for_timeout(900)

    shot(390, 844, "v4-mobile-first.png", full=False)
    shot(390, 844, "v4-mobile-products.png")
    shot(390, 844, "v4-mobile-modal-alt.png", open03, full=False)
    shot(390, 844, "v4-mobile-modal-shelf.png", open14, full=False)
    shot(1280, 800, "v4-desktop-grid.png", full=False)
    shot(320, 720, "v4-mobile-320.png", full=False)
    b.close()
srv.shutdown()
