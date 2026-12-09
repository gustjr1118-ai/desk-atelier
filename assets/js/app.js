/* ============================================================
   DESK ATELIER — app v2
   data → render → filter/search (sheet) → detail (bottom sheet)
   ============================================================ */
(() => {
  "use strict";

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const finePointer = window.matchMedia("(hover: hover) and (pointer: fine)").matches;

  const won = (n) => Number(n).toLocaleString("ko-KR");
  const priceText = (n) => `${won(n)}원`;
  const esc = (str) =>
    String(str).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  let DATA = null;
  let products = [];
  let byId = new Map();
  let catById = new Map();
  let seqById = new Map();

  const state = { cat: "all", price: "all", q: "", sort: "curated" };

  /* ---------------------------------------------------------- image (실물 사진 ⇄ 일러스트 폴백) */
  // products.json 의 "image" 는 실물 사진, "plate" 는 편집 일러스트.
  // image 가 비었거나 로드에 실패하면 plate 로 자연스럽게 넘어갑니다.
  const photoOf = (p) => (typeof p.image === "string" && p.image.trim() ? p.image.trim() : "");
  const plateOf = (p) => (typeof p.plate === "string" && p.plate.trim() ? p.plate.trim() : "");

  function mediaTag(p, { alt = "", cls = "", priority = false } = {}) {
    const photo = photoOf(p);
    const plate = plateOf(p);
    const src = photo || plate;
    const isPhoto = Boolean(photo);
    return `<img class="${cls} ${isPhoto ? "is-photo" : "is-plate"}" src="${esc(src)}"
        ${plate ? `data-plate="${esc(plate)}"` : ""}
        alt="${esc(alt)}" ${priority ? 'fetchpriority="high"' : 'loading="lazy"'} decoding="async">`;
  }

  // 로드 실패 시 일러스트로 폴백 (error 는 버블링하지 않으므로 캡처 단계에서 처리)
  document.addEventListener(
    "error",
    (e) => {
      const img = e.target;
      if (!(img instanceof HTMLImageElement)) return;
      const plate = img.dataset.plate;
      if (!plate || img.dataset.fallback === "1") return;
      if (img.getAttribute("src") === plate) return;
      img.dataset.fallback = "1";
      img.src = plate;
      img.classList.remove("is-photo");
      img.classList.add("is-plate");
    },
    true
  );

  /* ---------------------------------------------------------- data */
  async function loadData() {
    const embedded = window.__DESK_ATELIER_PRODUCTS__;
    if (location.protocol === "file:" && embedded && embedded.products && embedded.products.length) {
      return embedded;
    }
    try {
      const res = await fetch("data/products.json", { cache: "no-store" });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const json = await res.json();
      if (!json || !Array.isArray(json.products) || !json.products.length) throw new Error("empty");
      return json;
    } catch (err) {
      if (embedded && Array.isArray(embedded.products) && embedded.products.length) {
        console.info("[DESK ATELIER] fetch를 사용할 수 없어 내장 데이터로 렌더링합니다.", err.message);
        return embedded;
      }
      throw err;
    }
  }

  /* ---------------------------------------------------------- render: category tabs */
  function renderCats() {
    const tabs = $("#catTabs");
    const counts = new Map();
    products.forEach((p) => counts.set(p.category, (counts.get(p.category) || 0) + 1));

    const items = [{ id: "all", label: "전체", n: products.length }].concat(
      DATA.categories.map((c) => ({ id: c.id, label: c.label, n: counts.get(c.id) || 0 }))
    );

    tabs.innerHTML = items
      .map(
        (c) => `<button class="cat${c.id === "all" ? " is-active" : ""}" type="button" role="tab"
          aria-selected="${c.id === "all"}" data-cat="${c.id}">${esc(c.label)}<sup>${String(c.n).padStart(2, "0")}</sup></button>`
      )
      .join("");
  }

  /* ---------------------------------------------------------- render: hero picks */
  function renderHeroPicks() {
    const wrap = $("#heroPicks");
    const ids = (DATA.meta && DATA.meta.heroPicks) || [];
    let picks = ids.map((id) => byId.get(id)).filter(Boolean);
    if (!picks.length) picks = products.filter((p) => p.badge).slice(0, 4);
    if (!picks.length) picks = products.slice(0, 4);

    wrap.innerHTML = picks
      .map(
        (p, i) => `<button class="pick" type="button" data-open="${esc(p.id)}" aria-label="${esc(p.name)} 상세 보기">
          <span class="pick__media">
            ${mediaTag(p, { alt: photoOf(p) ? p.name : `${p.name} 일러스트`, priority: i === 0 })}
            ${p.category && catById.get(p.category) ? `<span class="pick__tag${p.badge === "BEST" ? " pick__tag--best" : ""}">${esc(p.badge || "PICK")}</span>` : ""}
          </span>
          <span class="pick__brand">${esc(p.brand)}</span>
          <span class="pick__name">${esc(p.name)}</span>
          <span class="pick__price">${won(p.price)}원</span>
        </button>`
      )
      .join("");
  }

  /* ---------------------------------------------------------- render: products */
  function cardHTML(p) {
    const cat = catById.get(p.category);
    const no = String(seqById.get(p.id)).padStart(2, "0");
    const isBest = String(p.badge || "").toUpperCase().includes("BEST");
    return `<article class="card" data-id="${esc(p.id)}" tabindex="0" role="button"
        aria-label="${esc(p.name)} 상세 보기">
      <div class="card__media">
        ${mediaTag(p, { alt: photoOf(p) ? p.name : `${p.name} 일러스트` })}
        ${p.badge ? `<span class="card__badge${isBest ? " card__badge--best" : ""}">${esc(p.badge)}</span>` : ""}
        <span class="card__no">NO.${no}</span>
        <span class="card__view">자세히 보기</span>
      </div>
      <div class="card__body">
        <span class="card__cat">${esc(cat ? cat.en : "")}</span>
        <h3 class="card__name">${esc(p.name)}</h3>
        <p class="card__tag">${esc(p.tagline)}</p>
        <div class="card__foot">
          <span class="card__price">${won(p.price)}<small>원</small></span>
          <span class="card__arrow" aria-hidden="true">
            <svg viewBox="0 0 24 24"><path d="M5 12h13M12 6l6 6-6 6"/></svg>
          </span>
        </div>
      </div>
    </article>`;
  }

  function renderGrid() {
    $("#productGrid").innerHTML = products.map(cardHTML).join("");
  }

  /* ---------------------------------------------------------- render: setups */
  function renderSetups() {
    const wrap = $("#setupList");
    wrap.innerHTML = DATA.bundles
      .map((b) => {
        const items = b.items.map((id) => byId.get(id)).filter(Boolean);
        const total = items.reduce((s, p) => s + p.price, 0);
        return `<article class="setup">
          <div class="setup__head">
            <span class="setup__label">SETUP ${b.no}</span>
            <span class="setup__count">${items.length} pieces</span>
          </div>
          <h3 class="setup__name">${esc(b.name)}</h3>
          <p class="setup__sub">${esc(b.subtitle)}</p>
          <div class="setup__thumbs" aria-hidden="true">
            ${items.map((p) => `<div class="setup__thumb">${mediaTag(p, {})}</div>`).join("")}
          </div>
          <ul class="setup__list">
            ${items
              .map(
                (p) => `<li><button class="setup__item" type="button" data-open="${esc(p.id)}">
                  <span>${esc(p.name)}</span><b>${won(p.price)}원</b></button></li>`
              )
              .join("")}
          </ul>
          <dl class="setup__total">
            <dt>합계</dt><dd>${won(total)}원</dd>
          </dl>
          <p class="setup__note">${esc(b.note)}</p>
        </article>`;
      })
      .join("");
  }

  /* ---------------------------------------------------------- render: pins */
  const PINS = [
    { id: "xiaomi-mijia-1s", x: 59.6, y: 34.9, label: "모니터 라이트바" },
    { id: "camel-ca1", x: 81.9, y: 66.2, label: "모니터암" },
    { id: "logitech-pebble2", x: 55.8, y: 83.6, label: "키보드·마우스" },
    { id: "manrep-3in1", x: 90.4, y: 69.9, label: "3in1 충전기", edge: "right" },
    { id: "clamp-pegboard", x: 22.5, y: 38.4, label: "타공판" },
    { id: "toast-mood-light", x: 34.2, y: 74.9, label: "무드등" }
  ];

  function renderPins() {
    const wrap = $("#pins");
    if (!wrap) return;
    wrap.innerHTML = PINS.map((pin, i) => {
      const p = byId.get(pin.id);
      if (!p) return "";
      return `<button class="pin" type="button" data-open="${esc(p.id)}"
          style="--x:${pin.x}%;--y:${pin.y}%;--pd:${(i * 0.4).toFixed(1)}s"
          ${pin.edge ? `data-edge="${pin.edge}"` : ""}
          aria-label="${esc(pin.label)} — ${esc(p.name)} 상세 보기">
        <span class="pin__card" aria-hidden="true">
          ${mediaTag(p, {})}
          <span><b>${esc(p.name)}</b><span>${won(p.price)}원</span></span>
        </span>
      </button>`;
    }).join("");
  }

  /* ---------------------------------------------------------- accordion */
  const GUIDE = [
    {
      t: "스크린바는 '색온도'부터 정합니다",
      b: `<p>밤에 오래 앉는 사람이라면 <strong>2700K</strong>의 따뜻한 빛이, 문서와 도면을 자주 보는 사람이라면 <strong>4000K</strong> 전후가 편해요. 6500K는 낮 시간 집중용으로만 권합니다.</p>
          <p>모니터에 빛이 닿는 제품은 화면 반사 때문에 오히려 눈이 피로해집니다. 제품 설명에 '비대칭 광학'이라는 말이 있는지 먼저 확인하세요.</p>
          <ul><li>밝기 무단계 조절 여부</li><li>USB 전원 출력(5V/2A 이상 권장)</li><li>곡면 모니터 호환 여부</li></ul>`
    },
    {
      t: "모니터암은 무게와 상판 두께가 전부입니다",
      b: `<p>암이 버틸 수 있는 무게를 넘기면 시간이 지나며 모니터가 고개를 숙입니다. 모니터 무게와 인치를 상품 페이지 기준과 반드시 대조하세요.</p>
          <p>클램프형은 책상 상판 두께에 한계가 있고, 뒤쪽에 서랍이나 보강재가 있으면 물지 못합니다. 설치 전 책상 아래를 손으로 한 번 확인하는 것으로 절반은 해결돼요.</p>
          <ul><li>모니터 뒷면 VESA 홀(75×75 / 100×100) 유무</li><li>상판 두께 허용 범위</li><li>가스식 vs 스프링식 — 자주 움직이지 않으면 스프링으로 충분</li></ul>`
    },
    {
      t: "타공판은 '피치'가 규격입니다",
      b: `<p>타공판은 구멍 간격(피치)이 정해져 있고, 그 규격에 맞는 액세서리만 붙습니다. 판을 먼저 사고 액세서리를 못 구하는 경우가 가장 흔한 실패예요.</p>
          <p>무타공 클램프형은 상판 두께만 맞으면 벽에 손을 대지 않아도 됩니다. 다만 헤드폰·키보드 정도의 가벼운 물건까지만 생각하세요. 모니터나 스피커는 판이 휩니다.</p>
          <ul><li>구멍 간격(피치) 규격 확인</li><li>클램프 최대 두께</li><li>액세서리 별도 판매 여부</li></ul>`
    },
    {
      t: "선정리는 순서가 있습니다",
      b: `<p>케이블은 <strong>허브로 묶고 → 충전을 한 자리로 모으고 → 남은 선을 정리함에 넣는</strong> 순서로 줄입니다. 순서를 바꾸면 정리함만 늘어나요.</p>
          <p>먼저 책상 위에 올라오는 기기를 세어 보세요. 노트북·모니터·폰·워치·이어폰이면 포트 수와 충전 자리가 정해집니다. 그다음 허브와 거치대를 고르고, 마지막에 정리함 크기를 정하는 편이 낭비가 적어요.</p>
          <ul><li>노트북이 듀얼 디스플레이를 지원하는지</li><li>충전기 어댑터 출력</li><li>정리함 내부 치수와 멀티탭 길이</li></ul>`
    }
  ];

  function renderGuide() {
    const wrap = $("#accordion");
    wrap.innerHTML = GUIDE.map(
      (g, i) => `<div class="acc">
        <button class="acc__btn" type="button" aria-expanded="false" aria-controls="accp${i}">
          <span class="acc__no">0${i + 1}</span>
          <span class="acc__title">${esc(g.t)}</span>
          <span class="acc__icon" aria-hidden="true"></span>
        </button>
        <div class="acc__panel" id="accp${i}" role="region"><div class="acc__inner">${g.b}</div></div>
      </div>`
    ).join("");

    window.addEventListener("resize", () => {
      const open = $(".acc.is-open", wrap);
      if (open) $(".acc__panel", open).style.height = `${$(".acc__inner", open).offsetHeight}px`;
    });

    $$(".acc__btn", wrap).forEach((btn) => {
      btn.addEventListener("click", () => {
        const item = btn.closest(".acc");
        const panel = $(".acc__panel", item);
        const isOpen = item.classList.contains("is-open");

        $$(".acc", wrap).forEach((other) => {
          if (other === item) return;
          other.classList.remove("is-open");
          $(".acc__btn", other).setAttribute("aria-expanded", "false");
          $(".acc__panel", other).style.height = "0px";
        });

        if (isOpen) {
          item.classList.remove("is-open");
          btn.setAttribute("aria-expanded", "false");
          panel.style.height = "0px";
        } else {
          item.classList.add("is-open");
          btn.setAttribute("aria-expanded", "true");
          panel.style.height = `${$(".acc__inner", panel).offsetHeight}px`;
        }
      });
    });
  }

  /* ---------------------------------------------------------- filtering */
  const PRICE_LABEL = { low: "2만 원 이하", mid: "2~5만 원", high: "5만 원 이상" };

  const priceMatch = (p) => {
    if (state.price === "low") return p.price <= 20000;
    if (state.price === "mid") return p.price > 20000 && p.price <= 50000;
    if (state.price === "high") return p.price > 50000;
    return true;
  };

  function searchText(p) {
    return [
      p.name, p.brand, p.tagline, p.summary,
      catById.get(p.category)?.label || "",
      ...(p.reasons || []),
      ...(p.specs || []).map((s) => `${s.label} ${s.value}`)
    ].join(" ").toLowerCase();
  }

  function currentList() {
    const q = state.q.trim().toLowerCase();
    let list = products.filter((p) => {
      if (state.cat !== "all" && p.category !== state.cat) return false;
      if (!priceMatch(p)) return false;
      if (q && !searchText(p).includes(q)) return false;
      return true;
    });

    const order = (p) => seqById.get(p.id);
    if (state.sort === "price-asc") list = list.sort((a, b) => a.price - b.price || order(a) - order(b));
    else if (state.sort === "price-desc") list = list.sort((a, b) => b.price - a.price || order(a) - order(b));
    else if (state.sort === "name") list = list.sort((a, b) => a.name.localeCompare(b.name, "ko"));
    else list = list.sort((a, b) => order(a) - order(b));
    return list;
  }

  function renderPills() {
    const wrap = $("#activePills");
    const items = [];
    if (state.price !== "all") {
      items.push(`<span class="pill">${esc(PRICE_LABEL[state.price] || "가격")}
        <button type="button" data-clear="price" aria-label="가격 필터 해제">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button></span>`);
    }
    if (state.q.trim()) {
      items.push(`<span class="pill">“${esc(state.q.trim())}”
        <button type="button" data-clear="q" aria-label="검색어 지우기">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button></span>`);
    }
    wrap.innerHTML = items.join("");
    wrap.hidden = items.length === 0;
  }

  function syncPriceChips() {
    $$(".chip").forEach((b) => b.classList.toggle("is-active", b.dataset.price === state.price));
  }

  function applyFilters({ animate = true } = {}) {
    const cards = $$(".card", $("#productGrid"));
    const before = new Map();
    if (animate && !reduceMotion) {
      cards.forEach((el) => {
        if (!el.classList.contains("is-filtered")) before.set(el, el.getBoundingClientRect());
      });
    }

    const list = currentList();
    const visibleIds = new Set(list.map((p) => p.id));

    cards.forEach((el) => el.classList.toggle("is-filtered", !visibleIds.has(el.dataset.id)));

    const grid = $("#productGrid");
    list.forEach((p) => {
      const el = cards.find((c) => c.dataset.id === p.id);
      if (el) grid.appendChild(el);
    });
    cards.forEach((el) => {
      if (el.classList.contains("is-filtered")) grid.appendChild(el);
    });

    if (animate && !reduceMotion) {
      cards.forEach((el) => {
        if (el.classList.contains("is-filtered")) return;
        const after = el.getBoundingClientRect();
        const prev = before.get(el);
        if (!prev) {
          el.animate(
            [{ opacity: 0, transform: "scale(.97) translateY(8px)" }, { opacity: 1, transform: "none" }],
            { duration: 520, easing: "cubic-bezier(.16,1,.3,1)" }
          );
          return;
        }
        const dx = prev.left - after.left;
        const dy = prev.top - after.top;
        if (Math.abs(dx) < 1 && Math.abs(dy) < 1) return;
        el.animate([{ transform: `translate(${dx}px, ${dy}px)` }, { transform: "none" }], {
          duration: 520,
          easing: "cubic-bezier(.16,1,.3,1)"
        });
      });
    }

    const total = products.length;
    $("#resultCount").textContent =
      list.length === total ? `${total}점 전체` : `전체 ${total}점 중 ${list.length}점`;
    $("#sheetCount").textContent = String(list.length);

    const active = (state.price !== "all" ? 1 : 0) + (state.q.trim() ? 1 : 0);
    const badge = $("#filterCount");
    badge.textContent = String(active);
    badge.hidden = active === 0;

    const filtered = state.cat !== "all" || active > 0;
    $("#emptyState").hidden = list.length > 0;
    $("#resetFilters").hidden = !filtered;
    renderPills();
  }

  function resetFilters() {
    state.cat = "all";
    state.price = "all";
    state.q = "";
    state.sort = "curated";
    $("#searchInput").value = "";
    $("#searchClear").hidden = true;
    $("#sortSelect").value = "curated";
    $$(".cat").forEach((b) => {
      const on = b.dataset.cat === "all";
      b.classList.toggle("is-active", on);
      b.setAttribute("aria-selected", String(on));
    });
    syncPriceChips();
    applyFilters();
  }

  /* ---------------------------------------------------------- filter sheet */
  const sheet = $("#filterSheet");
  const sheetBg = $(".fsheet__bg");
  const filterOpen = $("#filterOpen");
  const sheetMode = () => window.matchMedia("(max-width: 760px)").matches;

  function openSheet() {
    if (!sheetMode()) return;
    closeModal(false);
    sheet.classList.add("is-open");
    sheetBg.classList.add("is-open");
    document.body.classList.add("sheet-open");
    filterOpen.setAttribute("aria-expanded", "true");
    setTimeout(() => $(".fsheet__close", sheet)?.focus({ preventScroll: true }), 80);
  }

  function closeSheet() {
    if (!sheet.classList.contains("is-open")) return;
    sheet.classList.remove("is-open");
    sheetBg.classList.remove("is-open");
    document.body.classList.remove("sheet-open");
    filterOpen.setAttribute("aria-expanded", "false");
  }

  /* ---------------------------------------------------------- modal */
  const modal = $("#modal");
  const modalScroll = $("#modalScroll");
  let lastFocus = null;

  function setModalMedia(p) {
    const img = $("#modalImg");
    const photo = photoOf(p);
    const plate = plateOf(p);
    img.src = photo || plate;
    img.alt = photo ? p.name : `${p.name} 편집 일러스트`;
    if (plate) img.dataset.plate = plate; else delete img.dataset.plate;
    img.classList.toggle("is-photo", Boolean(photo));
    img.classList.toggle("is-plate", !photo);
  }

  function openModal(id, opts = {}) {
    const p = byId.get(id);
    if (!p) return;
    const cat = catById.get(p.category);
    const no = String(seqById.get(p.id)).padStart(2, "0");
    closeSheet();

    setModalMedia(p);
    $("#modalNo").textContent = `NO.${no} · ${p.brand}`;
    $("#modalCat").textContent = `${cat.en} / ${cat.label}`;
    $("#modalTitle").textContent = p.name;
    $("#modalTagline").textContent = p.tagline || "";
    $("#modalPrice").textContent = priceText(p.price);
    $("#modalPriceNote").textContent = p.priceNote || DATA.meta.priceNote;

    $("#modalReasons").innerHTML = (p.reasons || []).map((r) => `<li>${esc(r)}</li>`).join("");
    $("#modalCheckpoints").innerHTML = (p.checkpoints || [])
      .map((c) => `<li><div><b>${esc(c.title)}</b><p>${esc(c.text)}</p></div></li>`)
      .join("");

    const specs = p.specs || [];
    $("#modalSpecsWrap").hidden = specs.length === 0;
    $("#modalSpecs").innerHTML = specs.map((s) => `<div><dt>${esc(s.label)}</dt><dd>${esc(s.value)}</dd></div>`).join("");

    const combo = (p.combo || []).map((cid) => byId.get(cid)).filter(Boolean);
    $("#modalComboWrap").hidden = combo.length === 0;
    $("#modalCombo").innerHTML = combo
      .map(
        (c) => `<button class="combo__item" type="button" data-open="${esc(c.id)}">
          ${mediaTag(c, {})}
          <span><b>${esc(c.name)}</b><span>${won(c.price)}원</span></span>
        </button>`
      )
      .join("");

    const buy = $("#modalBuy");
    const naverBuy = $("#modalNaver");
    const coupangUrl = (p.link && (p.link.partners || p.link.search)) || "";
    const naverUrl = (p.link && p.link.naver) || "";
    const hasPartners = !!(p.link && p.link.partners);

    buy.href = coupangUrl || "#";
    naverBuy.href = naverUrl || "#";
    naverBuy.hidden = !naverUrl;

    $(".modal__fine", modal).textContent = hasPartners
      ? naverUrl
        ? "쿠팡 파트너스 · 네이버 쇼핑 커넥트 제휴 링크로 연결됩니다. 구매 가격은 동일합니다."
        : "쿠팡 파트너스 링크로 연결됩니다. 구매 가격은 동일합니다."
      : naverUrl
      ? "쿠팡은 검색 결과, 네이버는 쇼핑 커넥트 링크로 연결됩니다. 구매 가격은 동일합니다."
      : "지금은 쿠팡 검색 결과로 연결됩니다. 파트너스·쇼핑 커넥트 링크를 연결하면 해당 상품으로 바로 이동합니다.";

    modalScroll.scrollTop = 0;

    if (!opts.keepOpen) {
      lastFocus = opts.trigger || document.activeElement;
      modal.hidden = false;
      document.body.classList.add("modal-open");
      requestAnimationFrame(() => modal.classList.add("is-open"));
    }

    try {
      history.replaceState(null, "", `#${p.id}`);
    } catch (_) { /* file:// 등에서 실패해도 무시 */ }

    if (!opts.keepOpen) setTimeout(() => $(".modal__close").focus({ preventScroll: true }), 90);
  }

  function closeModal(restoreFocus = true) {
    if (modal.hidden) return;
    modal.classList.remove("is-open");
    document.body.classList.remove("modal-open");
    setTimeout(() => {
      modal.hidden = true;
      if (restoreFocus && lastFocus && typeof lastFocus.focus === "function") {
        lastFocus.focus({ preventScroll: true });
      }
    }, reduceMotion ? 0 : 420);
    try {
      history.replaceState(null, "", location.pathname + location.search);
    } catch (_) { /* noop */ }
  }

  function trapFocus(e) {
    if (e.key !== "Tab") return;
    const nodes = $$(
      'a[href], button:not([disabled]), input, select, textarea, [tabindex]:not([tabindex="-1"])',
      modal
    ).filter((el) => el.offsetParent !== null);
    if (!nodes.length) return;
    const first = nodes[0];
    const last = nodes[nodes.length - 1];
    if (e.shiftKey && document.activeElement === first) {
      e.preventDefault();
      last.focus();
    } else if (!e.shiftKey && document.activeElement === last) {
      e.preventDefault();
      first.focus();
    }
  }

  /* ---------------------------------------------------------- motion / atmosphere */
  function initReveal() {
    const els = $$("[data-reveal]");
    if (!("IntersectionObserver" in window) || reduceMotion) {
      els.forEach((el) => el.classList.add("is-in"));
      return;
    }
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          entry.target.classList.add("is-in");
          io.unobserve(entry.target);
        });
      },
      { threshold: 0.1, rootMargin: "0px 0px -6% 0px" }
    );
    els.forEach((el) => io.observe(el));
  }

  function initCounters() {
    if (reduceMotion) return;
    const els = $$("[data-count]");
    if (!els.length) return;
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          const el = entry.target;
          const target = Number(el.dataset.count) || 0;
          const start = performance.now();
          const dur = 900;
          const tick = (now) => {
            const t = Math.min(1, (now - start) / dur);
            const eased = 1 - Math.pow(1 - t, 3);
            el.textContent = String(Math.round(target * eased));
            if (t < 1) requestAnimationFrame(tick);
          };
          requestAnimationFrame(tick);
          io.unobserve(el);
        });
      },
      { threshold: 0.6 }
    );
    els.forEach((el) => io.observe(el));
  }

  function initScrollFx() {
    const bar = $("#scrollBar");
    const header = $("#header");
    const art = $(".showroom__art");
    let ticking = false;

    const update = () => {
      const top = window.scrollY || document.documentElement.scrollTop;
      const h = document.documentElement.scrollHeight - window.innerHeight;
      bar.style.width = `${h > 0 ? Math.min(100, (top / h) * 100) : 0}%`;
      header.classList.toggle("is-stuck", top > 6);
      if (art && !reduceMotion && window.innerWidth > 980) {
        const shift = Math.max(-14, Math.min(14, top * 0.018));
        art.style.transform = `translateY(${shift}px)`;
      }
      ticking = false;
    };

    window.addEventListener(
      "scroll",
      () => {
        if (ticking) return;
        ticking = true;
        requestAnimationFrame(update);
      },
      { passive: true }
    );
    update();
  }

  function initHeroSpotlight() {
    const hero = $("#hero");
    const light = $("#heroLight");
    if (!hero || !light || !finePointer) return;
    hero.addEventListener("pointermove", (e) => {
      const r = hero.getBoundingClientRect();
      light.style.setProperty("--lx", `${e.clientX - r.left}px`);
      light.style.setProperty("--ly", `${e.clientY - r.top}px`);
    });
  }

  /* ---------------------------------------------------------- theme */
  const THEME_KEY = "desk-atelier-theme";
  function applyTheme(mode) {
    document.documentElement.dataset.theme = mode;
    const btn = $("#themeToggle");
    btn.setAttribute("aria-pressed", String(mode === "dark"));
    btn.setAttribute("aria-label", mode === "dark" ? "라이트 톤으로 전환" : "다크 톤으로 전환");
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", mode === "dark" ? "#0F0E0D" : "#FFFFFF");
  }

  function initTheme() {
    let saved = null;
    try { saved = localStorage.getItem(THEME_KEY); } catch (_) { /* noop */ }
    applyTheme(saved === "dark" ? "dark" : "light");

    $("#themeToggle").addEventListener("click", () => {
      const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
      applyTheme(next);
      try { localStorage.setItem(THEME_KEY, next); } catch (_) { /* noop */ }
    });
  }

  /* ---------------------------------------------------------- nav */
  function initMobileNav() {
    const btn = $("#menuBtn");
    const nav = $("#mobileNav");
    btn.addEventListener("click", () => {
      const open = nav.classList.toggle("is-open");
      btn.setAttribute("aria-expanded", String(open));
      btn.setAttribute("aria-label", open ? "메뉴 닫기" : "메뉴 열기");
    });
    $$("a", nav).forEach((a) =>
      a.addEventListener("click", () => {
        nav.classList.remove("is-open");
        btn.setAttribute("aria-expanded", "false");
        btn.setAttribute("aria-label", "메뉴 열기");
      })
    );
    window.addEventListener("resize", () => {
      if (window.innerWidth > 760 && nav.classList.contains("is-open")) {
        nav.classList.remove("is-open");
        btn.setAttribute("aria-expanded", "false");
      }
    });
  }

  /* ---------------------------------------------------------- wiring */
  function bindEvents() {
    // 카테고리
    $("#catTabs").addEventListener("click", (e) => {
      const btn = e.target.closest(".cat");
      if (!btn) return;
      state.cat = btn.dataset.cat;
      $$(".cat").forEach((b) => {
        const on = b === btn;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-selected", String(on));
      });
      applyFilters();
    });

    // 가격대
    $("#priceChips").addEventListener("click", (e) => {
      const btn = e.target.closest(".chip");
      if (!btn) return;
      state.price = btn.dataset.price;
      syncPriceChips();
      applyFilters();
    });

    // 검색
    let searchTimer = 0;
    const searchInput = $("#searchInput");
    const searchClear = $("#searchClear");
    searchInput.addEventListener("input", (e) => {
      const v = e.target.value;
      searchClear.hidden = v.length === 0;
      window.clearTimeout(searchTimer);
      searchTimer = window.setTimeout(() => {
        state.q = v;
        applyFilters();
      }, 110);
    });

    searchClear.addEventListener("click", () => {
      searchInput.value = "";
      searchClear.hidden = true;
      state.q = "";
      applyFilters();
      searchInput.focus();
    });

    // 정렬
    $("#sortSelect").addEventListener("change", (e) => {
      state.sort = e.target.value;
      applyFilters();
    });

    $("#resetFilters").addEventListener("click", resetFilters);
    $("#sheetReset").addEventListener("click", resetFilters);
    $("#filterApply").addEventListener("click", closeSheet);
    $("#filterOpen").addEventListener("click", () =>
      sheet.classList.contains("is-open") ? closeSheet() : openSheet()
    );

    // 필터 시트 닫기
    $$("[data-sheet-close]").forEach((el) => el.addEventListener("click", closeSheet));
    window.addEventListener("resize", () => {
      if (!sheetMode()) closeSheet();
    });

    // 활성 필터 필 해제
    $("#activePills").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-clear]");
      if (!btn) return;
      if (btn.dataset.clear === "price") {
        state.price = "all";
        syncPriceChips();
      } else if (btn.dataset.clear === "q") {
        state.q = "";
        searchInput.value = "";
        searchClear.hidden = true;
      }
      applyFilters();
    });

    // 카드 / 셋업 / 핀 / 조합 / 픽 → 모달
    document.addEventListener("click", (e) => {
      const opener = e.target.closest("[data-open]");
      if (opener) {
        e.preventDefault();
        openModal(opener.dataset.open, { trigger: opener });
        return;
      }
      if (e.target.closest("[data-close]")) {
        e.preventDefault();
        closeModal();
        return;
      }
      const card = e.target.closest(".card");
      if (card && !modal.contains(card)) openModal(card.dataset.id, { trigger: card });
    });

    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        if (!modal.hidden) { closeModal(); return; }
        if (sheet.classList.contains("is-open")) { closeSheet(); return; }
        const nav = $("#mobileNav");
        if (nav.classList.contains("is-open")) {
          nav.classList.remove("is-open");
          $("#menuBtn").setAttribute("aria-expanded", "false");
        }
        return;
      }
      if (!modal.hidden) {
        trapFocus(e);
        return;
      }
      if (e.key === "Enter" || e.key === " ") {
        const card =
          document.activeElement && document.activeElement.classList.contains("card")
            ? document.activeElement
            : null;
        if (card) {
          e.preventDefault();
          openModal(card.dataset.id, { trigger: card });
        }
      }
      if (e.key === "/" && !/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName)) {
        e.preventDefault();
        if (sheetMode() && !sheet.classList.contains("is-open")) openSheet();
        setTimeout(() => searchInput.focus(), 60);
      }
    });
  }

  /* ---------------------------------------------------------- boot */
  async function boot() {
    initTheme();
    initMobileNav();
    initScrollFx();
    initHeroSpotlight();
    bindEvents();

    try {
      DATA = await loadData();
    } catch (err) {
      console.error("[DESK ATELIER] 상품 데이터를 불러오지 못했습니다.", err);
      $("#resultCount").textContent = "데이터를 불러오지 못했습니다.";
      return;
    }

    products = DATA.products.slice();
    byId = new Map(products.map((p) => [p.id, p]));
    catById = new Map(DATA.categories.map((c) => [c.id, c]));
    seqById = new Map(products.map((p, i) => [p.id, i + 1]));

    renderCats();
    renderHeroPicks();
    renderGrid();
    renderSetups();
    renderPins();
    renderGuide();
    applyFilters({ animate: false });
    initReveal();
    initCounters();

    const updated = $("#updatedAt");
    if (updated && DATA.meta && DATA.meta.updated) {
      updated.textContent = `업데이트 ${DATA.meta.updated.replace(/-/g, ".").slice(0, 7)}`;
    }

    // 해시로 들어온 경우 상세를 바로 연다
    const hash = decodeURIComponent(location.hash.replace(/^#/, ""));
    if (hash && byId.has(hash)) openModal(hash);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
