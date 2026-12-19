/* Floodlight: night session behaviour. Plain JS, no dependencies. */
(function () {
  "use strict";
  window.__prcReady = true;
  var root = document.documentElement;
  root.classList.add("js");
  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var coarse = window.matchMedia("(hover: none), (pointer: coarse)").matches;
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };

  /* ---------------------------------------------------------- header + menus */
  var header = $("#site-header");
  var burger = $(".prc-burger");
  var nav = $("#prc-nav");
  function onScroll() { if (header) header.classList.toggle("is-scrolled", window.scrollY > 40); }
  onScroll();
  window.addEventListener("scroll", onScroll, { passive: true });

  if (burger && nav) {
    burger.addEventListener("click", function () {
      var open = burger.getAttribute("aria-expanded") !== "true";
      burger.setAttribute("aria-expanded", open);
      nav.classList.toggle("is-open", open);
    });
  }
  $$(".wp-block-navigation-submenu__toggle").forEach(function (b) {
    b.addEventListener("click", function () {
      var sub = b.parentNode.querySelector(".wp-block-navigation__submenu-container");
      var open = b.getAttribute("aria-expanded") !== "true";
      b.setAttribute("aria-expanded", open);
      if (sub) sub.classList.toggle("is-open", open);
    });
  });
  document.addEventListener("keydown", function (ev) {
    if (ev.key !== "Escape") return;
    $$(".is-open").forEach(function (el) { el.classList.remove("is-open"); });
    $$("[aria-expanded=true]").forEach(function (el) { el.setAttribute("aria-expanded", "false"); });
  });

  /* ---------------------------------------------------------- live status (Eastern time) */
  function pad2(n) { return (n < 10 ? "0" : "") + n; }
  function parseHM(s) { var p = s.split(":"); return +p[0] * 60 + +p[1]; }
  function label(mins) {
    var h = Math.floor(mins / 60), m = mins % 60, ap = h >= 12 ? "pm" : "am";
    var h12 = h % 12 === 0 ? 12 : h % 12;
    return h12 + ":" + pad2(m) + " " + ap;
  }
  function easternNow() {
    try {
      var parts = new Intl.DateTimeFormat("en-US", { timeZone: "America/New_York", weekday: "short", hour: "numeric", minute: "numeric", hourCycle: "h23" }).formatToParts(new Date());
      var o = {};
      parts.forEach(function (p) { o[p.type] = p.value; });
      return { day: o.weekday, mins: (+o.hour % 24) * 60 + +o.minute };
    } catch (err) { return null; }
  }
  function updateStatus() {
    var now = easternNow();
    if (!now) return;
    $$("[data-status]").forEach(function (el) {
      var open = parseHM(el.getAttribute("data-open"));
      var weekend = now.day === "Sat" || now.day === "Sun";
      var close = parseHM(el.getAttribute(weekend ? "data-close-weekend" : "data-close-weekday"));
      var state, text;
      if (now.mins < open) { state = "closed"; text = "Opens at " + label(open); }
      else if (now.mins >= close) { state = "closed"; text = "Lights out for tonight. Opens at " + label(open); }
      else if (close - now.mins <= 60) { state = "soon"; text = "Closing soon: lights out at " + label(close); }
      else { state = "open"; text = "Courts lit until " + label(close); }
      el.setAttribute("data-state", state);
      var t = el.querySelector(".prc-status__text");
      if (t) t.textContent = text;
    });
  }
  updateStatus();
  setInterval(updateStatus, 60000);

  /* ---------------------------------------------------------- live weather (fails silently) */
  function weatherSetup() {
    var box = $("[data-weather]");
    if (!box || !window.fetch) return;
    var KEY = "prc-weather";
    function show(d) {
      var t = Math.round(d.temperature_2m), wet = d.precipitation > 0 || (d.weather_code >= 51);
      var cold = t < 45, windy = d.wind_speed_10m >= 20;
      var q, a;
      if (wet || cold || windy) {
        q = "Stay inside tonight?";
        a = t + "\u00b0F in Princeton" + (wet ? " and wet" : cold ? " and cold" : " and windy") + ". Six indoor courts are lit and dry.";
        box.classList.add("is-cold");
      } else {
        q = "Good night for it.";
        a = t + "\u00b0F in Princeton right now. Indoors or out, the courts are ready.";
      }
      box.querySelector(".prc-weather__q").textContent = q;
      box.querySelector(".prc-weather__a").textContent = a;
      box.hidden = false;
    }
    try {
      var c = JSON.parse(sessionStorage.getItem(KEY) || "null");
      if (c && Date.now() - c.at < 15 * 60000) { show(c.d); return; }
    } catch (err) { /* ignore */ }
    var url = "https://api.open-meteo.com/v1/forecast?latitude=40.3808&longitude=-74.5853&current=temperature_2m,precipitation,wind_speed_10m,weather_code&temperature_unit=fahrenheit&wind_speed_unit=mph&timezone=America%2FNew_York";
    fetch(url).then(function (r) { return r.ok ? r.json() : Promise.reject(); }).then(function (j) {
      if (!j || !j.current || typeof j.current.temperature_2m !== "number") return;
      try { sessionStorage.setItem(KEY, JSON.stringify({ at: Date.now(), d: j.current })); } catch (err) { /* ignore */ }
      show(j.current);
    }).catch(function () { /* silent */ });
  }
  weatherSetup();

  /* ---------------------------------------------------------- reveal, counters */
  function countUp(el) {
    var target = parseFloat(el.textContent);
    if (isNaN(target) || reduced) return;
    var t0 = null, dur = 700;
    function step(ts) {
      if (t0 === null) t0 = ts;
      var k = Math.min(1, (ts - t0) / dur), eased = 1 - Math.pow(1 - k, 3);
      el.textContent = Math.round(target * eased);
      if (k < 1) requestAnimationFrame(step); else el.textContent = target;
    }
    requestAnimationFrame(step);
    setTimeout(function () { el.textContent = target; }, dur + 500); /* if frames are throttled */
  }
  var revealEls = $$(".reveal");
  if ("IntersectionObserver" in window && !reduced) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        en.target.classList.add("in");
        $$("[data-count]", en.target).forEach(countUp);
        io.unobserve(en.target);
      });
    }, { rootMargin: "0px 0px -3% 0px", threshold: 0.02 });
    revealEls.forEach(function (el) { io.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add("in"); });
  }

  /* failsafe: whatever frames did or did not fire, settle every reveal and counter */
  var finals = $$("[data-count]").map(function (el) { return el.textContent; });
  setTimeout(function () {
    root.classList.add("settled");
    revealEls.forEach(function (el) { el.classList.add("in"); });
    $$("[data-count]").forEach(function (el, i) { el.textContent = finals[i]; });
  }, 1200);

  /* ---------------------------------------------------------- program filter */
  var filter = $(".prc-filter");
  if (filter) {
    filter.hidden = false;
    filter.addEventListener("click", function (ev) {
      var b = ev.target.closest("button[data-filter]");
      if (!b) return;
      var f = b.getAttribute("data-filter");
      $$("button", filter).forEach(function (x) { var on = x === b; x.classList.toggle("is-on", on); x.setAttribute("aria-pressed", on); });
      $$(".prc-program").forEach(function (c) {
        var show = f === "all" || c.getAttribute("data-audience") === f;
        c.hidden = !show;
        if (show) c.classList.add("in");
      });
    });
  }

  /* ---------------------------------------------------------- 3D tilt (fine pointers only) */
  if (!reduced) {
    $$("[data-tilt]").forEach(function (el) {
      var raf = 0, ev;
      function apply() {
        raf = 0;
        var r = el.getBoundingClientRect();
        var px = (ev.clientX - r.left) / r.width, py = (ev.clientY - r.top) / r.height;
        el.style.setProperty("--ry", ((px - 0.5) * 7).toFixed(2) + "deg");
        el.style.setProperty("--rx", ((0.5 - py) * 7).toFixed(2) + "deg");
        el.style.setProperty("--gx", (px * 100).toFixed(1) + "%");
        el.style.setProperty("--gy", (py * 100).toFixed(1) + "%");
      }
      el.addEventListener("pointermove", function (e) {
        if (e.pointerType !== "mouse") return;
        ev = e; el.classList.add("is-tilting");
        if (!raf) raf = requestAnimationFrame(apply);
      });
      el.addEventListener("pointerleave", function () {
        el.classList.remove("is-tilting");
        el.style.setProperty("--rx", "0deg"); el.style.setProperty("--ry", "0deg");
      });
    });
  }

  /* ---------------------------------------------------------- hero: floodlights + spotlight */
  var hero = $("[data-hero]");
  if (!hero) return;
  var canvas = $(".prc-hero__lights", hero);
  var ctx = canvas && canvas.getContext ? canvas.getContext("2d") : null;
  var W = 0, H = 0, SCALE = 0.5, LAMPS = 6;
  var start = performance.now();
  var visible = true;

  function resize() {
    if (!canvas) return;
    var r = hero.getBoundingClientRect();
    W = Math.max(1, Math.round(r.width * SCALE)); H = Math.max(1, Math.round(r.height * SCALE));
    canvas.width = W; canvas.height = H;
  }

  function lampLevel(t, i) {
    var s = t - (0.35 + i * 0.42);              /* seconds since this lamp was switched on */
    if (s <= 0) return 0;
    var warm = Math.min(1, s / 1.8); warm = warm * warm * (3 - 2 * warm);
    var flick = s < 1.4 ? 0.55 + 0.45 * Math.abs(Math.sin(s * 41 + i * 2.3) * Math.sin(s * 17 + i)) : 1;
    var breathe = s > 1.8 ? 0.94 + 0.06 * Math.sin(t * 0.9 + i) : 1;
    return warm * flick * breathe;
  }

  var lastP = -1;
  function drawLights(t, still) {
    if (!ctx) return;
    ctx.clearRect(0, 0, W, H);
    ctx.globalCompositeOperation = "lighter";
    var heroLit = 0;
    for (var i = 0; i < LAMPS; i++) {
      var lvl = still ? 1 : lampLevel(t, i);
      heroLit += lvl;
      if (lvl <= 0.001) continue;
      var x = W * (i + 0.5) / LAMPS;
      var y = -4 * SCALE;
      var sweep = still ? Math.sin(i * 1.7) * W * 0.03 : Math.sin(t * 0.32 + i * 1.3) * W * 0.07;
      var spread = W * 0.1;
      var bx = x + sweep, by = H * 1.02;
      /* beam */
      var g = ctx.createLinearGradient(x, 0, bx, by);
      g.addColorStop(0, "rgba(255,226,170," + (0.32 * lvl) + ")");
      g.addColorStop(0.45, "rgba(255,200,120," + (0.1 * lvl) + ")");
      g.addColorStop(1, "rgba(255,190,100,0)");
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.moveTo(x - 7 * SCALE, y); ctx.lineTo(x + 7 * SCALE, y);
      ctx.lineTo(bx + spread, by); ctx.lineTo(bx - spread, by);
      ctx.closePath(); ctx.fill();
      /* lamp glow */
      var rad = Math.max(60, W * 0.09);
      var gl = ctx.createRadialGradient(x, 6, 0, x, 6, rad);
      gl.addColorStop(0, "rgba(255,247,225," + (0.95 * lvl) + ")");
      gl.addColorStop(0.2, "rgba(255,214,140," + (0.4 * lvl) + ")");
      gl.addColorStop(1, "rgba(255,180,80,0)");
      ctx.fillStyle = gl;
      ctx.fillRect(x - rad, 0, rad * 2, rad * 1.4);
    }
    /* once the first lamps are on the room warms up */
    if (!still) {
      var ready = heroLit / LAMPS;
      if (ready > 0.25 && !hero.classList.contains("is-lit")) hero.classList.add("is-lit");
    }
  }

  /* spotlight state */
  var pointer = { x: 0.7, y: 0.5, tx: 0.7, ty: 0.5, active: false };
  function setSpot(px, py) {
    var r = hero.getBoundingClientRect();
    hero.style.setProperty("--mx", (px * r.width).toFixed(1) + "px");
    hero.style.setProperty("--my", (py * r.height).toFixed(1) + "px");
  }

  if (reduced) {
    hero.classList.add("is-lit");
    resize(); drawLights(0, true);
    window.addEventListener("resize", function () { resize(); drawLights(0, true); });
    return;
  }

  resize();
  window.addEventListener("resize", resize);
  hero.addEventListener("pointermove", function (e) {
    if (e.pointerType === "touch") return;
    var r = hero.getBoundingClientRect();
    pointer.tx = (e.clientX - r.left) / r.width; pointer.ty = (e.clientY - r.top) / r.height; pointer.active = true;
  });
  hero.addEventListener("pointerleave", function () { pointer.active = false; });

  var running = false, rafId = 0;
  var lastFrame = 0;
  function frame(now) {
    rafId = 0;
    now = performance.now(); lastFrame = now;
    if (!visible || document.hidden) { running = false; return; }
    var t = (now - start) / 1000;
    drawLights(t, false);
    if (!pointer.active || coarse) {
      /* slow automatic drift: touch devices, and idle mouse */
      var d = t * 0.16;
      pointer.tx = 0.5 + 0.34 * Math.sin(d) ; pointer.ty = 0.55 + 0.2 * Math.sin(d * 1.7 + 1);
    }
    pointer.x += (pointer.tx - pointer.x) * (pointer.active && !coarse ? 0.18 : 0.04);
    pointer.y += (pointer.ty - pointer.y) * (pointer.active && !coarse ? 0.18 : 0.04);
    setSpot(pointer.x, pointer.y);
    rafId = requestAnimationFrame(frame);
  }
  function go() { if (!running && visible && !document.hidden) { running = true; rafId = requestAnimationFrame(frame); } }
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (en) { visible = en[0].isIntersecting; if (visible) go(); }, { threshold: 0 }).observe(hero);
  }
  document.addEventListener("visibilitychange", go);
  /* backstop: if animation frames are throttled (background renderers, some embeds) keep the lights ticking at a low rate */
  setInterval(function () { if (running && visible && !document.hidden && performance.now() - lastFrame > 200) { if (rafId) cancelAnimationFrame(rafId); frame(); } }, 100);
  /* safety: if the page never gets lit by the lamp curve, still show content */
  setTimeout(function () {
    hero.classList.add("is-lit");
    if (performance.now() - lastFrame > 1500) { /* frames throttled: settle on the finished still */
      drawLights(0, true);
    }
  }, 3500);
  go();
})();
