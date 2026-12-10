#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""비교용 캡처 — PDF 5종을 '1줄'로 노출했을 때의 모습
  1줄안: preview/v6-mobile-alt-1row.png · preview/v6-desktop-alt-1row.png
  (사이트 파일은 건드리지 않고, 브라우저에서 pdfs.json 응답만 1줄 구성으로 바꿔 찍습니다)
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


with open(os.path.join(ROOT, "data", "pdfs.json"), encoding="utf-8") as f:
    DATA = json.load(f)
one_row = {
    "updated": DATA["updated"],
    "groups": [{"id": "all", "label": "", "unit": "종"}],
    "items": [dict(it, group="all") for it in DATA["items"]],
}

SRV, URL = serve()
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    for w, h, name in [(390, 844, "v6-mobile-alt-1row.png"), (1280, 800, "v6-desktop-alt-1row.png")]:
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2 if w < 500 else 1)
        pg.route(
            "**/data/pdfs.json",
            lambda route: route.fulfill(status=200, content_type="application/json", body=json.dumps(one_row, ensure_ascii=False)),
        )
        pg.goto(URL, wait_until="networkidle")
        pg.wait_for_timeout(800)
        pg.screenshot(path=os.path.join(OUT, name))
        print("wrote", name, pg.evaluate("document.querySelectorAll('.pdfrow').length"))
        pg.close()
    b.close()
SRV.shutdown()
