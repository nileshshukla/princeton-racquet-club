/* Baseline (concept 9). Vanilla JS, no dependencies. Everything here is an enhancement:
   the page is complete and readable without it. */
(function () {
  'use strict';
  window.__baseline = true;
  var root = document.documentElement;
  var mqReduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  var reduced = mqReduce.matches;
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };

  // shared-element transitions: skip the grid line redraw when arriving through one
  window.addEventListener('pagereveal', function (ev) { if (ev.viewTransition) root.classList.add('vt-nav'); });

  /* ---------- reveal on enter ---------- */
  // content from the WordPress editor gets the same treatment as designed sections
  $$('.entry-content > h2, .entry-content > .wp-block-table, .entry-content > .wp-block-gallery, .entry-content > ul, .entry-content > ol').forEach(function (el) { el.setAttribute('data-reveal', ''); });
  $$('.entry-content .wp-block-image, .entry-content .wp-block-gallery figure').forEach(function (el) { el.setAttribute('data-unmask', ''); });

  function markIn(el) {
    el.classList.add('in');
    $$('[data-lines], [data-unmask]', el).forEach(function (c) { c.classList.add('in'); });
  }
  var targets = $$('[data-reveal], [data-lines], [data-unmask]');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { markIn(en.target); io.unobserve(en.target); }
      });
    }, { threshold: 0.08, rootMargin: '0px 0px -6% 0px' });
    targets.forEach(function (t) { io.observe(t); });
  } else {
    targets.forEach(markIn);
  }

  // failsafe: whatever IntersectionObserver or rAF did, nothing in view stays hidden
  setTimeout(function () {
    targets.forEach(function (t) {
      var r = t.getBoundingClientRect();
      if (r.top < window.innerHeight * 1.02 && r.bottom > 0) markIn(t);
    });
    $$('[data-count]').forEach(function (c) { c.textContent = c.getAttribute('data-count'); });
  }, 1200);

  /* ---------- count-up numerals (the number is already in the HTML) ---------- */
  var counters = $$('[data-count]');
  if (!reduced && 'IntersectionObserver' in window) {
    var co = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        co.unobserve(en.target);
        var el = en.target, to = parseInt(el.getAttribute('data-count'), 10);
        if (isNaN(to)) return;
        var t0 = performance.now(), dur = 1400;
        setTimeout(function () { el.textContent = to; }, dur + 150);
        (function tick(now) {
          var p = Math.min(1, (now - t0) / dur), v = Math.round(to * (1 - Math.pow(1 - p, 4)));
          el.textContent = v;
          if (p < 1 && !document.hidden) requestAnimationFrame(tick); else el.textContent = to;
        })(t0);
      });
    }, { threshold: 0.5 });
    counters.forEach(function (c) { co.observe(c); });
  }

  /* ---------- header: hide on scroll down, return on scroll up ---------- */
  var header = $('.site-header');
  var lastY = window.scrollY, ticking = false;
  function onScroll() {
    var y = window.scrollY;
    if (header && !reduced && !root.classList.contains('menu-open')) {
      if (y > lastY + 6 && y > 300) header.classList.add('is-hidden');
      else if (y < lastY - 6 || y < 120) header.classList.remove('is-hidden');
    }
    lastY = y; ticking = false;
  }
  window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
  if (header) header.addEventListener('focusin', function () { header.classList.remove('is-hidden'); });

  /* ---------- mobile menu + submenus ---------- */
  var btn = $('.menu-btn');
  function setMenu(open) {
    root.classList.toggle('menu-open', open);
    if (btn) { btn.setAttribute('aria-expanded', open ? 'true' : 'false'); $('.menu-label', btn).textContent = open ? 'Close' : 'Menu'; }
    document.body.style.overflow = open ? 'hidden' : '';
  }
  if (btn) btn.addEventListener('click', function () { setMenu(btn.getAttribute('aria-expanded') !== 'true'); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && root.classList.contains('menu-open')) { setMenu(false); btn.focus(); } });
  window.addEventListener('resize', function () { if (window.innerWidth > 1180 && root.classList.contains('menu-open')) setMenu(false); });
  $$('.sub-toggle').forEach(function (b) {
    b.addEventListener('click', function () {
      var li = b.closest('.has-sub'), open = !li.classList.contains('open');
      li.classList.toggle('open', open); b.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  });
  $$('.primary a').forEach(function (a) { a.addEventListener('click', function () { if (root.classList.contains('menu-open')) setMenu(false); }); });

  /* ---------- custom cursor + magnetic buttons (fine pointer, motion allowed) ---------- */
  var fine = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  if (fine && !reduced) {
    var cur = document.createElement('div');
    cur.className = 'cursor'; cur.setAttribute('aria-hidden', 'true'); cur.innerHTML = '<span></span>';
    document.body.appendChild(cur);
    var label = $('span', cur);
    var x = -100, y = -100, cx = -100, cy = -100, raf = 0;
    root.classList.add('has-cursor');
    var loop = function () {
      cx += (x - cx) * 0.22; cy += (y - cy) * 0.22;
      cur.style.transform = 'translate3d(' + cx.toFixed(1) + 'px,' + cy.toFixed(1) + 'px,0)';
      raf = (Math.abs(x - cx) > 0.1 || Math.abs(y - cy) > 0.1) && !document.hidden ? requestAnimationFrame(loop) : 0;
    };
    window.addEventListener('pointermove', function (e) {
      x = e.clientX; y = e.clientY; cur.classList.add('on');
      if (!raf) raf = requestAnimationFrame(loop);
      var t = e.target.closest ? e.target.closest('a, button, [data-cursor], summary, input, select') : null;
      cur.classList.toggle('is-link', !!t);
      var txt = t && t.closest('[data-cursor]');
      if (txt) { label.textContent = txt.getAttribute('data-cursor'); cur.classList.add('has-label'); } else { cur.classList.remove('has-label'); }
    }, { passive: true });
    document.addEventListener('pointerleave', function () { cur.classList.remove('on'); });
    window.addEventListener('pointerdown', function () { cur.classList.add('is-down'); });
    window.addEventListener('pointerup', function () { cur.classList.remove('is-down'); });

    $$('.magnetic').forEach(function (el) {
      var inner = el.firstElementChild;
      el.addEventListener('pointermove', function (e) {
        var r = el.getBoundingClientRect();
        var dx = e.clientX - (r.left + r.width / 2), dy = e.clientY - (r.top + r.height / 2);
        el.style.transform = 'translate(' + (dx * 0.28).toFixed(1) + 'px,' + (dy * 0.4).toFixed(1) + 'px)';
        if (inner) inner.style.transform = 'translate(' + (dx * 0.1).toFixed(1) + 'px,' + (dy * 0.15).toFixed(1) + 'px)';
      });
      el.addEventListener('pointerleave', function () {
        el.style.transform = ''; if (inner) inner.style.transform = '';
      });
    });
  }

  /* ---------- sticky photo strip: fallback when CSS scroll-driven animation is missing ---------- */
  var run = $('#strip-run');
  var supportsTimeline = window.CSS && CSS.supports && CSS.supports('animation-timeline', 'view()');
  if (run && !supportsTimeline && !reduced) {
    root.classList.add('strip-js');
    var track = $('.strip-track', run), bar = $('.strip-line i', run), pane = $('.strip-pane', run);
    var sticking = false;
    var update = function () {
      var r = run.getBoundingClientRect(), span = r.height - pane.offsetHeight;
      var p = span > 0 ? Math.max(0, Math.min(1, -r.top / span)) : 0;
      var dist = Math.max(0, track.scrollWidth - window.innerWidth);
      track.style.transform = 'translate3d(' + (-p * dist).toFixed(1) + 'px,0,0)';
      if (bar) bar.style.transform = 'scaleX(' + p.toFixed(3) + ')';
      sticking = false;
    };
    window.addEventListener('scroll', function () { if (!sticking) { sticking = true; requestAnimationFrame(update); } }, { passive: true });
    window.addEventListener('resize', update); update();
  }

  /* ---------- parallax on the hero image (CSS scroll timeline where available) ---------- */
  var heroImg = $('[data-parallax] img');
  if (heroImg && !reduced && supportsTimeline) {
    heroImg.animate([{ transform: 'translateY(-4%) scale(1.12)' }, { transform: 'translateY(6%) scale(1.12)' }],
      { fill: 'both', easing: 'linear', timeline: new ViewTimeline({ subject: heroImg.parentElement, axis: 'block' }), rangeStart: 'cover 0%', rangeEnd: 'cover 100%' });
  }

  /* ---------- live club status from the published hours (Eastern time) ---------- */
  var openEl = $('[data-open]');
  function easternNow() {
    try {
      var parts = new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', weekday: 'short', month: 'numeric', hour: 'numeric', minute: 'numeric', hour12: false }).formatToParts(new Date());
      var o = {}; parts.forEach(function (p) { o[p.type] = p.value; });
      return { wd: o.weekday, month: parseInt(o.month, 10), mins: (parseInt(o.hour, 10) % 24) * 60 + parseInt(o.minute, 10) };
    } catch (e) { return null; }
  }
  function fmt(m) { var h = Math.floor(m / 60), mm = m % 60, ap = h >= 12 ? 'pm' : 'am'; h = h % 12 || 12; return h + (mm ? ':' + (mm < 10 ? '0' : '') + mm : '') + ' ' + ap; }
  function renderOpen() {
    var n = easternNow(); if (!n || !openEl) return;
    var weekend = n.wd === 'Sat' || n.wd === 'Sun';
    var open = 6 * 60 + 30, close = weekend ? 22 * 60 : 23 * 60;
    var txt, isOpen = false;
    if (n.mins >= open && n.mins < close) {
      isOpen = true;
      var left = close - n.mins;
      txt = left <= 60 ? 'Closing soon. Indoor courts close at ' + fmt(close) : 'Open now. Indoor courts until ' + fmt(close);
    } else {
      txt = 'Closed. Indoor courts open at ' + fmt(open) + (n.mins >= close ? ' tomorrow' : '');
    }
    if (isOpen && n.month >= 4 && n.month <= 10) txt += ', outdoor until dusk';
    $('[data-open-text]', openEl).textContent = txt;
    openEl.classList.toggle('is-open', isOpen);
  }
  renderOpen(); setInterval(function () { if (!document.hidden) renderOpen(); }, 60000);

  /* ---------- Open-Meteo, silent on failure ---------- */
  var wEl = $('[data-weather]');
  if (wEl && window.fetch) {
    var ctl = window.AbortController ? new AbortController() : null;
    var to = setTimeout(function () { if (ctl) ctl.abort(); }, 5000);
    fetch('https://api.open-meteo.com/v1/forecast?latitude=40.3808&longitude=-74.5853&current=temperature_2m,precipitation,wind_speed_10m,weather_code&temperature_unit=fahrenheit&wind_speed_unit=mph&timezone=America%2FNew_York', ctl ? { signal: ctl.signal } : {})
      .then(function (r) { return r.ok ? r.json() : Promise.reject(); })
      .then(function (d) {
        clearTimeout(to);
        var c = d && d.current; if (!c || typeof c.temperature_2m !== 'number') return;
        var code = c.weather_code, sky = code === 0 ? 'Clear' : code <= 3 ? 'Cloudy' : code <= 48 ? 'Fog' : code <= 67 ? 'Rain' : code <= 77 ? 'Snow' : code <= 82 ? 'Showers' : 'Storms';
        wEl.textContent = 'Princeton now ' + Math.round(c.temperature_2m) + '\u00b0F, ' + sky.toLowerCase() + ', wind ' + Math.round(c.wind_speed_10m) + ' mph';
      })
      .catch(function () { clearTimeout(to); });
  }
})();
