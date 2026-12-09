#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""data/products.json → data/products.fallback.js

file:// 로 열었을 때 fetch가 막히는 경우를 위한 내장 사본을 만듭니다.
상품을 수정한 뒤에는 이 스크립트를 다시 실행하세요.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "products.json")
OUT = os.path.join(ROOT, "data", "products.fallback.js")

HEADER = """/* 자동 생성 파일 — 직접 수정하지 마세요.
   원본: data/products.json
   재생성: python3 tools/build-fallback.py
   용도: file:// 로 열었을 때 fetch가 차단되면 이 데이터로 렌더링합니다. */
"""


def main():
    with open(SRC, encoding="utf-8") as f:
        data = json.load(f)
    # link.naver 는 비어 있어도 항상 존재해야 합니다(상세 시트의 '네이버에서 보기' 버튼 판별용).
    for p in data.get("products", []):
        link = p.setdefault("link", {})
        link.setdefault("partners", None)
        link.setdefault("search", "")
        link.setdefault("naver", "")
    body = json.dumps(data, ensure_ascii=False, indent=2)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(HEADER)
        f.write("window.__DESK_ATELIER_PRODUCTS__ = ")
        f.write(body)
        f.write(";\n")
    naver = sum(1 for p in data["products"] if p["link"].get("naver"))
    print(
        f"wrote {OUT} ({len(data['products'])} products, "
        f"naver links {naver}, {os.path.getsize(OUT):,} bytes)"
    )


if __name__ == "__main__":
    main()
