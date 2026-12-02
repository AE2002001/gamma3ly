(() => {
  const D = window.PCB_DATA;
  const $ = (s) => document.querySelector(s);
  const fmt = (n) => Math.round(n).toLocaleString("en-US") + " ج";
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  // Old AM4 chipsets that can't be trusted with Ryzen 5000 / weak VRMs: left out of builds.
  const SKIP_CHIPSETS = new Set(["A320", "B350", "X370"]);
  const GEN11_CHIPS = new Set(["H510", "B560", "H570", "Z590"]);
  // entry boards with weak power delivery: not paired with i7/i9/K-class/Ryzen 9/X3D CPUs
  const ENTRY_CHIPS = new Set(["H410", "H510", "H610", "H810", "A520", "A620"]);
  const HZ_RANGE = { 120: [120, 164], 165: [165, 239], 240: [240, 400] };
  const MAX_PICKS = 5;            // the page shows at most this many builds
  const VALUE_MIN_PERF = 0.85;    // "الأوفر" must keep at least 85% of the strongest build's performance
  const VALUE_MIN_SAVING = 2000;  // ... and be at least this much cheaper
  const TYPES = [
    { key: "Intel|NVIDIA", cpu: "Intel", gpu: "NVIDIA" },
    { key: "Intel|AMD", cpu: "Intel", gpu: "AMD" },
    { key: "AMD|NVIDIA", cpu: "AMD", gpu: "NVIDIA" },
    { key: "AMD|AMD", cpu: "AMD", gpu: "AMD" },
    { key: "AMD|مدمج", cpu: "AMD", gpu: "مدمج" },
  ];

  // no Core i3 / Ryzen 3 / old weak chips: they bottleneck any card
  const WEAK_CPU = (cs) => /^(Core i3|Ryzen 3)\b/.test(cs.name) || cs.score < 65;
  const gpuTier = (s) => (s < 70 ? 1 : s < 105 ? 2 : s < 140 ? 3 : s < 190 ? 4 : s < 240 ? 5 : 6);
  const cpuTier = (s) => (s < 60 ? 1 : s < 75 ? 2 : s < 88 ? 3 : s < 100 ? 4 : s < 112 ? 5 : 6);
  const psuNeed = (cw, gw) => Math.max(450, Math.ceil(((cw + gw + 75) * 1.35) / 50) * 50);
  const caseFits = (caseFF, boardFF) => caseFF === "ATX" || (caseFF === "mATX" && boardFF !== "ATX") || (caseFF === "ITX" && boardFF === "ITX");

  function cheapestPerModel(list, keyOf) {
    const m = new Map();
    for (const x of list) { const k = keyOf(x); if (!m.has(k) || m.get(k).p > x.p) m.set(k, x); }
    return [...m.values()];
  }

  // board + case + ram combo, cheapest per (socket, memory type, cpu rules)
  function platforms(P, ramGB) {
    // RAM: dual channel first, either a 2-stick kit or two of the same single stick
    const rams = {};
    for (const mem of ["DDR4", "DDR5"]) {
      const kit = P.ram.find((r) => r.mem === mem && r.sticks >= 2 && r.gb >= ramGB);
      const one = P.ram.find((r) => r.mem === mem && r.sticks === 1 && r.gb * 2 >= ramGB && r.gb * 2 <= ramGB * 2);
      const pair = one ? { ...one, p: one.p * 2, qty: 2, unit: one.p, gb: one.gb * 2, sticks: 2 } : null;
      const dual = [kit, pair].filter(Boolean).sort((a, b) => a.p - b.p)[0];
      rams[mem] = dual || P.ram.find((r) => r.mem === mem && r.gb >= ramGB) || null;
    }
    const cases = { ATX: null, mATX: null, ITX: null };
    for (const ff of Object.keys(cases)) cases[ff] = P.case.find((c) => caseFits(c.ff, ff)) || null;
    return (socket, mem, cpuKey, highEnd) => {
      if (!rams[mem]) return null;
      let best = null;
      for (const b of P.board) {
        if (b.socket !== socket || b.mem !== mem || SKIP_CHIPSETS.has(b.chipset)) continue;
        if (/^I[579]-11/.test(cpuKey) && !GEN11_CHIPS.has(b.chipset)) continue;
        if (highEnd && ENTRY_CHIPS.has(b.chipset)) continue;
        const cs = cases[b.ff];
        if (!cs) continue;
        const tot = b.p + cs.p + rams[mem].p;
        if (!best || tot < best.tot) best = { board: b, kase: cs, ram: rams[mem], tot };
      }
      return best;
    };
  }

  // every compatible, in-stock build of one store inside the budget window
  function buildsForStore(S, o) {
    const P = S.parts;
    const res = { store: S, builds: [], note: "", minCard: Infinity };
    const ramGB = o.ram ? +o.ram : o.budget >= 80000 ? 32 : 16;
    const ssdGB = o.budget >= 35000 ? 1000 : 480;
    const ssd = P.ssd.find((s) => s.nvme && s.gb >= ssdGB) || P.ssd.find((s) => s.gb >= ssdGB) || null;
    if (!ssd) { res.note = "مفيش هارد SSD مناسب متوفر"; return res; }

    let mon = null;
    if (o.hz) {
      const [a, b] = HZ_RANGE[o.hz];
      mon = P.monitor.find((m) => m.res === "FHD" && m.hz >= a && m.hz <= b) || null;
      if (!mon) { res.note = `مفيش شاشة ${o.hz}Hz فل اتش دي متوفرة`; return res; }
    }
    const plat = platforms(P, ramGB);
    const coolerMid = P.cooler.find((c) => c.tier >= 1) || null;
    const coolerStrong = P.cooler.find((c) => c.tier >= 2) || null;

    const cpus = P.cpu.filter((c) => D.cpus[c.key] && !WEAK_CPU(D.cpus[c.key]) && (!o.cpu || D.cpus[c.key].brand === o.cpu));
    const gpus = o.gpu === "IGPU" ? []
      : cheapestPerModel(P.gpu.filter((g) => D.gpus[g.key] && (!o.gpu || D.gpus[g.key].brand === o.gpu)), (g) => g.key);
    const lo = o.budget * 0.9, hi = o.budget + o.extra;
    const best = new Map();

    for (const c of cpus) {
      const cs = D.cpus[c.key];
      let pl = null;
      const highEnd = cs.heavy || cs.score >= 108; // X3D / i7 / i9 class: no entry boards
      for (const mem of cs.mem) { const x = plat(cs.socket, mem, c.key, highEnd); if (x && (!pl || x.tot < pl.tot)) pl = x; }
      if (!pl) continue;
      let cooler = null, why = "";
      if (c.tray || cs.cooler !== "ok" || cs.heavy) {
        cooler = cs.heavy ? coolerStrong : coolerMid;
        if (!cooler) continue;
        why = c.tray ? "البروسيسور ده Tray، مبيجيش معاه مروحة"
          : cs.cooler === "none" ? "البروسيسور ده مبيجيش معاه مروحة في العلبة"
          : cs.cooler === "weak" ? "المروحة اللي جاية معاه ضعيفة عليه وهتسخّنه"
          : "";
        if (cs.heavy) why = (why ? why + "، و" : "") + "محتاج كولر قوي (برجين أو مائي 240)";
      }
      const base = c.p + pl.tot + ssd.p + (cooler ? cooler.p : 0) + (mon ? mon.p : 0);
      // built-in graphics (APU) counts as one more "card" option, price 0
      const opts = [...gpus];
      if (cs.igpu && (!o.gpu || o.gpu === "IGPU"))
        opts.push({ igpu: true, key: "IGPU:" + c.key, p: 0, t: `الجرافيكس اللي جوه البروسيسور (${cs.igpu.name})`, u: c.u });
      for (const g of opts) {
        const gs = g.igpu ? { name: "من غير كارت", brand: "مدمج", score: cs.igpu.score, watts: 0, sub: cs.igpu.name } : D.gpus[g.key];
        if (!g.igpu) { // balanced only: no weak CPU on a strong card or the other way round
          const ct = cpuTier(cs.score), gt = gpuTier(gs.score);
          if (ct < gt - 1 || ct > gt + 2) continue;
        }
        const need = psuNeed(cs.watts, gs.watts);
        const psu = P.psu.find((p) => p.watts >= need);
        if (!psu) continue;
        const total = base + g.p + psu.p;
        if (!g.igpu && total < res.minCard) res.minCard = total;
        if (total < lo || total > hi) continue;
        const k = c.key + "|" + g.key;
        const perf = gs.score + cs.score * 0.35;
        const b = { store: S, cpu: c, cs, gpu: g, gs, pl, ssd, psu, need, cooler, why, mon, total, perf,
                    type: cs.brand + "|" + gs.brand };
        if (!best.has(k) || best.get(k).total > total) best.set(k, b);
      }
    }
    res.builds = [...best.values()];
    return res;
  }

  // the few builds worth showing: the strongest of each CPU×card type, then a cheaper near-equal one
  function pickAll(builds, o, hasCard) {
    const byType = new Map();
    for (const b of builds) {
      if (b.gpu.igpu && hasCard && o.gpu !== "IGPU") continue; // "no card" only when no card fits
      if (!byType.has(b.type)) byType.set(b.type, []);
      byType.get(b.type).push(b);
    }
    const picks = [], extras = [];
    for (const T of TYPES) {
      const list = byType.get(T.key);
      if (!list || !list.length) continue;
      const top = list.reduce((a, b) => (b.perf > a.perf || (b.perf === a.perf && b.total < a.total) ? b : a));
      picks.push({ ...top, badge: "strong", pool: list.length });
      const value = list
        .filter((b) => b !== top && b.perf >= top.perf * VALUE_MIN_PERF && b.total <= top.total - VALUE_MIN_SAVING)
        .sort((a, b) => a.total - b.total || b.perf - a.perf)[0];
      if (value) extras.push({ ...value, badge: "value", vs: top, pool: list.length });
    }
    return { picks, extras };
  }

  function pickBest(builds, o, hasCard) {
    const { picks, extras } = pickAll(builds, o, hasCard);
    extras.sort((a, b) => (b.vs.total - b.total) - (a.vs.total - a.total)); // biggest saving first
    for (const x of extras) {
      if (picks.length >= MAX_PICKS) break;
      const i = picks.findIndex((p) => p.type === x.type);
      picks.splice(i + 1, 0, x); // keep it next to its type
    }
    return picks.slice(0, MAX_PICKS);
  }

  function ago(iso) {
    const m = Math.max(0, Math.round((Date.now() - new Date(iso).getTime()) / 60000));
    if (m < 60) return `من ${m} دقيقة`;
    const h = Math.round(m / 60);
    return h < 48 ? `من ${h} ساعة` : `من ${Math.round(h / 24)} يوم`;
  }

  function hzWarn(o, gs) {
    if (gs.brand === "مدمج") return o.hz ? `من غير كارت مش هتستفيد من الـ ${o.hz}Hz غير في ألعاب خفيفة جدًا على إعدادات واطية` : "";
    if (o.hz === 240 && gs.score < 130) return "الكارت ده هيوصل 240 فريم في الألعاب الخفيفة بس (فالورانت، CS2، فورتنايت على إعدادات واطية)";
    if (o.hz === 165 && gs.score < 95) return "الكارت ده هيوصل 165 فريم في الألعاب الخفيفة بس";
    return "";
  }

  function partRows(b) {
    const r = [
      ["بروسيسور", b.cpu, b.cpu.tray && !/tray/i.test(b.cpu.t) ? " (Tray)" : ""],
      ...(b.gpu.igpu ? [] : [["كارت شاشة", b.gpu, ""]]),
      ["بورده", b.pl.board, ` · ${b.pl.board.ff}`],
      ["رامات", b.pl.ram, b.pl.ram.qty ? ` · قطعتين (${fmt(b.pl.ram.unit)} للواحدة) = ${b.pl.ram.gb}GB ${b.pl.ram.mem}` : ` · ${b.pl.ram.gb}GB ${b.pl.ram.mem}`],
      ["هارد", b.ssd, ""],
      ["باور", b.psu, ` · محتاج ${b.need}W على الأقل`],
      ["كيسة", b.pl.kase, ""],
    ];
    if (b.cooler) r.push(["كولر", b.cooler, ""]);
    if (b.mon) r.push(["شاشة", b.mon, ` · ${b.mon.hz}Hz`]);
    return r;
  }

  const tag = (brand) => `<span class="tag t-${brand === "مدمج" ? "IGPU" : brand}">${brand === "مدمج" ? "من غير كارت" : brand}</span>`;

  // one chip per store: the same kind of build (type + الأقوى/الأوفر) in every store, click to switch
  function storeChips(b, alts) {
    if (!alts) return "";
    return `<div class="schips"><span class="small">نفس النوع في كل المحلات:</span>` + alts.map((a) =>
      a.b ? `<button class="schip${a.store.id === b.store.id ? " on" : ""}" data-s="${esc(a.store.id)}">${esc(a.store.name)} <b>${fmt(a.b.total)}</b></button>`
          : `<span class="schip none">${esc(a.store.name)} <b>مفيش</b></span>`).join("") + `</div>`;
  }

  function cardHTML(b, o, maxPerf, i, alts, isTop) {
    const w = hzWarn(o, b.gs);
    const diff = b.total > o.budget ? `+${fmt(b.total - o.budget)} عن ميزانيتك` : "جوه الميزانية";
    const typeName = `${b.cs.brand} + ${b.gs.brand === "مدمج" ? "من غير كارت" : b.gs.brand}`;
    const why = b.badge === "strong"
      ? (isTop ? `أقوى تجميعة ${typeName} في ميزانيتك` : `أقوى تجميعة ${typeName} في ميزانيتك عند ${esc(b.store.name)}`)
      : `أرخص بـ ${fmt(b.vs.total - b.total)} من الأقوى في النوع ده، وأداؤها حوالي ${Math.round((b.perf / b.vs.perf) * 100)}% منها`;
    const rows = partRows(b).map(([k, x, extra]) =>
      `<div class="prt"><span class="k">${k}</span><span><a href="${esc(x.u)}" target="_blank" rel="noopener">${esc(x.t)}</a>` +
      `<span class="small">${esc(extra)}</span>${k === "كولر" && b.why ? `<div class="why">${b.why}</div>` : ""}</span>` +
      `<span class="v">${fmt(x.p)}</span></div>`).join("");
    return `<article class="card" data-i="${i}">
      <div class="chead">
        <div class="types">${tag(b.cs.brand)}${tag(b.gs.brand)}</div>
        <span class="badge ${b.badge}">${b.badge === "strong" ? "الأقوى" : "الأوفر"}</span>
      </div>
      <div class="cname">${esc(b.cs.name)} <span class="plus">+</span> ${esc(b.gs.name)}${b.gs.sub ? ` <span class="small">(${esc(b.gs.sub)})</span>` : ""}</div>
      <div class="cstore">من <b>${esc(b.store.name)}</b> · آخر تحديث للسعر ${ago(b.store.fetched_at)}</div>
      <div class="ctot"><span class="tot">${fmt(b.total)}</span><span class="small">${diff}</span></div>
      <div class="bar" title="مؤشر الأداء"><i style="width:${Math.min(100, Math.round((b.perf / maxPerf) * 100))}%"></i></div>
      <div class="whyline">${why}</div>
      ${storeChips(b, alts)}
      <div class="parts">${rows}</div>
      ${w ? `<div class="why" style="margin-top:8px">${w}</div>` : ""}
      <div class="foot"><span class="small">كل القطع متوفرة في ${esc(b.store.name)}</span><button class="copy">انسخ التجميعة</button></div>
    </article>`;
  }

  let last = null;

  function render(results, picks, storePicks, o) {
    const nStores = results.filter((r) => r.builds.length).length;
    const maxPerf = Math.max(1, ...picks.map((b) => b.perf));
    const minCard = Math.min(...results.map((r) => r.minCard));
    const cheapestAt = results.find((r) => r.minCard === minCard);
    const cardPicked = picks.some((b) => !b.gpu.igpu);
    const hint = o.gpu !== "IGPU" && !cardPicked && isFinite(minCard)
      ? `<br>أرخص تجميعة بكارت شاشة متوفرة دلوقتي بـ <b>${fmt(minCard)}</b> في ${esc(cheapestAt.store.name)}${o.hz ? " (بالشاشة)" : ""}.` : "";
    const from = o.store ? ` من ${esc(results[0].store.name)}` : "";
    const n = picks.length;
    $("#summary").innerHTML = (n
      ? (n === 1 ? `دي أحسن تجميعة في السعر ده${from}` : `دول أحسن <b>${n}</b> تجميعات في السعر ده${from} عشان تقارن بينهم`) +
        (o.hz ? ` (الشاشة ${o.hz}Hz محسوبة في السعر)` : "")
      : `مفيش تجميعة كاملة متوفرة في الرينج ده. جرّب تزوّد الميزانية${o.hz ? " أو تشيل الشاشة" : ""}${o.store ? " أو تختار كل المحلات" : ""}.`) + hint;
    const notes = results.filter((r) => r.note).map((r) => `${esc(r.store.name)}: ${r.note}`);
    $("#notes").innerHTML = notes.length ? notes.join(" · ") : "";
    // "all stores": every card also carries each store's own build of the same kind
    const cards = picks.map((b) => ({
      top: b, cur: b,
      alts: storePicks && storePicks.map((sp) => ({
        store: sp.store,
        b: sp.store.id === b.store.id ? b : sp.map.get(b.type + "|" + b.badge) || null,
      })),
    }));
    $("#out").innerHTML = cards.map((c, i) => cardHTML(c.cur, o, maxPerf, i, c.alts, true)).join("");
    last = { cards, o, maxPerf };
  }

  function copyText(b) {
    const typeName = `${b.cs.brand} + ${b.gs.brand === "مدمج" ? "من غير كارت" : b.gs.brand}`;
    const lines = [`تجميعة ${typeName} بـ ${fmt(b.total)} من ${b.store.name}:`];
    for (const [k, x] of partRows(b)) lines.push(`- ${k}: ${x.t} — ${fmt(x.p)}\n  ${x.u}`);
    return lines.join("\n");
  }

  $("#out").addEventListener("click", (e) => {
    const card = e.target.closest(".card");
    if (!card || !last) return;
    const c = last.cards[+card.dataset.i];
    const chip = e.target.closest(".schip[data-s]");
    if (chip) { // switch this card to the same kind of build from another store
      const a = c.alts.find((x) => x.store.id === chip.dataset.s);
      if (!a || !a.b) return;
      c.cur = a.b;
      card.outerHTML = cardHTML(c.cur, last.o, last.maxPerf, +card.dataset.i, c.alts, c.cur === c.top);
      return;
    }
    if (!e.target.classList.contains("copy")) return;
    const t = copyText(c.cur);
    navigator.clipboard?.writeText(t).then(() => { e.target.textContent = "اتنسخت ✓"; setTimeout(() => (e.target.textContent = "انسخ التجميعة"), 1500); });
  });

  // ---------------------------------------------------------------- controls
  const num = (el) => parseInt(String(el.value).replace(/[^\d]/g, ""), 10);
  const opts = { hz: 0, cpu: "", gpu: "", ram: "", store: "" };
  $("#fstore").innerHTML = `<button class="chip on" data-v="">كل المحلات</button>` +
    D.stores.map((S) => `<button class="chip" data-v="${esc(S.id)}">${esc(S.name)}</button>`).join("");
  function chipGroup(id, key) {
    $(id).addEventListener("click", (e) => {
      const c = e.target.closest(".chip"); if (!c) return;
      $(id).querySelectorAll(".chip").forEach((x) => x.classList.remove("on"));
      c.classList.add("on");
      opts[key] = key === "hz" ? +c.dataset.v : c.dataset.v;
      if (last) run();
    });
  }
  chipGroup("#hz", "hz"); chipGroup("#fcpu", "cpu"); chipGroup("#fgpu", "gpu"); chipGroup("#fram", "ram"); chipGroup("#fstore", "store");
  $("#quick").addEventListener("click", (e) => {
    const c = e.target.closest(".chip"); if (!c) return;
    $("#budget").value = (+c.dataset.v).toLocaleString("en-US"); run();
  });
  for (const id of ["#budget", "#extra"]) {
    $(id).addEventListener("input", (e) => {
      const n = num(e.target); $("#err").textContent = "";
      e.target.value = isNaN(n) ? "" : n.toLocaleString("en-US");
    });
    $(id).addEventListener("keydown", (e) => { if (e.key === "Enter") run(); });
  }
  $("#go").addEventListener("click", run);

  function run() {
    const budget = num($("#budget")), extra = num($("#extra")) || 0;
    if (!budget || budget < 10000) { $("#err").textContent = "اكتب ميزانية 10,000 جنيه أو أكتر"; return; }
    if (budget > 500000) { $("#err").textContent = "الميزانية دي كبيرة أوي، اكتب رقم أقل من 500,000"; return; }
    $("#err").textContent = "";
    const o = { ...opts, budget, extra };
    const stores = D.stores.filter((S) => !o.store || S.id === o.store);
    const results = stores.map((S) => buildsForStore(S, o));
    const builds = results.flatMap((r) => r.builds);
    const hasCard = builds.some((b) => !b.gpu.igpu);
    const storePicks = o.store ? null : results.map((r) => {
      const { picks, extras } = pickAll(r.builds, o, hasCard);
      return { store: r.store, map: new Map([...picks, ...extras].map((b) => [b.type + "|" + b.badge, b])) };
    });
    render(results, pickBest(builds, o, hasCard), storePicks, o);
  }
  window.PCB_RUN = run;
  run();
})();
