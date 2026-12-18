#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""AI-DESK — product plate generator.

Draws 20 editorial product illustrations (SVG) in one consistent palette so the
catalogue never depends on external image hosts. Run:  python3 tools/make-plates.py
"""
import os

OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "img", "products")

# palette
INK = "#26241F"
INK2 = "#35322C"
GRAPH = "#3B3831"
GRAPH_L = "#4C4841"
WALNUT = "#9A7248"
WALNUT_D = "#7A5735"
WALNUT_L = "#B98C61"
STONE = "#DFD4C2"
STONE_L = "#F3ECE0"
CREAM = "#FBF6EC"
BRASS = "#B08A5A"
BRASS_L = "#D6B183"
SAGE = "#7C8471"
TERRA = "#C4715C"

HEAD = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 440" width="640" height="440" role="img" aria-label="{label}">
<defs>
  <linearGradient id="paper" x1="0" y1="0" x2="0.9" y2="1">
    <stop offset="0" stop-color="#F8F3EA"/><stop offset="0.55" stop-color="#F0E8DB"/><stop offset="1" stop-color="#E3D6C3"/>
  </linearGradient>
  <radialGradient id="vign" cx="0.5" cy="0.42" r="0.72">
    <stop offset="0" stop-color="#FFFFFF" stop-opacity="0.55"/><stop offset="1" stop-color="#C6B49B" stop-opacity="0.16"/>
  </radialGradient>
  <linearGradient id="screen" x1="0" y1="0" x2="0.6" y2="1">
    <stop offset="0" stop-color="#46525D"/><stop offset="1" stop-color="#222A31"/>
  </linearGradient>
  <linearGradient id="metal" x1="0" y1="0" x2="0.2" y2="1">
    <stop offset="0" stop-color="#E4E5E6"/><stop offset="0.45" stop-color="#BFC2C6"/><stop offset="1" stop-color="#9AA0A6"/>
  </linearGradient>
  <linearGradient id="metal_d" x1="0" y1="0" x2="0.3" y2="1">
    <stop offset="0" stop-color="#5A5D61"/><stop offset="1" stop-color="#33363A"/>
  </linearGradient>
  <linearGradient id="wood" x1="0" y1="0" x2="0.3" y2="1">
    <stop offset="0" stop-color="#BE9164"/><stop offset="0.5" stop-color="#A17648"/><stop offset="1" stop-color="#7E5A38"/>
  </linearGradient>
  <linearGradient id="wood_t" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#CCA277"/><stop offset="1" stop-color="#A87C52"/>
  </linearGradient>
  <linearGradient id="ivory" x1="0" y1="0" x2="0.25" y2="1">
    <stop offset="0" stop-color="#FDFAF4"/><stop offset="0.6" stop-color="#EDE6D9"/><stop offset="1" stop-color="#D8CDBA"/>
  </linearGradient>
  <linearGradient id="graphite" x1="0" y1="0" x2="0.3" y2="1">
    <stop offset="0" stop-color="#514D45"/><stop offset="0.45" stop-color="#35322C"/><stop offset="1" stop-color="#211F1B"/>
  </linearGradient>
  <radialGradient id="warm" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="#FFDCA4" stop-opacity="0.95"/><stop offset="0.55" stop-color="#FFCB84" stop-opacity="0.42"/><stop offset="1" stop-color="#FFC172" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="sun" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="#FFE6BE"/><stop offset="0.55" stop-color="#F6C179"/><stop offset="1" stop-color="#E39A52"/>
  </radialGradient>
  <linearGradient id="grille" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#6B543B"/><stop offset="1" stop-color="#8A6B49"/>
  </linearGradient>
  <filter id="blur" x="-40%" y="-40%" width="180%" height="180%">
    <feGaussianBlur stdDeviation="10"/>
  </filter>
  <filter id="blur_s" x="-40%" y="-40%" width="180%" height="180%">
    <feGaussianBlur stdDeviation="4"/>
  </filter>
  <filter id="blur_xl" x="-60%" y="-60%" width="220%" height="220%">
    <feGaussianBlur stdDeviation="22"/>
  </filter>
</defs>
<rect width="640" height="440" fill="url(#paper)"/>
<rect width="640" height="440" fill="url(#vign)"/>
<rect x="10.5" y="10.5" width="619" height="419" rx="14" fill="none" stroke="#B9A68C" stroke-opacity="0.35"/>
"""

TAIL = "\n</svg>\n"


def shadow(cx=320, cy=356, rx=170, ry=18, op=0.42):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#8A7358" opacity="{op}" filter="url(#blur)"/>'


def plate(label, body, sh=None):
    head = HEAD.format(label=label)
    return head + (sh if sh is not None else shadow()) + body + TAIL


FILES = {}


def add(name, label, body, sh=None):
    FILES[name] = plate(label, body, sh)


# ---------------------------------------------------------------- 01 lightbar
add(
    "01-xiaomi-lightbar",
    "모니터 위에 장착된 라이트바 제품 일러스트",
    f"""
<ellipse cx="320" cy="330" rx="215" ry="46" fill="url(#warm)" opacity="0.75"/>
<rect x="238" y="318" width="164" height="12" rx="6" fill="{GRAPH}"/>
<rect x="308" y="292" width="24" height="34" fill="{GRAPH_L}"/>
<rect x="168" y="138" width="304" height="164" rx="10" fill="{INK2}"/>
<rect x="176" y="146" width="288" height="146" rx="6" fill="url(#screen)"/>
<path d="M176 146h288v52c-96 26-192 26-288 0z" fill="#ffffff" opacity="0.05"/>
<rect x="156" y="120" width="328" height="17" rx="8.5" fill="{GRAPH}"/>
<rect x="160" y="121" width="320" height="6" rx="3" fill="{GRAPH_L}" opacity="0.85"/>
<rect x="172" y="132" width="296" height="4" rx="2" fill="#FFDCA4" opacity="0.9"/>
<path d="M176 136 L464 136 L556 318 L84 318 Z" fill="#FFD79B" opacity="0.14"/>
<path d="M210 136 L430 136 L486 300 L154 300 Z" fill="#FFD79B" opacity="0.12"/>
<ellipse cx="320" cy="318" rx="196" ry="26" fill="url(#warm)" opacity="0.55"/>
<g>
  <rect x="512" y="252" width="46" height="66" rx="10" fill="{GRAPH}"/>
  <rect x="516" y="256" width="38" height="58" rx="8" fill="{GRAPH_L}"/>
  <circle cx="535" cy="278" r="13" fill="{BRASS_L}"/>
  <circle cx="535" cy="278" r="13" fill="none" stroke="{BRASS}" stroke-width="1.4"/>
  <rect x="530" y="299" width="10" height="3" rx="1.5" fill="{CREAM}" opacity="0.6"/>
</g>
""",
)

# ------------------------------------------------------------ 02 homeplanet
add(
    "02-homeplanet-screenbar",
    "모니터 스크린바 제품 일러스트",
    f"""
<ellipse cx="320" cy="330" rx="200" ry="44" fill="url(#warm)" opacity="0.6"/>
<rect x="252" y="320" width="136" height="10" rx="5" fill="#A9A49B"/>
<rect x="310" y="296" width="20" height="30" fill="#B6B1A8"/>
<rect x="186" y="146" width="268" height="156" rx="9" fill="#CFCAC1"/>
<rect x="193" y="153" width="254" height="140" rx="5" fill="url(#screen)"/>
<rect x="186" y="126" width="268" height="15" rx="7.5" fill="url(#metal)"/>
<rect x="190" y="127" width="260" height="5" rx="2.5" fill="#ffffff" opacity="0.55"/>
<rect x="196" y="137" width="248" height="3.6" rx="1.8" fill="#FFDCA4" opacity="0.95"/>
<path d="M196 141 L444 141 L508 300 L132 300 Z" fill="#FFD79B" opacity="0.12"/>
<ellipse cx="320" cy="318" rx="182" ry="24" fill="url(#warm)" opacity="0.5"/>
<g fill="#77736B">
  <circle cx="404" cy="133.5" r="2.6"/><circle cx="416" cy="133.5" r="2.6"/><circle cx="428" cy="133.5" r="2.6"/>
</g>
""",
)

# --------------------------------------------------------------- 03 monitor arm
add(
    "03-camel-monitorarm",
    "모니터암으로 띄운 모니터 일러스트",
    f"""
<rect x="0" y="300" width="640" height="26" fill="url(#wood_t)"/>
<rect x="0" y="326" width="640" height="16" fill="{WALNUT_D}"/>
<rect x="0" y="300" width="640" height="4" fill="#D3B287" opacity="0.85"/>
{shadow(320, 356, 200, 16, 0.4)}
<path d="M436 276 h 52 v 34 c 0 10-8 16-18 16 h -16 c-10 0-18-6-18-16 z" fill="{GRAPH}"/>
<rect x="444" y="286" width="36" height="10" rx="4" fill="{GRAPH_L}"/>
<circle cx="462" cy="322" r="9" fill="url(#metal)"/>
<rect x="446" y="240" width="32" height="40" rx="6" fill="{GRAPH}"/>
<rect x="452" y="196" width="15" height="76" fill="url(#metal_d)"/>
<path d="M462 202 L344 168" stroke="{GRAPH}" stroke-width="17" stroke-linecap="round"/>
<path d="M462 202 L344 168" stroke="#5E5A52" stroke-width="4" stroke-linecap="round" opacity="0.7"/>
<circle cx="344" cy="168" r="12" fill="url(#metal_d)"/>
<path d="M344 168 L330 214" stroke="{GRAPH}" stroke-width="15" stroke-linecap="round"/>
<circle cx="341" cy="176" r="8" fill="{GRAPH_L}"/>
<rect x="300" y="196" width="20" height="54" rx="4" fill="{GRAPH_L}"/>
<rect x="96" y="120" width="216" height="146" rx="8" fill="{INK2}"/>
<rect x="103" y="127" width="202" height="132" rx="5" fill="url(#screen)"/>
<path d="M103 127h202v34c-67 17-135 17-202 0z" fill="#fff" opacity="0.06"/>
<rect x="196" y="266" width="20" height="10" fill="{INK2}"/>
<path d="M120 128 C 90 200, 120 250, 168 262" stroke="{GRAPH}" stroke-width="3" fill="none" opacity="0.55"/>
<path d="M300 236 C 380 250, 420 240, 452 216" stroke="{GRAPH}" stroke-width="3" fill="none" opacity="0.55"/>
""",
)

# ----------------------------------------------------------- 04 monitor stand
add(
    "04-stonehill-stand",
    "메탈 모니터 받침대 일러스트",
    f"""
<rect x="168" y="240" width="304" height="14" rx="4" fill="url(#metal)"/>
<rect x="168" y="240" width="304" height="4" rx="2" fill="#ffffff" opacity="0.6"/>
<rect x="182" y="254" width="12" height="84" fill="url(#metal)"/>
<rect x="446" y="254" width="12" height="84" fill="#A3A8AE"/>
<rect x="168" y="336" width="304" height="10" rx="3" fill="#9AA0A6"/>
<rect x="182" y="254" width="12" height="84" fill="url(#metal_d)" opacity="0.15"/>
<rect x="196" y="300" width="248" height="34" rx="8" fill="url(#ivory)"/>
<g fill="#CDC4B4">
  <rect x="208" y="308" width="24" height="7" rx="2"/><rect x="238" y="308" width="24" height="7" rx="2"/>
  <rect x="268" y="308" width="24" height="7" rx="2"/><rect x="298" y="308" width="24" height="7" rx="2"/>
  <rect x="328" y="308" width="24" height="7" rx="2"/><rect x="358" y="308" width="24" height="7" rx="2"/>
  <rect x="388" y="308" width="24" height="7" rx="2"/><rect x="418" y="308" width="24" height="7" rx="2"/>
  <rect x="214" y="321" width="30" height="6" rx="2"/><rect x="250" y="321" width="30" height="6" rx="2"/>
  <rect x="286" y="321" width="30" height="6" rx="2"/><rect x="322" y="321" width="30" height="6" rx="2"/>
  <rect x="358" y="321" width="30" height="6" rx="2"/><rect x="394" y="321" width="30" height="6" rx="2"/>
</g>
<rect x="212" y="74" width="216" height="150" rx="8" fill="{INK2}"/>
<rect x="219" y="81" width="202" height="136" rx="4" fill="url(#screen)"/>
<path d="M219 81h202v30c-67 15-135 15-202 0z" fill="#fff" opacity="0.06"/>
<rect x="300" y="224" width="40" height="10" fill="{INK2}"/>
""",
)

# ------------------------------------------------------------- 05 pebble combo
add(
    "05-pebble2-combo",
    "로지텍 페블 콤보 키보드와 마우스 일러스트",
    f"""
<rect x="96" y="244" width="318" height="104" rx="16" fill="url(#ivory)"/>
<rect x="96" y="244" width="318" height="104" rx="16" fill="none" stroke="#C9BFAE" stroke-width="1.5"/>
<g fill="#FBF8F1" stroke="#D7CDBC" stroke-width="1">
  <rect x="110" y="256" width="26" height="18" rx="4"/><rect x="140" y="256" width="26" height="18" rx="4"/>
  <rect x="170" y="256" width="26" height="18" rx="4"/><rect x="200" y="256" width="26" height="18" rx="4"/>
  <rect x="230" y="256" width="26" height="18" rx="4"/><rect x="260" y="256" width="26" height="18" rx="4"/>
  <rect x="290" y="256" width="26" height="18" rx="4"/><rect x="320" y="256" width="26" height="18" rx="4"/>
  <rect x="350" y="256" width="50" height="18" rx="4"/>
  <rect x="110" y="278" width="30" height="18" rx="4"/><rect x="144" y="278" width="26" height="18" rx="4"/>
  <rect x="174" y="278" width="26" height="18" rx="4"/><rect x="204" y="278" width="26" height="18" rx="4"/>
  <rect x="234" y="278" width="26" height="18" rx="4"/><rect x="264" y="278" width="26" height="18" rx="4"/>
  <rect x="294" y="278" width="26" height="18" rx="4"/><rect x="324" y="278" width="26" height="18" rx="4"/>
  <rect x="354" y="278" width="46" height="18" rx="4"/>
  <rect x="110" y="300" width="38" height="18" rx="4"/><rect x="152" y="300" width="26" height="18" rx="4"/>
  <rect x="182" y="300" width="26" height="18" rx="4"/><rect x="212" y="300" width="26" height="18" rx="4"/>
  <rect x="242" y="300" width="26" height="18" rx="4"/><rect x="272" y="300" width="26" height="18" rx="4"/>
  <rect x="302" y="300" width="26" height="18" rx="4"/><rect x="332" y="300" width="26" height="18" rx="4"/>
  <rect x="362" y="300" width="38" height="18" rx="4"/>
  <rect x="182" y="322" width="150" height="18" rx="4"/>
</g>
<g fill="{BRASS}">
  <circle cx="318" cy="265" r="3"/><circle cx="332" cy="265" r="3"/><circle cx="346" cy="265" r="3"/>
</g>
<g>
  <path d="M442 300 c0-28 20-46 46-46 s46 18 46 46 c0 20-16 32-46 32 s-46-12-46-32z" fill="url(#ivory)" stroke="#C9BFAE" stroke-width="1.5"/>
  <rect x="478" y="262" width="16" height="26" rx="8" fill="#DCD3C3"/>
  <rect x="484" y="268" width="4" height="14" rx="2" fill="#B9AE9B"/>
  <line x1="464" y1="262" x2="464" y2="280" stroke="#C9BFAE" stroke-width="2" stroke-linecap="round"/>
  <line x1="512" y1="262" x2="512" y2="280" stroke="#C9BFAE" stroke-width="2" stroke-linecap="round"/>
</g>
""",
)

# ------------------------------------------------------------- 06 MX Master 4
add(
    "06-mx-master4",
    "로지텍 MX 마스터 무선 마우스 일러스트",
    f"""
<path d="M242 320 C 232 258 266 198 330 188 C 396 178 454 202 484 240 C 508 270 508 308 488 330 C 466 356 402 362 338 358 C 282 355 250 348 242 320 Z" fill="url(#graphite)"/>
<path d="M242 320 C 232 258 266 198 330 188 C 396 178 454 202 484 240 C 508 270 508 308 488 330 C 466 356 402 362 338 358 C 282 355 250 348 242 320 Z" fill="none" stroke="#15130F" stroke-width="2" opacity="0.55"/>
<path d="M256 246 C 284 206 326 190 372 192 C 342 212 318 244 310 284 Z" fill="#ffffff" opacity="0.12"/>
<path d="M302 346 C 300 300 312 248 338 206" stroke="#141210" stroke-width="2.6" fill="none" opacity="0.5"/>
<path d="M338 206 C 384 210 442 226 486 262" stroke="#141210" stroke-width="2" fill="none" opacity="0.32"/>
<rect x="352" y="200" width="30" height="50" rx="15" fill="#8B867D"/>
<rect x="360" y="206" width="14" height="38" rx="7" fill="#C6C0B6"/>
<path d="M224 300 C 212 302 208 320 216 332 C 226 346 254 348 268 340" fill="#2E2B25"/>
<g opacity="0.95">
  <rect x="232" y="292" width="12" height="18" rx="5" fill="#15130F"/>
  <rect x="230" y="312" width="11" height="16" rx="5" fill="#15130F"/>
</g>
<path d="M262 344 c 32 10 96 12 156 4" stroke="#FFE0AE" stroke-width="3" fill="none" opacity="0.18"/>
""",
)

# ------------------------------------------------------------- 07 wave & lift
add(
    "07-wave-lift",
    "로지텍 웨이브 키즈와 리프트 콤보 일러스트",
    f"""
<path d="M104 268 c 0-16 14-22 34-22 h 236 c 26 0 40 8 40 24 v 56 c 0 14-10 20-26 20 h-252 c-20 0-32-8-32-22 z" fill="url(#graphite)"/>
<path d="M104 268 c 34-14 76 6 112-6 c 36-12 74 8 108-4 c 30-10 58-2 82 4" stroke="#5B564D" stroke-width="4" fill="none" opacity="0.85"/>
<g fill="#6C675D" opacity="0.85">
  <rect x="120" y="282" width="22" height="16" rx="3"/><rect x="148" y="282" width="22" height="16" rx="3"/>
  <rect x="176" y="282" width="22" height="16" rx="3"/><rect x="204" y="282" width="22" height="16" rx="3"/>
  <rect x="232" y="282" width="22" height="16" rx="3"/><rect x="260" y="282" width="22" height="16" rx="3"/>
  <rect x="288" y="282" width="22" height="16" rx="3"/><rect x="316" y="282" width="22" height="16" rx="3"/>
  <rect x="344" y="282" width="22" height="16" rx="3"/>
  <rect x="132" y="304" width="26" height="16" rx="3"/><rect x="166" y="304" width="26" height="16" rx="3"/>
  <rect x="200" y="304" width="26" height="16" rx="3"/><rect x="234" y="304" width="26" height="16" rx="3"/>
  <rect x="268" y="304" width="26" height="16" rx="3"/><rect x="302" y="304" width="26" height="16" rx="3"/>
  <rect x="336" y="304" width="26" height="16" rx="3"/>
  <rect x="200" y="326" width="120" height="14" rx="3"/>
</g>
<rect x="112" y="340" width="296" height="16" rx="8" fill="#5A554C"/>
<g transform="rotate(8 512 268)">
  <path d="M470 216 c 0-22 18-34 40-34 s 40 12 40 34 v 62 c 0 26-18 40-40 40 s-40-14-40-40 z" fill="url(#graphite)"/>
  <path d="M486 230 c 10-8 24-8 32 0" stroke="#5B564D" stroke-width="3" fill="none"/>
  <rect x="494" y="196" width="16" height="34" rx="8" fill="#4A463E"/>
  <rect x="497" y="248" width="14" height="26" rx="7" fill="#15130F" opacity="0.85"/>
</g>
""",
)

# ---------------------------------------------------------------- 08 desk mat
add(
    "08-desk-mat",
    "PU 가죽 데스크 장패드 일러스트",
    f"""
<path d="M54 274 h 470 c 22 0 34 12 36 30 l 8 52 c 2 14-6 22-20 22 H 46 c-14 0-22-8-20-22 l 8-52 c 2-18 12-30 20-30 z" fill="#4B443B"/>
<path d="M54 274 h 470 c 22 0 34 12 36 30 l 8 52 c 2 14-6 22-20 22 H 46 c-14 0-22-8-20-22 l 8-52 c 2-18 12-30 20-30 z" fill="none" stroke="#6E6252" stroke-width="1.8"/>
<path d="M72 284 h 436 c 16 0 25 9 27 22 l 7 44 c 1 9-4 14-13 14 H 62 c-9 0-14-5-13-14 l 7-44 c 2-13 9-22 16-22 z" fill="none" stroke="#8C7E69" stroke-width="1.5" stroke-dasharray="8 7" opacity="0.85"/>
<path d="M74 278 h 434 c 18 0 26 10 28 24 l -4 10 c -150 14-330 14-482 0 l -4-10 c 2-14 8-24 28-24z" fill="#ffffff" opacity="0.05"/>
<g>
  <rect x="150" y="296" width="214" height="62" rx="10" fill="url(#ivory)" stroke="#C9BFAE" stroke-width="1.5"/>
  <g fill="#DFD6C6">
    <rect x="162" y="306" width="22" height="14" rx="3"/><rect x="188" y="306" width="22" height="14" rx="3"/>
    <rect x="214" y="306" width="22" height="14" rx="3"/><rect x="240" y="306" width="22" height="14" rx="3"/>
    <rect x="266" y="306" width="22" height="14" rx="3"/><rect x="292" y="306" width="22" height="14" rx="3"/>
    <rect x="318" y="306" width="36" height="14" rx="3"/>
    <rect x="170" y="326" width="28" height="14" rx="3"/><rect x="202" y="326" width="28" height="14" rx="3"/>
    <rect x="234" y="326" width="28" height="14" rx="3"/><rect x="266" y="326" width="28" height="14" rx="3"/>
    <rect x="298" y="326" width="28" height="14" rx="3"/><rect x="330" y="326" width="24" height="14" rx="3"/>
    <rect x="228" y="344" width="60" height="10" rx="3"/>
  </g>
</g>
<g>
  <path d="M404 344 c 0-20 14-32 32-32 s 32 12 32 32 c 0 16-13 26-32 26 s-32-10-32-26z" fill="url(#ivory)" stroke="#C9BFAE" stroke-width="1.5"/>
  <rect x="428" y="316" width="12" height="18" rx="6" fill="#DCD3C3"/>
</g>
<g>
  <ellipse cx="528" cy="330" rx="26" ry="10" fill="#2E2B26" opacity="0.25"/>
  <path d="M506 300 h 44 v 30 c 0 8-8 14-22 14 s-22-6-22-14 z" fill="{BRASS_L}"/>
  <path d="M506 300 h 44 v 6 h -44 z" fill="#E7D0AE"/>
  <path d="M550 306 c 12 0 12 18 0 18" stroke="{BRASS_L}" stroke-width="4" fill="none"/>
</g>
<rect x="368" y="300" width="6" height="46" rx="3" fill="{WALNUT}" opacity="0.75"/>
""",
)

# --------------------------------------------------------------- 09 3in1 stand
add(
    "09-manrep-3in1",
    "맥세이프 3in1 무선충전 거치대 일러스트",
    f"""
<rect x="176" y="292" width="292" height="24" rx="10" fill="{GRAPH}"/>
<rect x="176" y="292" width="292" height="7" rx="4" fill="{GRAPH_L}" opacity="0.85"/>
<rect x="314" y="200" width="14" height="94" fill="{GRAPH_L}"/>
<rect x="276" y="116" width="92" height="168" rx="14" fill="{INK}"/>
<rect x="283" y="123" width="78" height="154" rx="10" fill="#0F1113"/>
<rect x="283" y="123" width="78" height="154" rx="10" fill="url(#screen)" opacity="0.55"/>
<circle cx="322" cy="146" r="8" fill="{GRAPH_L}"/>
<circle cx="322" cy="248" r="6" fill="none" stroke="{BRASS_L}" stroke-width="1.8"/>
<path d="M328 268 c 24 0 44 4 52 12" stroke="{GRAPH_L}" stroke-width="9" fill="none" stroke-linecap="round"/>
<ellipse cx="392" cy="288" rx="38" ry="11" fill="{GRAPH_L}"/>
<ellipse cx="392" cy="286" rx="28" ry="8.5" fill="{BRASS_L}" opacity="0.3"/>
<g transform="rotate(-14 392 268)">
  <rect x="380" y="238" width="24" height="32" rx="8" fill="#2C2B28"/>
  <rect x="382" y="242" width="20" height="24" rx="6" fill="#4E5A62"/>
</g>
<ellipse cx="234" cy="288" rx="32" ry="10" fill="{GRAPH_L}"/>
<ellipse cx="234" cy="286" rx="22" ry="7" fill="{BRASS_L}" opacity="0.28"/>
<g fill="#2C2B28">
  <ellipse cx="234" cy="274" rx="15" ry="10"/>
  <rect x="227" y="258" width="14" height="14" rx="6"/>
</g>
<rect x="452" y="306" width="10" height="9" rx="3" fill="{GRAPH_L}"/>
""",
)

# --------------------------------------------------------------- 10 nuat 3in1
add(
    "10-nuat-3in1",
    "접이식 맥세이프 3in1 충전기 일러스트",
    f"""
<path d="M142 300 c 0-12 8-20 20-21 l 246-13 c 14-1 22 6 24 17 l 6 30 c 2 12-5 20-17 21 l -246 13 c-14 1-22-6-24-17 z" fill="#3B3A44"/>
<path d="M142 300 c 0-12 8-20 20-21 l 246-13 c 14-1 22 6 24 17 l 6 30 c 2 12-5 20-17 21 l -246 13 c-14 1-22-6-24-17 z" fill="none" stroke="#2A2932" stroke-width="1.6"/>
<path d="M150 296 c 0-9 6-15 16-16 l 240-12 c 11-1 17 5 19 13 l 3 12 c -96 12-192 18-278 16 z" fill="#4A4954" opacity="0.55"/>
<path d="M250 274 l 120-7 l 8 46 l -118 7 z" fill="#2C2B34"/>
<path d="M250 274 l 120-7 l 16-44 l -120 6 z" fill="#44434E"/>
<rect x="286" y="228" width="66" height="46" rx="7" fill="#0F1113" transform="rotate(-4 320 250)"/>
<circle cx="320" cy="250" r="14" fill="none" stroke="{BRASS_L}" stroke-width="2.2" opacity="0.9" transform="rotate(-4 320 250)"/>
<circle cx="232" cy="304" r="15" fill="#232229"/>
<circle cx="232" cy="304" r="10" fill="none" stroke="{BRASS}" stroke-width="1.8" opacity="0.75"/>
<circle cx="400" cy="292" r="17" fill="#232229"/>
<circle cx="400" cy="292" r="12" fill="none" stroke="{BRASS}" stroke-width="1.8" opacity="0.75"/>
<circle cx="400" cy="288" r="5" fill="{BRASS_L}" opacity="0.35"/>
<rect x="160" y="322" width="22" height="7" rx="3.5" fill="#1E1D24"/>
<path d="M156 306 c 40 6 100 4 150 0" stroke="#ffffff" stroke-width="1.2" opacity="0.08"/>
""",
)

# ---------------------------------------------------------------- 11 hub
add(
    "11-anker-hub",
    "USB-C 8in1 듀얼 디스플레이 허브 일러스트",
    f"""
<rect x="520" y="86" width="140" height="256" rx="12" fill="#C6C9CE"/>
<rect x="530" y="96" width="120" height="220" rx="6" fill="#3E4A55"/>
<rect x="530" y="96" width="120" height="60" fill="#ffffff" opacity="0.08"/>
<circle cx="590" cy="330" r="5" fill="#9BA0A7"/>
<path d="M520 176 h -52" stroke="#2E2E2E" stroke-width="4" stroke-linecap="round" opacity="0.5"/>
<path d="M466 168 c -4 22 4 30 20 34" stroke="#2E2E2E" stroke-width="7" fill="none" stroke-linecap="round"/>
<path d="M466 168 c -4 22 4 30 20 34" stroke="#585858" stroke-width="2.2" fill="none" stroke-dasharray="4 5"/>
<rect x="130" y="238" width="316" height="88" rx="20" fill="#4A4E55"/>
<rect x="130" y="238" width="316" height="18" rx="9" fill="#5C616A"/>
<rect x="140" y="245" width="296" height="6" rx="3" fill="#ffffff" opacity="0.16"/>
<rect x="130" y="306" width="316" height="20" rx="10" fill="#33363C"/>
<g>
  <rect x="156" y="268" width="34" height="20" rx="4" fill="#20232A"/>
  <rect x="200" y="271" width="26" height="14" rx="2.5" fill="#20232A"/>
  <rect x="232" y="271" width="26" height="14" rx="2.5" fill="#20232A"/>
  <rect x="264" y="274" width="22" height="10" rx="5" fill="#20232A"/>
  <rect x="292" y="274" width="22" height="10" rx="5" fill="#20232A"/>
  <rect x="320" y="266" width="18" height="24" rx="3" fill="#20232A"/>
  <rect x="344" y="266" width="18" height="24" rx="3" fill="#20232A"/>
  <rect x="372" y="271" width="26" height="14" rx="2.5" fill="#20232A"/>
  <rect x="404" y="271" width="26" height="14" rx="2.5" fill="#20232A"/>
</g>
<circle cx="424" cy="296" r="5" fill="{BRASS_L}" opacity="0.9"/>
<path d="M164 326 c 0 14 10 20 24 20" stroke="#2E2E2E" stroke-width="6" fill="none" stroke-linecap="round"/>
<ellipse cx="300" cy="344" rx="150" ry="9" fill="#8A7358" opacity="0.18"/>
""",
)

# ------------------------------------------------------------ 12 cable box
add(
    "12-cable-box",
    "멀티탭 케이블 정리함 일러스트",
    f"""
<path d="M128 244 h 300 l 62-32 H 190 z" fill="#FBF6EC"/>
<path d="M428 244 l 62-32 v 96 l -62 34 z" fill="#DDD2C0"/>
<path d="M128 244 h 300 v 98 c 0 6-4 10-10 10 H 138 c-6 0-10-4-10-10 z" fill="#F1E9DC"/>
<path d="M128 244 h 300 v 10 H 128 z" fill="#E2D7C5"/>
<path d="M428 244 l 62-32 v 96 l -62 34 z" fill="none" stroke="#C8BAA4" stroke-width="1.2"/>
<path d="M190 212 h 300" stroke="#C8BAA4" stroke-width="1.2" fill="none"/>
<rect x="428" y="276" width="14" height="26" rx="6" fill="#C0B4A0"/>
<path d="M436 288 c 40 6 56 26 52 52" stroke="#3A3A3A" stroke-width="5" fill="none" stroke-linecap="round"/>
<rect x="478" y="336" width="18" height="12" rx="4" fill="#3A3A3A"/>
<path d="M148 254 h 260" stroke="#ffffff" stroke-width="2" opacity="0.6"/>
<g fill="#CBBEA9">
  <circle cx="150" cy="330" r="6"/><circle cx="470" cy="342" r="6"/>
</g>
""",
)

# -------------------------------------------------------------- 13 pegboard
add(
    "13-pegboard",
    "무타공 클램프 타공판 수납 일러스트",
    f"""
<rect x="146" y="84" width="316" height="238" rx="10" fill="#EDE4D5"/>
<rect x="146" y="84" width="316" height="238" rx="10" fill="none" stroke="{WALNUT}" stroke-width="7"/>
<g fill="#C4B298">
""" + "".join(
        f'<circle cx="{x}" cy="{y}" r="3.4"/>'
        for x in range(178, 446, 26)
        for y in range(116, 292, 26)
    ) + f"""
</g>
<g>
  <path d="M198 190 v -14 c 0-30 22-44 32-44 s 32 14 32 44 v 14" stroke="#3E3A33" stroke-width="9" fill="none" stroke-linecap="round"/>
  <rect x="182" y="184" width="32" height="44" rx="14" fill="#3E3A33"/>
  <rect x="246" y="184" width="32" height="44" rx="14" fill="#3E3A33"/>
  <rect x="188" y="192" width="20" height="28" rx="10" fill="#5E594F" opacity="0.45"/>
  <rect x="252" y="192" width="20" height="28" rx="10" fill="#5E594F" opacity="0.45"/>
</g>
<rect x="300" y="176" width="132" height="10" rx="4" fill="{WALNUT_L}"/>
<rect x="318" y="140" width="34" height="38" rx="6" fill="#B6BFA9"/>
<path d="M335 142 c -12 0-18 8-18 18 c 0 10 8 16 18 16 c 10 0 18-6 18-16 c 0-10-6-18-18-18z" fill="{SAGE}"/>
<rect x="352" y="152" width="4" height="26" fill="#8C7A5E"/>
<path d="M352 152 c 14-10 24-4 26 4 c-10 6-20 6-26 2z" fill="#7C8471"/>
<g>
  <rect x="196" y="232" width="132" height="34" rx="6" fill="url(#ivory)" stroke="#CDC3B2"/>
  <g fill="#D8CFBF">
    <rect x="205" y="240" width="14" height="18" rx="2"/><rect x="223" y="240" width="14" height="18" rx="2"/>
    <rect x="241" y="240" width="14" height="18" rx="2"/><rect x="259" y="240" width="14" height="18" rx="2"/>
    <rect x="277" y="240" width="14" height="18" rx="2"/><rect x="295" y="240" width="20" height="18" rx="2"/>
  </g>
  <path d="M206 232 c 0-8 6-12 14-12 h 100 c 8 0 14 4 14 12" stroke="#CDC3B2" stroke-width="3" fill="none"/>
</g>
<path d="M300 206 v 26" stroke="#9A8C74" stroke-width="4"/>
<rect x="326" y="292" width="60" height="30" rx="6" fill="{WALNUT}" opacity="0.9"/>
<path d="M146 322 h 316 v 26 h -316 z" fill="{WALNUT_D}"/>
<path d="M146 322 h 316 v 6 h -316 z" fill="{WALNUT_L}"/>
""",
)

# ---------------------------------------------------------------- 14 shelf
add(
    "14-woodwell-shelf",
    "서랍형 듀얼 모니터 선반 일러스트",
    f"""
<rect x="126" y="184" width="388" height="16" rx="4" fill="url(#wood_t)"/>
<rect x="126" y="184" width="388" height="5" rx="2" fill="#D9B58C" opacity="0.9"/>
<rect x="126" y="200" width="16" height="140" fill="url(#wood)"/>
<rect x="498" y="200" width="16" height="140" fill="{WALNUT_D}"/>
<rect x="142" y="228" width="356" height="14" rx="3" fill="{WALNUT_L}" opacity="0.55"/>
<g>
  <rect x="142" y="248" width="356" height="44" rx="4" fill="url(#wood_t)"/>
  <rect x="142" y="248" width="356" height="4" fill="#D9B58C" opacity="0.8"/>
  <rect x="298" y="258" width="44" height="7" rx="3.5" fill="#6B4B33"/>
  <rect x="142" y="298" width="356" height="42" rx="4" fill="url(#wood)"/>
  <rect x="298" y="308" width="44" height="7" rx="3.5" fill="#5C4029"/>
</g>
<rect x="126" y="340" width="388" height="10" rx="3" fill="{WALNUT_D}"/>
<rect x="160" y="96" width="140" height="88" rx="6" fill="{INK2}"/>
<rect x="166" y="102" width="128" height="76" rx="3" fill="url(#screen)"/>
<rect x="214" y="176" width="32" height="8" fill="{INK2}"/>
<rect x="340" y="96" width="140" height="88" rx="6" fill="{INK2}"/>
<rect x="346" y="102" width="128" height="76" rx="3" fill="url(#screen)"/>
<rect x="394" y="176" width="32" height="8" fill="{INK2}"/>
<path d="M160 96 h 140" stroke="#ffffff" stroke-width="1.6" opacity="0.12"/>
""",
)

# ---------------------------------------------------------------- 15 clock
add(
    "15-led-clock",
    "LED 탁상 시계 일러스트",
    f"""
<ellipse cx="320" cy="300" rx="120" ry="70" fill="url(#warm)" opacity="0.5"/>
<path d="M232 200 l 48-28 h 176 l -48 28 z" fill="#3A3940"/>
<path d="M408 200 l 48-28 v 118 l -48 30 z" fill="#1B1A1E"/>
<rect x="232" y="200" width="176" height="120" rx="6" fill="#26252B"/>
<rect x="240" y="208" width="160" height="104" rx="4" fill="#141418"/>
<text x="320" y="278" font-family="'Courier New',monospace" font-size="54" font-weight="700" letter-spacing="2" text-anchor="middle" fill="#F8C97F">21:04</text>
<circle cx="320" cy="292" r="3" fill="#C4715C" opacity="0.85"/>
<rect x="232" y="312" width="176" height="8" rx="4" fill="#33323A"/>
""",
)

# --------------------------------------------------------------- 16 pomodoro
add(
    "16-pomodoro",
    "무소음 뽀모도로 타이머 일러스트",
    f"""
<circle cx="320" cy="248" r="104" fill="{WALNUT}" opacity="0.25"/>
<circle cx="320" cy="248" r="96" fill="#E8DCC7"/>
<circle cx="320" cy="248" r="96" fill="none" stroke="#C9B79C" stroke-width="2"/>
<circle cx="320" cy="248" r="82" fill="{CREAM}"/>
<path d="M320 248 L320 166 A82 82 0 0 1 396 226 Z" fill="{TERRA}" opacity="0.85"/>
<g stroke="#B3A288" stroke-width="2">
  <line x1="320" y1="172" x2="320" y2="180"/><line x1="320" y1="316" x2="320" y2="324"/>
  <line x1="244" y1="248" x2="252" y2="248"/><line x1="388" y1="248" x2="396" y2="248"/>
  <line x1="266" y1="194" x2="272" y2="200"/><line x1="368" y1="296" x2="374" y2="302"/>
  <line x1="266" y1="302" x2="272" y2="296"/><line x1="368" y1="200" x2="374" y2="194"/>
</g>
<line x1="320" y1="248" x2="320" y2="186" stroke="{INK}" stroke-width="3.4" stroke-linecap="round"/>
<circle cx="320" cy="248" r="9" fill="{BRASS}"/>
<circle cx="320" cy="248" r="4" fill="{CREAM}"/>
<rect x="306" y="140" width="28" height="16" rx="5" fill="{GRAPH}"/>
<rect x="296" y="336" width="16" height="14" rx="5" fill="#B9A88D"/>
<rect x="328" y="336" width="16" height="14" rx="5" fill="#B9A88D"/>
""",
)

# ---------------------------------------------------------------- 17 toast
add(
    "17-toast-lamp",
    "토스트 모양 LED 무드등 일러스트",
    f"""
<ellipse cx="320" cy="262" rx="186" ry="120" fill="url(#warm)" opacity="0.6"/>
<path d="M226 326
  C 206 326 196 308 203 289
  C 209 273 217 267 217 252
  C 217 222 240 204 266 209
  C 276 188 302 179 322 187
  C 344 179 370 188 380 209
  C 407 204 431 222 431 252
  C 431 267 439 273 445 289
  C 452 308 442 326 422 326 Z" fill="#EBC898"/>
<path d="M226 326
  C 206 326 196 308 203 289
  C 209 273 217 267 217 252
  C 217 222 240 204 266 209
  C 276 188 302 179 322 187
  C 344 179 370 188 380 209
  C 407 204 431 222 431 252
  C 431 267 439 273 445 289
  C 452 308 442 326 422 326 Z" fill="none" stroke="#C08F5C" stroke-width="5.5"/>
<path d="M250 246 c 10-18 28-26 46-24" stroke="#FFF6E2" stroke-width="7" fill="none" stroke-linecap="round" opacity="0.85"/>
<path d="M232 298 c 34 10 128 12 180 2" stroke="#C79A66" stroke-width="2.4" fill="none" opacity="0.45"/>
<g>
  <rect x="446" y="242" width="14" height="74" rx="7" fill="{GRAPH}"/>
  <rect x="440" y="228" width="26" height="12" rx="6" fill="{GRAPH_L}"/>
  <circle cx="453" cy="262" r="11" fill="{BRASS}"/>
  <circle cx="453" cy="262" r="4.5" fill="{BRASS_L}"/>
</g>
""",
)

# --------------------------------------------------------------- 18 sunrise
add(
    "18-muas-sunrise",
    "선라이즈 무선충전 스피커 무드등 일러스트",
    f"""
<clipPath id="face"><rect x="236" y="154" width="160" height="170" rx="22"/></clipPath>
<ellipse cx="318" cy="250" rx="180" ry="140" fill="url(#warm)" opacity="0.5"/>
<rect x="228" y="146" width="176" height="186" rx="26" fill="#37363D"/>
<rect x="236" y="154" width="160" height="170" rx="22" fill="#26252B"/>
<g clip-path="url(#face)">
  <circle cx="316" cy="276" r="58" fill="url(#sun)"/>
  <g stroke="#F7D3A0" stroke-width="2" opacity="0.35">
    <line x1="316" y1="196" x2="316" y2="182"/><line x1="380" y1="276" x2="396" y2="276"/>
    <line x1="252" y1="276" x2="236" y2="276"/><line x1="270" y1="222" x2="260" y2="212"/>
    <line x1="362" y1="222" x2="372" y2="212"/>
  </g>
  <rect x="236" y="276" width="160" height="48" fill="#1E1D23"/>
</g>
<path d="M236 276 h 160" stroke="#3A3942" stroke-width="2.5"/>
<text x="316" y="306" font-family="'Courier New',monospace" font-size="19" letter-spacing="3" text-anchor="middle" fill="#E7C79C">07:20</text>
<ellipse cx="316" cy="336" rx="94" ry="10" fill="#2A2930"/>
<g transform="rotate(-8 466 262)">
  <rect x="430" y="196" width="72" height="126" rx="12" fill="{INK}"/>
  <rect x="435" y="201" width="62" height="116" rx="8" fill="#0F1113"/>
  <rect x="435" y="201" width="62" height="116" rx="8" fill="url(#screen)" opacity="0.45"/>
  <circle cx="466" cy="238" r="11" fill="none" stroke="{BRASS_L}" stroke-width="1.6" opacity="0.55"/>
</g>
<path d="M438 214 c -18-8 -34-2 -36 12" stroke="#2B2A30" stroke-width="4" fill="none" opacity="0.4"/>
""",
)

# --------------------------------------------------------------- 19 speaker
add(
    "19-axto-speaker",
    "우드 원목 블루투스 스피커 일러스트",
    f"""
<path d="M172 214 l 44-26 h 232 l 24 26 z" fill="url(#wood_t)"/>
<rect x="172" y="214" width="276" height="126" rx="10" fill="url(#wood)"/>
<rect x="448" y="214" width="24" height="126" rx="6" fill="{WALNUT_D}"/>
<rect x="172" y="214" width="276" height="8" rx="4" fill="#D3AC81" opacity="0.75"/>
<rect x="206" y="238" width="150" height="80" rx="8" fill="url(#grille)"/>
<g fill="#4E3C2A" opacity="0.55">
""" + "".join(
        f'<circle cx="{x}" cy="{y}" r="3.2"/>'
        for x in range(216, 352, 14)
        for y in range(248, 314, 13)
    ) + f"""
</g>
<circle cx="400" cy="262" r="17" fill="{WALNUT_D}"/>
<circle cx="400" cy="262" r="17" fill="none" stroke="#C9A276" stroke-width="1.6"/>
<circle cx="400" cy="262" r="4" fill="{BRASS_L}"/>
<circle cx="400" cy="300" r="10" fill="{WALNUT_D}"/>
<circle cx="400" cy="300" r="10" fill="none" stroke="#C9A276" stroke-width="1.2"/>
<rect x="206" y="322" width="42" height="6" rx="3" fill="#4E3C2A" opacity="0.4"/>
<path d="M190 340 h 260" stroke="#5C4029" stroke-width="3" opacity="0.25"/>
""",
)

# -------------------------------------------------------------- 20 ring light
add(
    "20-ringlight",
    "탁상용 링라이트 거치대 세트 일러스트",
    f"""
<circle cx="300" cy="208" r="128" fill="url(#warm)" opacity="0.55"/>
<circle cx="300" cy="208" r="100" fill="none" stroke="#F3E2C6" stroke-width="34"/>
<circle cx="300" cy="208" r="100" fill="none" stroke="#E4C39A" stroke-width="34" stroke-opacity="0.55"/>
<circle cx="300" cy="208" r="83" fill="none" stroke="#FFF6E4" stroke-width="1.4" opacity="0.85"/>
<circle cx="300" cy="208" r="117" fill="none" stroke="#C9A87C" stroke-width="1.4" opacity="0.7"/>
<rect x="286" y="176" width="30" height="60" rx="7" fill="{INK}"/>
<rect x="290" y="180" width="22" height="52" rx="4" fill="url(#screen)"/>
<rect x="292" y="156" width="18" height="24" rx="5" fill="#3A3833"/>
<rect x="294" y="300" width="12" height="40" rx="5" fill="url(#metal_d)"/>
<path d="M240 344 h 120" stroke="{GRAPH}" stroke-width="8" stroke-linecap="round"/>
<circle cx="300" cy="342" r="9" fill="{GRAPH_L}"/>
<path d="M254 344 l -14 12 h 40 z" fill="{GRAPH}" opacity="0.6"/>
""",
)


# ------------------------------------------------------------ 21 ditoo pro
add(
    "21-ditoo-pro",
    "픽셀아트 미니 블루투스 스피커 일러스트",
    f"""
<rect x="196" y="112" width="248" height="220" rx="34" fill="url(#ivory)" stroke="#C9BFAE" stroke-width="2"/>
<rect x="224" y="136" width="192" height="120" rx="16" fill="url(#screen)"/>
""" + "".join(
        f'<rect x="{px}" y="{py}" width="18" height="18" rx="3" fill="{c}" opacity="0.92"/>'
        for (i, row) in enumerate([
            "..YY..PP..GG..",
            ".YY..PP..GG...",
            "..PP..GG..YY..",
            ".PP..GG..YY..B",
        ])
        for (j, ch) in enumerate(row)
        for c in [{"Y": "#F6D37A", "P": "#E9A6B8", "G": "#9BD3C4", "B": "#A9B6E8"}.get(ch, "")]
        if ch != "."
        for px in [236 + j * 13]
        for py in [150 + i * 24]
    ) + f"""
<rect x="224" y="268" width="192" height="46" rx="12" fill="#EFE7D8" stroke="#D7CDBC" stroke-width="1.5"/>
<rect x="236" y="278" width="26" height="26" rx="7" fill="#F6D37A"/>
<rect x="268" y="278" width="26" height="26" rx="7" fill="#9BD3C4"/>
<rect x="300" y="278" width="26" height="26" rx="7" fill="#E9A6B8"/>
<rect x="332" y="278" width="26" height="26" rx="7" fill="#A9B6E8"/>
<circle cx="396" cy="291" r="15" fill="{GRAPH}"/>
<circle cx="396" cy="291" r="6" fill="{BRASS_L}"/>
""",
)

# -------------------------------------------------------- 22 aurora speaker
add(
    "22-aurora-speaker",
    "턴테이블 모양 오로라 무드 스피커 일러스트",
    f"""
<ellipse cx="320" cy="250" rx="190" ry="96" fill="url(#warm)" opacity="0.55"/>
<path d="M198 214 L 430 180 L 442 196 L 210 238 Z" fill="#F7E6EC" fill-opacity="0.75" stroke="#DFBBC9" stroke-width="2"/>
<rect x="186" y="236" width="268" height="108" rx="16" fill="#F2C7D3" stroke="#DFA8B8" stroke-width="2"/>
<rect x="186" y="236" width="268" height="14" rx="7" fill="#FBE3EA" opacity="0.9"/>
<circle cx="320" cy="292" r="44" fill="#FBE3EA" stroke="#E3B2C2" stroke-width="2"/>
<circle cx="320" cy="292" r="26" fill="none" stroke="#E3B2C2" stroke-width="2"/>
<circle cx="320" cy="292" r="7" fill="{BRASS_L}"/>
<g fill="#FFFFFF" opacity="0.85">
  <circle cx="238" cy="268" r="4"/><circle cx="256" cy="316" r="3"/>
  <circle cx="404" cy="270" r="4"/><circle cx="418" cy="312" r="3"/>
</g>
<rect x="418" y="256" width="22" height="22" rx="6" fill="#E3B2C2"/>
""",
)

# ------------------------------------------------------------ 23 actto b303
add(
    "23-actto-b303",
    "아이보리 레트로 텐키리스 키보드 일러스트",
    f"""
<rect x="116" y="206" width="408" height="150" rx="20" fill="#F7F0DE" stroke="#D8CBAE" stroke-width="2"/>
<rect x="116" y="206" width="408" height="14" rx="7" fill="#FCF7EA"/>
""" + "".join(
        f'<circle cx="{x}" cy="{y}" r="9.5" fill="#FFFDF6" stroke="#D8CBAE" stroke-width="1.6"/>'
        for y in [242, 270, 298, 326]
        for x in range(140, 508, 24)
    ) + f"""
<rect x="234" y="336" width="168" height="14" rx="7" fill="#FFFDF6" stroke="#D8CBAE" stroke-width="1.6"/>
<rect x="152" y="194" width="336" height="16" rx="8" fill="#EDE3CB" stroke="#D8CBAE" stroke-width="1.5"/>
""",
)

# ------------------------------------------------------------ 24 actto btk03
add(
    "24-actto-btk03",
    "퍼플 레트로 미니 텐키리스 키보드 일러스트",
    f"""
<rect x="116" y="206" width="408" height="150" rx="26" fill="#CDBBE3" stroke="#A992C9" stroke-width="2"/>
<rect x="116" y="206" width="408" height="14" rx="7" fill="#E2D6F1"/>
""" + "".join(
        f'<circle cx="{x}" cy="{y}" r="9.5" fill="#FBF7FF" stroke="#B9A5D6" stroke-width="1.6"/>'
        for y in [242, 270, 298, 326]
        for x in range(140, 508, 24)
    ) + f"""
<rect x="234" y="336" width="168" height="14" rx="7" fill="#FBF7FF" stroke="#B9A5D6" stroke-width="1.6"/>
""",
)

# -------------------------------------------------------- 25 cloud palmrest
add(
    "25-cloud-palmrest",
    "구름 모양 팜레스트 세트 일러스트",
    f"""
<g fill="#FBF8F2" stroke="#D7D0C4" stroke-width="2">
  <circle cx="214" cy="182" r="58"/><circle cx="300" cy="156" r="66"/>
  <circle cx="388" cy="184" r="56"/><circle cx="262" cy="214" r="48"/>
  <circle cx="342" cy="216" r="48"/>
</g>
<rect x="180" y="212" width="250" height="46" rx="23" fill="#FBF8F2" stroke="#D7D0C4" stroke-width="2"/>
<g fill="#FBF8F2" stroke="#D7D0C4" stroke-width="2">
  <circle cx="462" cy="296" r="22"/><circle cx="494" cy="288" r="24"/><circle cx="522" cy="300" r="20"/>
</g>
<rect x="448" y="300" width="88" height="26" rx="13" fill="#FBF8F2" stroke="#D7D0C4" stroke-width="2"/>
<rect x="182" y="262" width="246" height="24" rx="12" fill="#EFE9DD"/>
""",
)

# --------------------------------------------------------- 26 mug warmer
add(
    "26-mug-warmer",
    "화이트 스마트 머그 워머 일러스트",
    f"""
<ellipse cx="320" cy="214" rx="110" ry="34" fill="url(#warm)" opacity="0.5"/>
<path d="M282 142 c -10 -18 10 -26 0 -44" stroke="#D9CDBB" stroke-width="6" fill="none" stroke-linecap="round"/>
<path d="M318 138 c -10 -18 10 -26 0 -44" stroke="#D9CDBB" stroke-width="6" fill="none" stroke-linecap="round"/>
<path d="M354 142 c -10 -18 10 -26 0 -44" stroke="#D9CDBB" stroke-width="6" fill="none" stroke-linecap="round"/>
<path d="M240 196 h 160 v 44 c 0 30 -26 46 -80 46 s -80 -16 -80 -46 z" fill="url(#ivory)" stroke="#C9BFAE" stroke-width="2"/>
<ellipse cx="320" cy="196" rx="80" ry="24" fill="#FBF6EC" stroke="#C9BFAE" stroke-width="2"/>
<ellipse cx="320" cy="198" rx="66" ry="17" fill="#6B4B33"/>
<ellipse cx="320" cy="292" rx="150" ry="44" fill="#F3EEE4" stroke="#CFC6B5" stroke-width="2"/>
<ellipse cx="320" cy="284" rx="112" ry="30" fill="#2E2C29"/>
<circle cx="320" cy="284" r="20" fill="none" stroke="#8A8172" stroke-width="2"/>
<circle cx="196" cy="306" r="9" fill="{BRASS}"/>
""",
)

# --------------------------------------------------- 27 mist humidifier
add(
    "27-mist-humidifier",
    "USB 무드등 미니 가습기 일러스트",
    f"""
<ellipse cx="320" cy="220" rx="120" ry="90" fill="url(#warm)" opacity="0.5"/>
<path d="M300 168 c -26 -18 12 -34 -6 -58" stroke="#CFE0E8" stroke-width="7" fill="none" stroke-linecap="round"/>
<path d="M344 162 c -20 -14 10 -26 -4 -44" stroke="#CFE0E8" stroke-width="6" fill="none" stroke-linecap="round"/>
<rect x="236" y="186" width="168" height="150" rx="34" fill="url(#ivory)" stroke="#C9BFAE" stroke-width="2"/>
<ellipse cx="320" cy="188" rx="84" ry="22" fill="#F7F1E5" stroke="#C9BFAE" stroke-width="2"/>
<circle cx="320" cy="188" r="9" fill="{GRAPH_L}"/>
<rect x="254" y="236" width="132" height="66" rx="18" fill="#FFE6C4" opacity="0.8"/>
<circle cx="320" cy="304" r="7" fill="{BRASS_L}"/>
""",
)

# --------------------------------------------------- 28 butter desk cleaner
add(
    "28-butter-cleaner",
    "버터패밀리 데스크 먼지 청소기 일러스트",
    f"""
<rect x="212" y="152" width="216" height="196" rx="40" fill="#BFE3F2" stroke="#93C6DF" stroke-width="2"/>
<ellipse cx="320" cy="160" rx="108" ry="34" fill="#D6EFF9" stroke="#93C6DF" stroke-width="2"/>
<circle cx="276" cy="104" r="26" fill="#F6C9D6"/>
<circle cx="320" cy="94" r="28" fill="#F8E08A"/>
<circle cx="362" cy="108" r="24" fill="#FBF6EC"/>
<circle cx="276" cy="106" r="4" fill="{INK}"/><circle cx="320" cy="96" r="4" fill="{INK}"/><circle cx="362" cy="110" r="4" fill="{INK}"/>
<rect x="236" y="250" width="168" height="16" rx="8" fill="#8FC6DF" opacity="0.7"/>
<rect x="252" y="300" width="48" height="24" rx="12" fill="#8FC6DF"/>
<rect x="340" y="300" width="48" height="24" rx="12" fill="#8FC6DF"/>
""",
)

# ------------------------------------------------------ 29 memo board
add(
    "29-memo-board",
    "아이보리 자석 메모 보드 일러스트",
    f"""
<rect x="196" y="96" width="248" height="296" rx="26" fill="#FBF7EE" stroke="#CFC6B5" stroke-width="2"/>
<rect x="212" y="112" width="216" height="264" rx="18" fill="#FFFDF8" stroke="#E1D9C9" stroke-width="1.5"/>
<rect x="232" y="138" width="92" height="68" rx="6" fill="#F6E3B4" transform="rotate(-4 278 172)"/>
<rect x="340" y="156" width="68" height="52" rx="6" fill="#BFDCE6" transform="rotate(5 374 182)"/>
<rect x="240" y="236" width="112" height="16" rx="8" fill="#E8E0D0"/>
<rect x="240" y="264" width="86" height="16" rx="8" fill="#E8E0D0"/>
<rect x="240" y="292" width="124" height="16" rx="8" fill="#E8E0D0"/>
<circle cx="316" cy="138" r="8" fill="{TERRA}"/>
<circle cx="404" cy="232" r="9" fill="{BRASS}"/>
<circle cx="356" cy="300" r="8" fill="{SAGE}"/>
""",
)

# ------------------------------------------------ 30 animal cable holder
add(
    "30-animal-cable-holder",
    "동물 모양 케이블 홀더 3개입 일러스트",
    f"""
<g>
  <circle cx="176" cy="176" r="44" fill="#FBF6EC" stroke="#CFC6B5" stroke-width="2"/>
  <circle cx="150" cy="134" r="16" fill="#FBF6EC" stroke="#CFC6B5" stroke-width="2"/>
  <circle cx="202" cy="134" r="16" fill="#FBF6EC" stroke="#CFC6B5" stroke-width="2"/>
  <circle cx="164" cy="176" r="5" fill="{INK}"/><circle cx="190" cy="176" r="5" fill="{INK}"/>
  <circle cx="178" cy="192" r="5" fill="#D9A0A0"/>
</g>
<g>
  <circle cx="320" cy="196" r="46" fill="#B07A52" stroke="#8F623F" stroke-width="2"/>
  <circle cx="292" cy="154" r="17" fill="#B07A52" stroke="#8F623F" stroke-width="2"/>
  <circle cx="348" cy="154" r="17" fill="#B07A52" stroke="#8F623F" stroke-width="2"/>
  <circle cx="306" cy="196" r="5" fill="{CREAM}"/><circle cx="334" cy="196" r="5" fill="{CREAM}"/>
  <ellipse cx="320" cy="214" rx="12" ry="8" fill="{CREAM}"/>
</g>
<g>
  <circle cx="464" cy="176" r="44" fill="#F3F1EC" stroke="#C9C3B8" stroke-width="2"/>
  <circle cx="438" cy="134" r="16" fill="{INK}"/><circle cx="490" cy="134" r="16" fill="{INK}"/>
  <ellipse cx="446" cy="176" rx="12" ry="14" fill="{INK}"/><ellipse cx="482" cy="176" rx="12" ry="14" fill="{INK}"/>
  <circle cx="446" cy="174" r="4" fill="{CREAM}"/><circle cx="482" cy="174" r="4" fill="{CREAM}"/>
  <ellipse cx="464" cy="206" rx="8" ry="5" fill="{INK}"/>
</g>
<path d="M120 282 h 400" stroke="#5C564C" stroke-width="5" stroke-linecap="round" opacity="0.55"/>
<rect x="150" y="268" width="44" height="30" rx="10" fill="#FBF6EC" stroke="#CFC6B5" stroke-width="2"/>
<rect x="298" y="268" width="44" height="30" rx="10" fill="#B07A52" stroke="#8F623F" stroke-width="2"/>
<rect x="446" y="268" width="44" height="30" rx="10" fill="#F3F1EC" stroke="#C9C3B8" stroke-width="2"/>
""",
)


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, svg in FILES.items():
        path = os.path.join(OUT, name + ".svg")
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg)
    print(f"wrote {len(FILES)} plates to {os.path.abspath(OUT)}")


if __name__ == "__main__":
    main()
