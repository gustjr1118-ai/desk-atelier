#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""AI-DESK — 공유 카드(og:image) 생성 스크립트

tools/og.html 을 1200×630 으로 렌더링해 assets/thumbs/og-ai-desk.png 를 만듭니다.
  python3 tools/make-og.py

og:image 는 SNS·메신저 미리보기용이라 webp 대신 png(1200×630)로 굽습니다.
"""
import os
import sys

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "tools", "og.html")
OUT = os.path.join(ROOT, "assets", "thumbs", "og-ai-desk.png")


def main():
    if not os.path.exists(SRC):
        sys.exit("tools/og.html 이 없습니다.")
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox"])
        ctx = browser.new_context(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
        pg = ctx.new_page()
        pg.goto("file://" + SRC, wait_until="networkidle")
        pg.wait_for_timeout(900)  # 웹폰트 적용 대기
        pg.screenshot(path=OUT)
        browser.close()
    print(f"saved {OUT}")


if __name__ == "__main__":
    main()
