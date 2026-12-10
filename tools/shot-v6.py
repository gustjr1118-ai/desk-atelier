#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v6 캡처 — 아카이브 2줄 선반(가로 스크롤) 확인용
  · 390×844 모바일 첫 화면 → preview/v6-mobile.png
  · 1280×800 데스크톱 → preview/v6-desktop.png
  · 320 / 768 보조 캡처 → preview/v6-mobile-320.png · preview/v6-tablet.png
  python3 tools/shot-v6.py
"""
import http.server, json, os, socketserver, threading
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "preview")


class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def log_message(self, *a):
        pass


def serve():
    s = socketserver.TCPServer(("127.0.0.1", 0), H)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s, f"http://127.0.0.1:{s.server_address[1]}/index.html"


MEASURE = """() => {
 const r=s=>{const e=document.querySelector(s);if(!e)return null;const b=e.getBoundingClientRect();return {t:Math.round(b.top),b:Math.round(b.bottom),h:Math.round(b.height),w:Math.round(b.width)}};
 return {
   archive:r('.archive'), grid:r('.grid'), card:r('.card__media'), name:r('.card__name'), price:r('.card__price'),
   doc:[document.documentElement.scrollWidth, document.documentElement.clientWidth],
   rails:[...document.querySelectorAll('.pdfrail')].map(x=>({sw:x.scrollWidth,cw:x.clientWidth,more:!x.closest('.pdfrow').querySelector('.pdfrow__more').hidden})),
   cards:[...document.querySelectorAll('.pdfcard')].map(c=>({t:c.querySelector('.pdfcard__title').textContent.trim(),
     href:c.querySelector('.pdfcard__dl').getAttribute('href'), h:Math.round(c.getBoundingClientRect().height),
     thumbW:c.querySelector('.pdfcard__thumb img').naturalWidth}))
 };
}"""

SRV, URL = serve()
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    for w, h, name in [
        (390, 844, "v6-mobile.png"),
        (1280, 800, "v6-desktop.png"),
        (320, 700, "v6-mobile-320.png"),
        (768, 1024, "v6-tablet.png"),
    ]:
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2 if w < 500 else 1)
        pg.goto(URL, wait_until="networkidle")
        pg.wait_for_timeout(800)
        print(w, json.dumps(pg.evaluate(MEASURE), ensure_ascii=False))
        pg.screenshot(path=os.path.join(OUT, name))
        if name == "v6-mobile.png":
            pg.locator(".pdfrow").nth(1).locator(".pdfrow__more").click()
            pg.wait_for_timeout(800)
            pg.screenshot(path=os.path.join(OUT, "v6-mobile-row2.png"))
        pg.close()
    b.close()
SRV.shutdown()
