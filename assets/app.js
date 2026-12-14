/* Ontario Tax Breaks for AI: income chips, filters, saved list. No dependencies, no tracking. */
(function () {
  var LEVELS = [40000, 75000, 120000, 180000, 300000];
  var store = {
    get: function (k, d) { try { var v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  };
  var level = store.get("lbl-level", 1);
  var levelSet = store.get("lbl-level-set", false);   // true once the reader has picked an income themselves
  var kept = store.get("lbl-kept", []);
  function money(n) { return "$" + Math.round(n).toLocaleString("en-CA"); }
  function meter(v) { return v < 1 ? 0 : v < 250 ? 1 : v < 1000 ? 2 : v < 2500 ? 3 : v < 10000 ? 4 : 5; }
  /* whole calendar days from today to a date, so December 8 to December 31 is 23 */
  function daysTo(iso) { var p = iso.split("-"), d = new Date(+p[0], +p[1] - 1, +p[2]), n = new Date(); n.setHours(0, 0, 0, 0); return Math.round((d - n) / 864e5); }
  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }

  /* income chips: shared by every page */
  function paintLevel() {
    $$(".chip[data-level]").forEach(function (c) { c.setAttribute("aria-pressed", String(+c.dataset.level === level)); });
    $$("[data-v]").forEach(function (el) {
      var v = el.dataset.v.split(",").map(Number), out = $(".amt", el), om = $(".amt-m", el), mt = $(".meter", el);
      if (!isNaN(v[level])) {
        var t = v[level] < 1 ? "$0" : money(v[level]);
        if (out) out.textContent = t; if (om) om.textContent = t; if (mt) mt.dataset.n = meter(v[level]);
      }
      var m = el.dataset.m ? el.dataset.m.split(",").map(Number) : null, up = $(".upto", el);
      if (up && m && !up.dataset.fixed) { up.textContent = "up to " + money(m[level]); up.hidden = m[level] <= v[level] + 1; }
    });
    $$(".worth").forEach(function (t) {
      $$("tr", t).forEach(function (tr) { $$("th,td", tr).forEach(function (c, i) { c.classList.toggle("on", i === level + 1); }); });
    });
    $$("[data-income-label]").forEach(function (el) { el.textContent = money(LEVELS[level]); });
  }
  document.addEventListener("click", function (e) {
    var c = e.target.closest(".chip[data-level]");
    if (c) { level = +c.dataset.level; levelSet = true; store.set("lbl-level", level); store.set("lbl-level-set", true); var ln = $("#lvl-note"); if (ln) ln.hidden = true; paintLevel(); if (window.lblApply) window.lblApply(); }
    var k = e.target.closest(".keep, .keepbtn");
    if (k) {
      var slug = k.dataset.slug, i = kept.indexOf(slug);
      if (i < 0) kept.push(slug); else kept.splice(i, 1);
      store.set("lbl-kept", kept); paintKept(); if (window.lblApply) window.lblApply();
    }
  });
  function paintKept() {
    $$(".keep, .keepbtn").forEach(function (b) {
      var on = kept.indexOf(b.dataset.slug) >= 0;
      b.setAttribute("aria-pressed", String(on));
      if (b.classList.contains("keepbtn")) b.textContent = on ? "On my list" : "Add to my list";
      else b.setAttribute("aria-label", (on ? "Remove " : "Add ") + (b.dataset.label || "this") + (on ? " from" : " to") + " my list");
    });
    $$("[data-kept-count]").forEach(function (el) { el.textContent = kept.length; });
  }

  /* headline clock: the next deadline that has not passed */
  var clock = $("#clock");
  if (clock) {
    var next = JSON.parse(clock.dataset.clock).filter(function (c) { return daysTo(c[0]) >= 0; })[0];
    if (next) { var dd = daysTo(next[0]); clock.textContent = next[1].replace("{d}", dd > 1 ? dd + " days" : dd === 1 ? "1 day" : "hours"); }
    else clock.textContent = "";
  }
  /* days until each deadline */
  $$("[data-until]").forEach(function (el) {
    var days = daysTo(el.dataset.until);
    el.textContent = days > 1 ? "in " + days + " days" : days === 1 ? "tomorrow" : days === 0 ? "today" : "passed";
    if (days >= 0 && days <= 45) el.closest("a,div").classList.add("soon");
    if (days < 0 && el.closest("#ye-block")) el.closest("#ye-block").hidden = true;
  });

  function fits(who, picked) {
    if (who.indexOf("everyone") >= 0) return true;
    var w = " " + who + " ";
    return picked.some(function (x) { return w.indexOf(" " + x + " ") >= 0; });
  }
  /* deadlines page: situation buttons shrink each dated list */
  var dated = $("#dated");
  if (dated) {
    var dwho = [];
    document.addEventListener("click", function (e) {
      var c = e.target.closest(".chip[data-who]"); if (!c) return;
      var i = dwho.indexOf(c.dataset.who); if (i < 0) dwho.push(c.dataset.who); else dwho.splice(i, 1);
      c.setAttribute("aria-pressed", String(i < 0));
      $$(".daygroup", dated).forEach(function (g) {
        var n = 0;
        var ul = $(".rows", g), all = $$(".row", g);
        if (!g.dataset.kept) { all.forEach(function (r, i) { r.dataset.i = i; }); g.dataset.kept = 1; }
        // what was picked comes first, then what fits most people
        all.sort(function (a, b) {
          var x = dwho.length && a.dataset.who.indexOf("everyone") < 0 ? 0 : 1, y = dwho.length && b.dataset.who.indexOf("everyone") < 0 ? 0 : 1;
          return x - y || a.dataset.i - b.dataset.i;
        }).forEach(function (r) { ul.appendChild(r); var ok = !dwho.length || fits(r.dataset.who, dwho); r.hidden = !ok; if (ok) n++; });
        g.hidden = n === 0; var out = $("h2 .n", g); if (out) out.textContent = n + (n === 1 ? " break" : " breaks");
      });
    });
  }
  /* index: search, filters, sort */
  var list = $("#list");
  if (list) {
    var rows = $$(".row", list), q = $("#q"), fTopic = $("#f-topic"), fWhen = $("#f-when"), fStatus = $("#f-status"),
        sort = $("#sort"), mine = $("#mine"), count = $("#count"), parts = $$(".part", list);
    var onlyMine = false, onlyMoves = false, whos = [], moves = $("#moves");
    function state() { return { q: q.value.trim().toLowerCase(), who: whos.join(","), topic: fTopic.value, when: fWhen.value, status: fStatus.value, sort: sort.value }; }
    window.lblApply = function () {
      var s = state(), shown = 0;
      rows.forEach(function (r) {
        var ok = true, d = r.dataset;
        if (s.q && d.text.indexOf(s.q) < 0) ok = false;
        if (whos.length && !fits(d.who, whos)) ok = false;
        if (s.topic && d.topic !== s.topic) ok = false;
        if (s.when && d.when !== s.when && !(s.when === "year-end" && d.date && d.date <= "2026-12-31")) ok = false;
        if (s.status === "ontario" ? d.jur === "federal" : s.status && d.status !== s.status) ok = false;
        if (onlyMine && kept.indexOf(d.slug) < 0) ok = false;
        if (onlyMoves && d.kind !== "strategy") ok = false;
        r.hidden = !ok; if (ok) shown++;
      });
      var flat = $("#flat");
      if (s.sort === "topic") {
        flat.hidden = true;
        parts.forEach(function (p) {
          var ul = $(".rows", p);
          rows.filter(function (r) { return (r.dataset.status === "ended" ? "Ended" : r.dataset.topic) === p.dataset.topic; }).forEach(function (r) { ul.appendChild(r); });
          var n = $$(".row:not([hidden])", p).length; p.hidden = n === 0; $("h2 span", p).textContent = n + (n === 1 ? " break" : " breaks");
        });
      } else {
        parts.forEach(function (p) { p.hidden = true; });
        flat.hidden = false;
        var key = s.sort === "worth" ? function (r) { if (r.dataset.status !== "law") return 3; if (r.dataset.narrow) return 2; var v = (r.dataset.v || "").split(","); return -(+v[level] || 0); }
                : s.sort === "date" ? function (r) { return r.dataset.date || "9999"; }
                : function (r) { return r.dataset.name; };
        rows.slice().sort(function (a, b) { var x = key(a), y = key(b); return x < y ? -1 : x > y ? 1 : a.dataset.name < b.dataset.name ? -1 : 1; })
            .forEach(function (r) { flat.appendChild(r); });
      }
      var filtered = s.q || s.who || s.topic || s.when || s.status || onlyMine || onlyMoves;
      var live = rows.filter(function (r) { return !r.hidden && r.dataset.status !== "ended"; }).length, gone = shown - live;
      count.textContent = filtered ? live + " of " + count.dataset.live + (live === 1 ? " fits" : " fit") + (gone ? ", plus " + gone + " that " + (gone === 1 ? "has" : "have") + " ended" : "") : count.dataset.all;
      moves.setAttribute("aria-pressed", String(onlyMoves));
      $$(".chip[data-who]").forEach(function (c) { c.setAttribute("aria-pressed", String(whos.indexOf(c.dataset.who) >= 0)); });
      paintSlip();
      $("#clear").hidden = !filtered;
      $("#none").hidden = shown > 0;
      var h = []; ["who", "topic", "when", "status"].forEach(function (k) { if (s[k]) h.push(k + "=" + encodeURIComponent(s[k])); });
      if (s.q) h.push("q=" + encodeURIComponent(s.q)); if (s.sort !== "topic") h.push("sort=" + s.sort); if (onlyMoves) h.push("kind=moves");
      history.replaceState(null, "", h.length ? "#" + h.join("&") : location.pathname + location.search);
    };
    /* the two panels: what to do first, in the order most people can use it */
    var bySlug = {}; rows.forEach(function (r) { bySlug[r.dataset.slug] = r; });
    function choose(ol, n, seen, pad, loose) {
      var start = JSON.parse(ol.dataset.start), pick = whos.length ? whos : ["employee"], fit = [];
      var lists = pick.map(function (w) { return start[w] || []; });
      if (pad) lists.push(start.employee || []);
      function take(slug) {
        var r = slug && bySlug[slug]; if (!r || seen[slug] || fit.length >= n || r.dataset.status !== "law") return;
        // a planning move with no single honest figure still belongs in the second panel
        if (!r.dataset.v) { if (loose || r.dataset.flag) { seen[slug] = 1; fit.push({ r: r, v: null }); } return; }
        if (loose && r.dataset.asset && level === 0) return;   // a $100,000 move is not a $40,000 household's first idea
        var v = +(r.dataset.v.split(",")[level]) || 0; if (v < 1) return;
        if (r.dataset.mask && r.dataset.mask.split(",")[level] === "0") return;
        seen[slug] = 1; fit.push({ r: r, v: v });
      }
      // one from each picked situation in turn, so no situation crowds out another
      var longest = Math.max.apply(null, lists.map(function (l) { return l.length; }).concat([0]));
      for (var i = 0; i < longest && fit.length < n; i++) lists.forEach(function (l, j) { if (!pad || j < lists.length - 1) take(l[i]); });
      if (pad) lists[lists.length - 1].forEach(take);
      return fit;
    }
    function line(x, catchLine) {
      var li = document.createElement("li"), w = document.createElement("span"), a = document.createElement("a"), sm = document.createElement("small"), b = document.createElement("b"), ex = null;
      w.className = "what"; a.href = $(".row-main", x.r).getAttribute("href"); a.textContent = $(".row-name", x.r).textContent;
      if (x.v === null) { b.textContent = "depends"; b.className = "varies"; } else b.textContent = money(x.v);
      var sc = $(".scen", x.r);
      if (x.v !== null) {   // say what kind of money the figure is, on every line
        var nt = $(".nat", x.r), tag = document.createElement("span"); tag.className = "nat"; tag.textContent = nt ? nt.textContent : "tax saved"; b.appendChild(tag);
      }
      if (catchLine) {
        var rk = document.createElement("em"), words = JSON.parse($("#top3").dataset.risk), n = x.r.dataset.risk || "2";
        rk.className = "risk r" + n; rk.textContent = words[n];
        sm.appendChild(rk); sm.appendChild(document.createTextNode(" " + (x.r.dataset.catch || "See the entry for the catch.")));
        if (x.v !== null && sc) { var ex = document.createElement("small"); ex.className = "cond"; ex.textContent = "Example: " + sc.textContent; }
      } else {
        sm.textContent = sc ? sc.textContent : "";
      }
      w.appendChild(a); w.appendChild(sm); if (ex) w.appendChild(ex);
      if (!catchLine && x.r.dataset.need) { var cd = document.createElement("small"); cd.className = "cond"; cd.textContent = x.r.dataset.need; w.appendChild(cd); }
      if (!catchLine) li.appendChild($(".lineno", x.r).cloneNode(true));
      li.dataset.slug = x.r.dataset.slug; li.appendChild(w); li.appendChild(b); return li;
    }
    function paintSlip() {
      var ol = $("#top5"), ye = $("#top-ye"), b3 = $("#top3"); if (!ol) return;
      var seen = {}, pick = whos.length ? whos : ["employee"];
      // a lower income gets no padding from the employee list: a charitable gift is not their December job
      var first = $("#ye-block").hidden ? [] : choose(ye, 3, seen, pick.indexOf("low-income") < 0);
      ye.textContent = ""; first.forEach(function (x) { ye.appendChild(line(x)); });
      var lowOnly = !first.length && pick.indexOf("low-income") >= 0 && !$("#ye-block").hidden;
      if (lowOnly) { var nl = document.createElement("li"); nl.className = "none"; nl.textContent = "Nothing most people with a lower income can use closes on December 31. The payments and credits below come when you file your 2026 return, so file even if you owe no tax."; ye.appendChild(nl); }
      var fit = choose(ol, Math.max(3, 4 - first.length), seen, false);
      $("#ye-block").classList.toggle("empty", !first.length && !lowOnly);
      ol.textContent = ""; fit.forEach(function (x) { ol.appendChild(line(x)); });
      // two lines that come from the same fees add up: say so on both
      var shown = $$("li[data-slug]", ye).concat($$("li[data-slug]", ol));
      shown.forEach(function (li) {
        var r = bySlug[li.dataset.slug], other = r && r.dataset.adds;
        if (!other || !shown.some(function (m) { return m.dataset.slug === other; })) return;
        var s = document.createElement("small"); s.className = "cond";
        s.textContent = "Comes from the same child-care fees as " + $(".row-name", bySlug[other]).textContent + ". These two add.";
        $(".what", li).appendChild(s);
      });
      if (!fit.length) { var li = document.createElement("li"); li.className = "none"; li.textContent = "At this income the usual claims here are phased out or have no worked figure. The full list below still shows what fits you."; ol.appendChild(li); }
      // pad with the employee list only for an employee or an investor: others get their own moves, not a stranger's
      var bold = choose(b3, 6, {}, pick.some(function (w) { return w === "employee" || w === "investor"; }), true);
      var plain = JSON.parse(b3.dataset.plain || "[]");
      bold.forEach(function (x) { if (plain.indexOf(x.r.dataset.slug) >= 0) x.v = null; });
      // best fit first: the order of each situation's list, which puts the moves most of them can use on top
      b3.textContent = ""; bold.forEach(function (x) { b3.appendChild(line(x, true)); });
      $("#bolder").hidden = !bold.length;
      var names = pick.map(function (w) { var c = $('.chip[data-who="' + w + '"]'); return c && c.dataset.phrase ? c.dataset.phrase : w; });
      $("#slip-who").textContent = names.length > 1 ? names.slice(0, -1).join(", ") + " and " + names[names.length - 1] : names[0];
    }
    function readHash() {
      location.hash.slice(1).split("&").forEach(function (kv) {
        var p = kv.split("="), v = decodeURIComponent(p[1] || "");
        var el = { topic: fTopic, when: fWhen, status: fStatus, q: q, sort: sort }[p[0]];
        if (el && v) el.value = v;
        if (p[0] === "who") whos = v ? v.split(",") : [];
        if (p[0] === "kind") onlyMoves = v === "moves";
      });
    }
    readHash();
    window.addEventListener("hashchange", function () { readHash(); window.lblApply(); });
    [q, fTopic, fWhen, fStatus, sort].forEach(function (el) { el.addEventListener("input", window.lblApply); });
    var mf = $("#more-filters"), more = $("#more");
    mf.addEventListener("click", function () { var open = more.classList.toggle("open"); mf.setAttribute("aria-expanded", String(open)); });
    moves.addEventListener("click", function () { onlyMoves = !onlyMoves; window.lblApply(); });
    mine.addEventListener("click", function () { onlyMine = !onlyMine; mine.setAttribute("aria-pressed", String(onlyMine)); window.lblApply(); });
    document.addEventListener("click", function (e) {
      if (e.target.id === "clear") { q.value = ""; whos = []; fTopic.value = ""; fWhen.value = ""; fStatus.value = ""; onlyMine = false; onlyMoves = false; mine.setAttribute("aria-pressed", "false"); window.lblApply(); }
      if (e.target.id === "moves-more") { e.preventDefault(); onlyMoves = true; sort.value = "worth"; window.lblApply(); $("#tools").scrollIntoView(); }
      if (e.target.id === "who-more") { var box = e.target.parentNode, op = box.classList.toggle("open"); e.target.setAttribute("aria-expanded", String(op)); e.target.textContent = op ? "Fewer" : "More situations"; }
      var wc = e.target.closest(".chip[data-who]");
      if (wc) {
        var i = whos.indexOf(wc.dataset.who); if (i < 0) whos.push(wc.dataset.who); else whos.splice(i, 1);
        // the cash benefits for a lower income or a renter are $0 in the $75,000 examples, so show $40,000 unless the reader chose an income
        if (i < 0 && (wc.dataset.who === "low-income" || wc.dataset.who === "renter") && !levelSet && level !== 0) {
          level = 0; store.set("lbl-level", 0); paintLevel(); var ln = $("#lvl-note"); if (ln) ln.hidden = false;
        }
        window.lblApply();
      }
      if (e.target.id === "slip-more") { e.preventDefault(); if (!whos.length) whos = ["employee"]; sort.value = "worth"; window.lblApply(); $("#tools").scrollIntoView(); }
      var jump = e.target.closest("[data-when]");
      if (jump && jump.tagName === "A") { e.preventDefault(); fWhen.value = jump.dataset.when; sort.value = "worth"; window.lblApply(); $(".tools").scrollIntoView(); }
    });
  }
  var cp = $("#copy-prompt"), cf = $("#copy-full"), pre = $("#prompt");
  if (pre && /^https?:/.test(location.protocol)) {
    // Put this site's real address into the prompt, wherever it ends up being hosted.
    pre.textContent = pre.textContent.split("(this site's address)/").join(new URL(".", location.href).href);
  }
  function copied(btn, label) { var old = btn.textContent; btn.textContent = label; setTimeout(function () { btn.textContent = old; }, 2500); }
  if (cp) cp.addEventListener("click", function () {
    navigator.clipboard.writeText(pre.textContent).then(function () { copied(cp, "Copied"); });
  });
  if (cf) cf.addEventListener("click", function () {
    fetch("breaks.md").then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); }).then(function (md) {
      var base = /^https?:/.test(location.protocol) ? new URL(".", location.href).href : "";
      if (base) md = md.split("](breaks/").join("](" + base + "breaks/");
      var text = pre.textContent + "\n\nHere is the dataset, pasted in full so you do not need to open any link to do steps 1 to 5. Each heading links to the longer entry with its quoted sources; ask me to paste one if you need it and cannot open it.\n\n" + md;
      return navigator.clipboard.writeText(text);
    }).then(function () { copied(cf, "Copied, with the data"); })
      .catch(function () { copied(cf, "Could not load the data. Use the other button"); });
  });
  var pr = $("#print");
  if (pr) pr.addEventListener("click", function () { window.print(); });

  paintLevel(); paintKept(); if (window.lblApply) window.lblApply();
})();
