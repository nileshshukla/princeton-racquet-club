/* Topspin: motion layer. Everything here is an enhancement; the page is complete without it. */
(function () {
  'use strict';
  var root = document.documentElement;
  root.classList.add('js');
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var FORCE = function () { return null; };
  var clamp = function (v, a, b) { return Math.min(b, Math.max(a, v)); };
  var vh = function () { return Math.min(window.innerHeight || document.documentElement.clientHeight, 1000); };

  /* scroll bus: one rAF-throttled scroll listener for everything */
  var subs = [];
  var ticking = false;
  function onScroll() {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(function () {
      ticking = false;
      for (var i = 0; i < subs.length; i++) { try { subs[i](); } catch (e) { /* keep going */ } }
    });
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll, { passive: true });

  function safe(fn) { try { fn(); } catch (e) { /* enhancement only */ } }

  /* ------------------------------------------------ header: hide on scroll down, show on up */
  safe(function () {
    var header = $('[data-header]');
    if (!header) return;
    var last = window.scrollY, acc = 0;
    subs.push(function () {
      var y = window.scrollY, d = y - last;
      last = y;
      if (header.classList.contains('is-open') || header.contains(document.activeElement) && document.activeElement !== document.body && header.matches(':focus-within')) { header.classList.remove('is-hidden'); return; }
      if (y < 120) { header.classList.remove('is-hidden'); acc = 0; return; }
      if (reduced.matches) return;
      acc = (d > 0) === (acc > 0) ? acc + d : d;
      if (acc > 24) header.classList.add('is-hidden');
      else if (acc < -12) header.classList.remove('is-hidden');
    });
  });

  /* ------------------------------------------------ mobile menu and dropdowns */
  safe(function () {
    var header = $('[data-header]');
    var btn = $('[data-menu]');
    if (!header || !btn) return;
    function setMenu(open) {
      header.classList.toggle('is-open', open);
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      btn.querySelector('.menu-btn__label').textContent = open ? 'Close' : 'Menu';
    }
    btn.addEventListener('click', function () { setMenu(btn.getAttribute('aria-expanded') !== 'true'); });
    document.addEventListener('keydown', function (e) {
      if (e.key !== 'Escape') return;
      if (header.classList.contains('is-open')) { setMenu(false); btn.focus(); }
      $$('.has-child.is-open').forEach(function (li) { li.classList.remove('is-open'); li.querySelector('.sub-toggle').setAttribute('aria-expanded', 'false'); });
    });
    $$('.has-child', header).forEach(function (li) {
      var t = li.querySelector('.sub-toggle');
      t.addEventListener('click', function () {
        var open = !li.classList.contains('is-open');
        li.classList.toggle('is-open', open);
        t.setAttribute('aria-expanded', open ? 'true' : 'false');
      });
    });
    document.addEventListener('click', function (e) {
      if (!header.contains(e.target)) $$('.has-child.is-open').forEach(function (li) { li.classList.remove('is-open'); li.querySelector('.sub-toggle').setAttribute('aria-expanded', 'false'); });
    });
  });

  /* ------------------------------------------------ reading progress (inner pages) */
  safe(function () {
    if (document.body.classList.contains('kind-front-page')) return;
    var article = $('.page-article') || document.body;
    subs.push(function () {
      var r = article.getBoundingClientRect();
      var total = r.height - vh() * 0.6;
      var p = total > 0 ? clamp(-r.top / total, 0, 1) : 0;
      root.style.setProperty('--read', p.toFixed(4));
    });
  });

  /* ------------------------------------------------ hero: ball tied to scroll */
  safe(function () {
    var hero = $('[data-hero]');
    var svg = $('[data-art]');
    if (!hero || !svg) return;
    var stage = $('.hero__stage', hero);
    var court = $('[data-court]', svg), trail = $('[data-trail]', svg), ballEl = $('[data-ball]', svg);
    var spin = $('[data-spin]', svg), shadow = $('[data-shadow]', svg), marks = $('[data-marks]', svg), service = $('[data-service]', svg);
    var NS = 'http://www.w3.org/2000/svg';
    var geo = null, len = 1, markEls = [];
    // the visible dotted trail is a clone so the measuring path can stay invisible
    var clone = trail.cloneNode(false);
    clone.removeAttribute('data-trail');
    clone.setAttribute('class', 'trail-path');
    trail.parentNode.insertBefore(clone, trail);
    trail.style.stroke = 'none';

    function wobble(x0, x1, y, amp) {
      var d = 'M' + x0 + ' ' + y, steps = 12, i, seed = 7;
      for (i = 1; i <= steps; i++) {
        seed = (seed * 9301 + 49297) % 233280;
        var yy = y + (seed / 233280 - 0.5) * amp;
        var xx = x0 + (x1 - x0) * i / steps;
        d += ' L' + xx.toFixed(1) + ' ' + yy.toFixed(1);
      }
      return d;
    }
    function build() {
      svg.classList.add('is-live');
      var W = svg.clientWidth, H = svg.clientHeight;
      if (!W || !H) return;
      svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H);
      svg.setAttribute('preserveAspectRatio', 'none');
      var narrow = W < 760;
      var g = H - (narrow ? Math.min(90, H * 0.1) : Math.max(70, H * 0.14));
      var R = clamp(W * 0.018, 15, 26);
      court.setAttribute('d', 'M-20 ' + g + ' C' + (W * .25) + ' ' + (g - 4) + ' ' + (W * .5) + ' ' + (g + 4) + ' ' + (W * .75) + ' ' + (g - 2) + ' S' + (W * 1.0) + ' ' + (g + 2) + ' ' + (W + 20) + ' ' + g);
      court.setAttribute('d', wobble(-20, W + 20, g, 5));
      service.setAttribute('d', 'M' + (W * .86) + ' ' + g + ' C' + (W * .86 + 4) + ' ' + (g - 30) + ' ' + (W * .86 - 3) + ' ' + (g - 60) + ' ' + (W * .86 + 1) + ' ' + (g - 90));
      var cx = [0.24, 0.45, 0.63, 0.77, 0.88].map(function (f) { return W * f; });
      var ap = [0.56, 0.36, 0.22, 0.12].map(function (f) { return (g - 20) * f; });
      var d = 'M' + (-W * 0.04) + ' ' + (H * 0.1) + ' Q' + (W * 0.10) + ' ' + (H * 0.05) + ' ' + cx[0] + ' ' + g;
      for (var i = 0; i < 4; i++) {
        var mid = (cx[i] + cx[i + 1]) / 2;
        d += ' Q' + mid + ' ' + (g - ap[i] * 2) + ' ' + cx[i + 1] + ' ' + g;
      }
      d += ' L' + (W + 60) + ' ' + g;
      trail.setAttribute('d', d);
      len = trail.getTotalLength();
      clone.setAttribute('d', d);
      geo = { W: W, H: H, g: g, R: R, cx: cx, d: d };
      ballEl.setAttribute('transform', 'scale(' + (R / 24) + ')');
      marks.textContent = '';
      markEls = cx.map(function (x, i) {
        var m = document.createElementNS(NS, 'ellipse');
        m.setAttribute('class', 'mark');
        m.setAttribute('cx', x); m.setAttribute('cy', g + 2);
        m.setAttribute('rx', R * (1.2 - i * 0.12)); m.setAttribute('ry', R * 0.22);
        marks.appendChild(m);
        return { el: m, at: null };
      });
      shadow.setAttribute('ry', R * 0.2);
      // contact progress along path is found by search so marks appear as the ball passes them
      markEls.forEach(function (m, i) { m.at = findAt(cx[i]); });
    }
    function findAt(x) {
      var lo = 0, hi = len, i;
      for (i = 0; i < 22; i++) {
        var mid = (lo + hi) / 2, p = trail.getPointAtLength(mid);
        // path x is monotonic after the first descent, so a bisection by x is stable
        if (p.x < x) lo = mid; else hi = mid;
      }
      return lo / len;
    }
    function place(p) {
      if (!geo) return;
      var pt = trail.getPointAtLength(p * len);
      var s = geo.R / 24;
      var squash = clamp(1 - Math.abs(pt.y - geo.g) / 40, 0, 1) * 0.18;
      ballEl.setAttribute('transform', 'translate(' + pt.x.toFixed(1) + ' ' + (pt.y - geo.R).toFixed(1) + ') scale(' + (s * (1 + squash)).toFixed(3) + ' ' + (s * (1 - squash)).toFixed(3) + ')');
      spin.setAttribute('transform', 'rotate(' + (p * 900).toFixed(1) + ')');
      var h = clamp((geo.g - pt.y) / geo.g, 0, 1);
      shadow.setAttribute('cx', pt.x.toFixed(1)); shadow.setAttribute('cy', geo.g + 6);
      shadow.setAttribute('rx', (geo.R * (1.1 - h * 0.7)).toFixed(1));
      shadow.style.opacity = (0.9 - h * 0.6).toFixed(2);
      markEls.forEach(function (m) { m.el.style.opacity = p >= m.at ? '.85' : '0'; });
      svg.__p = p;
    }
    function updateTrail(p) {
      var shown = p * len;
      var cycle = 15;
      var n = Math.floor(shown / cycle);
      // build explicit dasharray: n dots then a gap that covers the rest
      var arr = [];
      for (var i = 0; i < n; i++) { arr.push(1, 14); }
      arr.push(1, Math.max(len - n * cycle, 1));
      clone.style.strokeDasharray = arr.join(' ');
    }

    var staticMode = reduced.matches;
    var rafId = 0, cur = 0;
    function progress() {
      var r = hero.getBoundingClientRect();
      var sticky = getComputedStyle(stage).position === 'sticky';
      var span = sticky ? r.height - vh() : r.height * 0.9;
      var p = FORCE('hp') !== null ? FORCE('hp') : clamp(-r.top / Math.max(span, 1), 0, 1);
      root.style.setProperty('--hp', p.toFixed(3));
      return p;
    }
    function frame() {
      rafId = 0;
      var target = staticMode ? 0.62 : progress();
      cur += (target - cur) * (staticMode ? 1 : 0.2);
      if (Math.abs(target - cur) < 0.0005) cur = target;
      place(cur); updateTrail(cur);
      if (!staticMode && cur !== target) rafId = requestAnimationFrame(frame);
    }
    function kick() { if (!rafId) rafId = requestAnimationFrame(frame); }
    build();
    var rt;
    window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () { build(); cur = staticMode ? 0.62 : progress(); kick(); }, 120); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { build(); kick(); });
    if (!staticMode) { cur = progress(); subs.push(kick); }
    kick();
    reduced.addEventListener && reduced.addEventListener('change', function () { staticMode = reduced.matches; kick(); });
  });

  /* ------------------------------------------------ sticky chapters (crossfade) */
  safe(function () {
    var sec = $('[data-chapters]');
    if (!sec) return;
    var chapters = $$('[data-chapter]', sec), rail = $$('[data-rail]', sec);
    var meter = $('.chapters__meter span', sec);
    var n = chapters.length, active = -1, live = false;
    function enable() {
      var want = !reduced.matches && window.innerHeight >= 520;
      if (want === live) return;
      live = want;
      sec.classList.toggle('chapters--live', live);
      chapters.forEach(function (c) { c.inert = false; c.removeAttribute('aria-hidden'); c.classList.remove('is-active'); });
      active = -1;
      rail.forEach(function (a) { a.classList.remove('is-active'); });
      update();
    }
    function update() {
      if (!live) return;
      var r = sec.getBoundingClientRect();
      var span = r.height - vh();
      var p = FORCE('cp') !== null ? FORCE('cp') : clamp(-r.top / Math.max(span, 1), 0, 0.9999);
      var idx = Math.floor(p * n);
      if (meter) sec.style.setProperty('--cp', p.toFixed(3));
      chapters.forEach(function (c, i) {
        c.style.setProperty('--zoom', (1.03 + (i === idx ? ((p * n) - idx) * 0.07 : 0)).toFixed(3));
      });
      if (idx === active) return;
      active = idx;
      chapters.forEach(function (c, i) {
        var on = i === idx;
        c.classList.toggle('is-active', on);
        c.inert = !on;
        if (on) c.removeAttribute('aria-hidden'); else c.setAttribute('aria-hidden', 'true');
      });
      rail.forEach(function (a, i) { a.classList.toggle('is-active', i === idx); });
    }
    rail.forEach(function (a, i) {
      a.addEventListener('click', function (e) {
        if (!live) return;
        e.preventDefault();
        var top = sec.getBoundingClientRect().top + window.scrollY;
        var span = sec.offsetHeight - vh();
        window.scrollTo({ top: top + span * (i + 0.5) / n, behavior: reduced.matches ? 'auto' : 'smooth' });
      });
    });
    subs.push(update);
    window.addEventListener('resize', enable);
    reduced.addEventListener && reduced.addEventListener('change', enable);
    enable();
  });

  /* ------------------------------------------------ count-up stats */
  safe(function () {
    var els = $$('[data-count]');
    if (!els.length) return;
    function run(el) {
      var to = parseFloat(el.getAttribute('data-count'));
      if (isNaN(to)) return;
      if (reduced.matches) { el.textContent = String(to); return; }
      var t0 = null, dur = 800;
      function step(t) {
        if (t0 === null) t0 = t;
        var k = clamp((t - t0) / dur, 0, 1);
        var e = 1 - Math.pow(1 - k, 4);
        el.textContent = String(Math.round(to * e));
        if (k < 1) requestAnimationFrame(step); else el.textContent = String(to);
      }
      el.textContent = '0';
      requestAnimationFrame(step);
      setTimeout(function () { el.textContent = String(to); }, dur + 100);
    }
    if (!('IntersectionObserver' in window)) return;
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { io.unobserve(en.target); run(en.target); } });
    }, { threshold: 0.4 });
    els.forEach(function (el) { io.observe(el); });
  });

  /* ------------------------------------------------ marquee pause when off-screen */
  safe(function () {
    var m = $('[data-marquee]');
    if (!m || !('IntersectionObserver' in window)) return;
    new IntersectionObserver(function (es) { m.classList.toggle('is-paused', !es[0].isIntersecting); }).observe(m);
    document.addEventListener('visibilitychange', function () { m.classList.toggle('is-paused', document.hidden); });
  });

  /* ------------------------------------------------ magnetic CTAs */
  safe(function () {
    if (!window.matchMedia('(hover: hover) and (pointer: fine)').matches) return;
    $$('.magnetic').forEach(function (el) {
      var raf = 0, tx = 0, ty = 0, rect = null;
      function apply() {
        raf = 0;
        el.style.setProperty('--mx', tx.toFixed(1) + 'px'); el.style.setProperty('--my', ty.toFixed(1) + 'px');
        el.style.setProperty('--mx2', (tx * 0.35).toFixed(1)); el.style.setProperty('--my2', (ty * 0.35).toFixed(1));
      }
      el.addEventListener('pointerenter', function () { rect = el.getBoundingClientRect(); });
      el.addEventListener('pointermove', function (e) {
        if (reduced.matches) return;
        rect = rect || el.getBoundingClientRect();
        tx = clamp((e.clientX - (rect.left + rect.width / 2)) * 0.28, -14, 14);
        ty = clamp((e.clientY - (rect.top + rect.height / 2)) * 0.4, -10, 10);
        if (!raf) raf = requestAnimationFrame(apply);
      });
      el.addEventListener('pointerleave', function () { tx = ty = 0; rect = null; if (!raf) raf = requestAnimationFrame(apply); });
    });
  });

  /* ------------------------------------------------ live: open now, season, weather */
  safe(function () {
    var chips = $$('[data-live]');
    if (!chips.length) return;
    var fmt = new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', weekday: 'short', hour: 'numeric', minute: 'numeric', hour12: false, month: 'numeric' });
    function nowET() {
      var o = {};
      fmt.formatToParts(new Date()).forEach(function (p) { o[p.type] = p.value; });
      return { day: o.weekday, min: (parseInt(o.hour, 10) % 24) * 60 + parseInt(o.minute, 10), month: parseInt(o.month, 10) };
    }
    function mins(s) { var a = s.split(':'); return parseInt(a[0], 10) * 60 + parseInt(a[1], 10); }
    function label(m) { var h = Math.floor(m / 60), mm = m % 60, ap = h >= 12 ? 'pm' : 'am'; h = h % 12 || 12; return h + (mm ? ':' + (mm < 10 ? '0' : '') + mm : '') + ' ' + ap; }
    function season(month) {
      var indoor = month >= 9 || month <= 5, outdoor = month >= 4 && month <= 10;
      return indoor && outdoor ? 'Indoor and outdoor season' : indoor ? 'Indoor season' : 'Outdoor season';
    }
    function paint() {
      var t = nowET();
      chips.forEach(function (chip) {
        var h = JSON.parse(chip.getAttribute('data-hours'));
        var wk = (t.day === 'Sat' || t.day === 'Sun') ? h.weekend : h.weekday;
        var o = mins(wk[0]), c = mins(wk[1]);
        var txt, cls;
        if (t.min >= o && t.min < c) {
          var left = c - t.min;
          if (left <= 60) { cls = 'is-soon'; txt = 'Closing soon: indoor courts close at ' + label(c); }
          else { cls = 'is-open'; txt = 'Open now: indoor courts until ' + label(c); }
        } else {
          cls = ''; txt = 'Closed now: indoor courts open at ' + label(t.min < o ? o : mins((t.day === 'Fri' || t.day === 'Sat') ? h.weekend[0] : h.weekday[0]));
        }
        chip.classList.remove('is-open', 'is-soon'); if (cls) chip.classList.add(cls);
        chip.querySelector('[data-live-text]').textContent = txt + '. ' + season(t.month) + '.';
      });
    }
    paint();
    setInterval(paint, 60000);
    // weather: fail silently
    if (!window.fetch) return;
    var ctl = ('AbortController' in window) ? new AbortController() : null;
    var timer = setTimeout(function () { ctl && ctl.abort(); }, 5000);
    fetch('https://api.open-meteo.com/v1/forecast?latitude=40.3808&longitude=-74.5853&current=temperature_2m,precipitation,wind_speed_10m,weather_code&temperature_unit=fahrenheit&wind_speed_unit=mph&timezone=America%2FNew_York', ctl ? { signal: ctl.signal } : {})
      .then(function (r) { return r.ok ? r.json() : Promise.reject(); })
      .then(function (j) {
        clearTimeout(timer);
        var c = j && j.current;
        if (!c || typeof c.temperature_2m !== 'number') return;
        var code = c.weather_code, w = 'clear';
        if (code === 0) w = 'clear'; else if (code <= 3) w = 'cloudy'; else if (code <= 48) w = 'foggy';
        else if (code <= 67 || (code >= 80 && code <= 82)) w = 'rain'; else if (code <= 77 || code === 85 || code === 86) w = 'snow'; else if (code >= 95) w = 'storms';
        var s = 'Princeton now: ' + Math.round(c.temperature_2m) + '\u00b0F, ' + w + ', wind ' + Math.round(c.wind_speed_10m) + ' mph';
        chips.forEach(function (chip) { var wx = chip.querySelector('[data-live-wx]'); if (wx) { wx.textContent = s; wx.hidden = false; } });
      })
      .catch(function () { /* silent */ });
  });

  /* ------------------------------------------------ reveal fallback (browsers without scroll-driven animation) */
  safe(function () {
    if (reduced.matches || !('IntersectionObserver' in window)) return;
    if (window.CSS && CSS.supports && CSS.supports('animation-timeline: view()')) return;
    var els = $$('.reveal, .entry-content > *');
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    els.forEach(function (el) { io.observe(el); });
    // failsafe: never leave content hidden if the observer is slow
    setTimeout(function () { els.forEach(function (el) { el.classList.add('in'); }); }, 1200);
  });

  root.classList.add('ready');
  onScroll();
})();
