/* Live Court: Princeton Racquet Club concept 10. Plain JS, no dependencies. */
(function () {
  'use strict';
  window.__lcReady = true;
  var doc = document, root = doc.documentElement;
  var REDUCED = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, r) { return (r || doc).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || doc).querySelectorAll(s)); };
  function safe(fn) { try { fn(); } catch (err) { /* a broken widget must never break the page */ } }
  var DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
  var DAYFULL = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
  var MONTHFULL = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

  /* ---------- Eastern time ---------- */
  var etFmt = null;
  try {
    etFmt = new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', hourCycle: 'h23', weekday: 'short', year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric', second: 'numeric' });
  } catch (e) { etFmt = null; }
  function et() {
    if (!etFmt) return null;
    var p = {};
    etFmt.formatToParts(new Date()).forEach(function (x) { p[x.type] = x.value; });
    var dow = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].indexOf(p.weekday);
    var h = +p.hour % 24, mi = +p.minute, s = +p.second;
    return { dow: dow, y: +p.year, m: +p.month - 1, d: +p.day, h: h, mi: mi, s: s, min: h * 60 + mi + s / 60 };
  }
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function clock12(mins) {
    var h = Math.floor(mins / 60) % 24, m = Math.round(mins % 60);
    var suf = h < 12 ? 'am' : 'pm';
    var h12 = h % 12 || 12;
    return h12 + (m ? ':' + pad(m) : '') + ' ' + suf;
  }
  function dur(mins) {
    mins = Math.max(0, Math.round(mins));
    var h = Math.floor(mins / 60), m = mins % 60;
    if (h === 0) return m + ' min';
    return h + 'h ' + pad(m) + 'm';
  }
  function durSec(sec) {
    sec = Math.max(0, Math.floor(sec));
    var d = Math.floor(sec / 86400), h = Math.floor(sec % 86400 / 3600), m = Math.floor(sec % 3600 / 60), s = sec % 60;
    return (d ? d + 'd ' : '') + (d || h ? h + 'h ' : '') + pad(m) + 'm ' + pad(s) + 's';
  }

  /* ---------- tick / ticker helpers ---------- */
  function animateNumber(el, from, to, prefix, ms) {
    prefix = prefix || '';
    if (REDUCED || !el.animate && !window.requestAnimationFrame) { el.textContent = prefix + to; return; }
    var t0 = null, dec = (String(to).split('.')[1] || '').length;
    function step(ts) {
      if (t0 === null) t0 = ts;
      var k = Math.min(1, (ts - t0) / (ms || 1100));
      var e = 1 - Math.pow(1 - k, 4);
      var v = from + (to - from) * e;
      el.textContent = prefix + (dec ? v.toFixed(dec) : Math.round(v));
      if (k < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  /* ---------- header ---------- */
  safe(function () {
    var hdr = $('#site-header'), btn = $('.menu-btn'), nav = $('#site-nav');
    var ticking = false;
    function onScroll() {
      if (ticking) return; ticking = true;
      requestAnimationFrame(function () { hdr.classList.toggle('scrolled', window.scrollY > 24); ticking = false; });
    }
    window.addEventListener('scroll', onScroll, { passive: true }); onScroll();
    btn.addEventListener('click', function () {
      var open = btn.getAttribute('aria-expanded') !== 'true';
      btn.setAttribute('aria-expanded', open); nav.classList.toggle('open', open);
    });
    $$('.has-child').forEach(function (li) {
      var t = $('.sub-toggle', li);
      t.addEventListener('click', function () {
        var open = !li.classList.contains('open');
        $$('.has-child.open').forEach(function (o) { o.classList.remove('open'); $('.sub-toggle', o).setAttribute('aria-expanded', 'false'); });
        li.classList.toggle('open', open); t.setAttribute('aria-expanded', open);
      });
    });
    doc.addEventListener('keydown', function (e) {
      if (e.key !== 'Escape') return;
      $$('.has-child.open').forEach(function (o) { o.classList.remove('open'); $('.sub-toggle', o).setAttribute('aria-expanded', 'false'); });
      if (btn.getAttribute('aria-expanded') === 'true') { btn.setAttribute('aria-expanded', 'false'); nav.classList.remove('open'); btn.focus(); }
    });
    doc.addEventListener('click', function (e) {
      if (!e.target.closest('.has-child')) $$('.has-child.open').forEach(function (o) { o.classList.remove('open'); $('.sub-toggle', o).setAttribute('aria-expanded', 'false'); });
    });
    doc.addEventListener('visibilitychange', function () { root.classList.toggle('tab-hidden', doc.hidden); });
  });

  /* ---------- reveal, draw-in, tickers, live gating ---------- */
  safe(function () {
    var reveals = $$('.reveal');
    reveals.forEach(function (el) {
      var sibs = $$('.reveal', el.parentElement).filter(function (x) { return x.parentElement === el.parentElement; });
      el.style.setProperty('--d', Math.min(sibs.indexOf(el), 5));
    });
    var nums = $$('[data-count]');
    var watched = $$('[data-draw], .dial-card, .timeline-block');
    var live = $$('.court-map, .lc-hero');
    var embedded = false;
    try { embedded = window.top !== window.self; } catch (x) { embedded = true; }
    if (embedded) {
      // framed previews may not get animation frames, so show the final state straight away
      root.classList.add('embedded');
      reveals.concat(watched, nums).forEach(function (el) {
        el.classList.add('in'); el.classList.add('is-in'); el.classList.add('settled');
        if (el.hasAttribute('data-count')) { el._done = true; el.textContent = (el.getAttribute('data-prefix') || '') + el.getAttribute('data-count'); }
      });
      $$('.hero-bg, .ph-lines').forEach(function (el) { el.classList.add('settled'); });
    }
    function settle(el, ms) { setTimeout(function () { el.classList.add('settled'); }, ms); }
    $$('.hero-bg, .ph-lines').forEach(function (el) { settle(el, 2000); });
    // failsafe: whatever IntersectionObserver or rAF did, anything near the viewport is final after 1.2 s
    setTimeout(function () {
      var vh = window.innerHeight * 1.5;
      reveals.concat(watched, nums).forEach(function (el) {
        if (el.getBoundingClientRect().top > vh) return;
        el.classList.add('in'); el.classList.add('is-in');
        if (el.hasAttribute('data-count') && !el._done) { el._done = true; el.textContent = (el.getAttribute('data-prefix') || '') + el.getAttribute('data-count'); }
      });
      watched.forEach(function (el) { if (el.classList.contains('is-in')) settle(el, 1400); });
    }, 800);
    if (!('IntersectionObserver' in window)) {
      reveals.forEach(function (el) { el.classList.add('in'); });
      watched.forEach(function (el) { el.classList.add('is-in'); });
      live.forEach(function (el) { el.classList.add('is-live'); });
      return;
    }
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) {
        if (!en.isIntersecting) return;
        var el = en.target;
        el.classList.add('in'); el.classList.add('is-in');
        if (el.matches('[data-draw], .dial-card, .timeline-block')) settle(el, 2000);
        if (el.hasAttribute('data-count') && !el._done) {
          el._done = true;
          animateNumber(el, 0, parseFloat(el.getAttribute('data-count')), el.getAttribute('data-prefix') || '', 1200);
        }
        io.unobserve(el);
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
    reveals.concat(watched, nums).forEach(function (el) { io.observe(el); });
    var io2 = new IntersectionObserver(function (es) {
      es.forEach(function (en) { en.target.classList.toggle('is-live', en.isIntersecting); });
    }, { threshold: 0.01 });
    live.forEach(function (el) { io2.observe(el); });
  });

  /* ---------- segmented thumbs (season switch, program chips, rates) ---------- */
  function placeThumb(box, thumbSel, active) {
    var th = $(thumbSel, box);
    if (!th || !active) return;
    th.style.setProperty('--x', active.offsetLeft - 4 + 'px');
    th.style.setProperty('--w', active.offsetWidth + 'px');
  }
  function bindThumb(box, thumbSel, activeSel) {
    function go() { placeThumb(box, thumbSel, $(activeSel, box)); }
    go();
    window.addEventListener('resize', go);
    if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(go);
    return go;
  }
  safe(function () {
    $$('[data-seg-links]').forEach(function (b) { bindThumb(b, '.seg-thumb', '[aria-current="page"]'); });
  });

  /* ---------- programs filter ---------- */
  safe(function () {
    var box = $('[data-chips]'), grid = $('[data-prog-grid]');
    if (!box || !grid) return;
    var go = bindThumb(box, '.chip-thumb', '[aria-pressed="true"]');
    var cards = $$('.prog-card', grid);
    $$('.chip-btn', box).forEach(function (b) {
      b.addEventListener('click', function () {
        $$('.chip-btn', box).forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        go();
        var f = b.getAttribute('data-f');
        cards.forEach(function (c) {
          var show = f === 'all' || c.getAttribute('data-aud') === f;
          if (show) {
            c.hidden = false; requestAnimationFrame(function () { c.classList.remove('is-out'); });
          } else {
            c.classList.add('is-out');
            setTimeout(function () { if (c.classList.contains('is-out')) c.hidden = true; }, REDUCED ? 0 : 280);
          }
        });
      });
    });
  });

  /* ---------- rates toggle ---------- */
  safe(function () {
    $$('[data-rates]').forEach(function (box) {
      var seg = $('[data-seg]', box), note = $('[data-rates-note]', box);
      if (!seg) return;
      var go = bindThumb(seg, '.seg-thumb', '[aria-pressed="true"]');
      var rows = $$('.rate-row', box);
      var tier = 'premier';
      var num = function (s) { var m = /\$(\d+(?:\.\d+)?)/.exec(s || ''); return m ? parseFloat(m[1]) : null; };
      function render() {
        rows.forEach(function (r) {
          var big = $('[data-rate-big]', r), save = $('[data-rate-save]', r);
          var txt = tier === 'premier' ? r.dataset.p : r.dataset.m;
          var n = num(txt), p = num(r.dataset.p), m = num(r.dataset.m);
          if (n === null) { big.textContent = txt; big.style.fontSize = '1rem'; big._cur = null; save.className = 'rate-save mono'; save.textContent = ''; return; }
          big.style.fontSize = '';
          animateNumber(big, big._cur == null ? n : big._cur, n, '$', 650);
          big._cur = n;
          if (p !== null && m !== null && m > p) {
            save.className = 'rate-save mono show' + (tier === 'premier' ? '' : ' neutral');
            save.textContent = tier === 'premier' ? 'Premier saves $' + (m - p) : 'Premier would save $' + (m - p);
          } else { save.className = 'rate-save mono'; save.textContent = ''; }
        });
        if (note) note.textContent = tier === 'premier' ? 'Showing Premier Member prices. Premier Membership is optional and gives discounts on court time, lessons, events and the Pro Shop, plus earlier booking.' : 'Showing Member prices. Member is free: everyone who plays has a CourtReserve account.';
      }
      $$('.seg-btn', seg).forEach(function (b) {
        b.addEventListener('click', function () {
          tier = b.dataset.tier; box.dataset.tier = tier;
          $$('.seg-btn', seg).forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
          go(); render();
        });
      });
      render();
    });
  });

  /* ---------- hero pointer effects ---------- */
  safe(function () {
    var hero = $('.lc-hero');
    if (!hero || REDUCED || !window.matchMedia('(pointer: fine)').matches) return;
    var img = $('.hero-photo img', hero), court = $('.hero-court', hero), raf = 0, px = 0, py = 0;
    hero.addEventListener('pointermove', function (e) {
      var r = hero.getBoundingClientRect();
      px = (e.clientX - r.left) / r.width - 0.5; py = (e.clientY - r.top) / r.height - 0.5;
      if (raf) return;
      raf = requestAnimationFrame(function () {
        raf = 0;
        if (img) img.style.transform = 'perspective(1100px) rotateY(' + (px * 7).toFixed(2) + 'deg) rotateX(' + (-py * 5).toFixed(2) + 'deg) translateZ(0)';
        if (court) court.style.transform = 'translate(' + (px * -22).toFixed(1) + 'px,' + (py * -14).toFixed(1) + 'px) scale(1.06)';
      });
    });
    hero.addEventListener('pointerleave', function () {
      if (img) img.style.transform = ''; if (court) court.style.transform = '';
    });
    if (img) img.style.transition = 'transform .5s cubic-bezier(.2,.7,.2,1)';
    if (court) court.style.transition = 'transform .8s cubic-bezier(.2,.7,.2,1)';
  });

  /* ---------- open now ring ---------- */
  var OPEN_SINCE = 390;
  function hoursFor(dow) { return dow < 5 ? [390, 1380] : [390, 1320]; }
  function openState(t) {
    var w = hoursFor(t.dow);
    if (t.min >= w[0] && t.min < w[1]) {
      return { open: true, left: w[1] - t.min, total: w[1] - w[0], close: w[1] };
    }
    var untilOpen, when;
    if (t.min < w[0]) { untilOpen = w[0] - t.min; when = 'today'; }
    else { untilOpen = 1440 - t.min + hoursFor((t.dow + 1) % 7)[0]; when = 'tomorrow'; }
    return { open: false, until: untilOpen, when: when, at: w[0] };
  }
  var outdoorSeason = function (t) { return t.m >= 3 && t.m <= 9; };

  function renderOpen(first) {
    var t = et();
    if (!t) return;
    var st = openState(t);
    var soon = st.open && st.left <= 60;
    var cls = st.open ? (soon ? 'is-soon' : 'is-open') : 'is-closed';
    var short = st.open
      ? (soon ? 'Closing soon: ' + dur(st.left) + ' left' : 'Open now, closes ' + clock12(st.close) + ' (' + dur(st.left) + ')')
      : 'Closed, opens ' + clock12(st.at) + ' ' + st.when;
    $$('[data-open-strip-inline]').forEach(function (el) { el.hidden = false; $('[data-open-text]', el).textContent = 'Indoor courts: ' + short; $('.dot', el).className = 'dot ' + cls; });
    var card = $('[data-open-card]');
    if (card) {
      var bar = $('[data-open-ring]', card), pill = $('[data-open-pill]', card);
      var offset = st.open ? 100 * (1 - st.left / st.total) : 100;
      if (first && !REDUCED) { bar.style.strokeDashoffset = '100'; requestAnimationFrame(function () { requestAnimationFrame(function () { bar.style.strokeDashoffset = offset; }); }); }
      else bar.style.strokeDashoffset = offset;
      bar.setAttribute('class', 'ring-bar ' + cls);
      pill.textContent = st.open ? (soon ? 'Closing soon' : 'Open') : 'Closed'; pill.className = 'live-pill ' + cls;
      $('[data-open-big]', card).textContent = st.open ? dur(st.left) : clock12(st.at);
      $('[data-open-small]', card).textContent = st.open ? 'left today' : 'until open';
      $('[data-open-line]', card).textContent = st.open
        ? 'Indoor courts are open until ' + clock12(st.close) + ' tonight (Eastern time).'
        : 'Indoor courts are closed. They open at ' + clock12(st.at) + ' ' + st.when + ', in ' + dur(st.until) + '.';
      $('[data-open-outdoor]', card).textContent = outdoorSeason(t) ? 'Outdoor courts: 6:30 am to dusk, daily.' : 'Outdoor courts reopen in April.';
    }
  }

  /* ---------- season dial ---------- */
  safe(function () {
    var card = $('[data-dial]');
    if (!card) return;
    var t = et(); if (!t) return;
    var m = t.m, days = new Date(t.y, m + 1, 0).getDate();
    var ind = [8, 9, 10, 11, 0, 1, 2, 3, 4].indexOf(m) > -1, out = m >= 3 && m <= 9;
    $$('[data-m="' + m + '"]', card).forEach(function (el) { el.classList.add('now'); });
    $('[data-dial-month]', card).textContent = MONTHFULL[m];
    $('[data-dial-state]', card).textContent = ind && out ? 'Indoor and outdoor seasons' : (ind ? 'Indoor season' : 'Outdoor season');
    $('[data-dial-pill]', card).textContent = ind && out ? 'Both open' : (ind ? 'Indoor' : 'Outdoor');
    $('[data-dial-note]', card).textContent = !out ? 'Outdoor courts reopen in April. Indoor courts run September to May.' : (!ind ? 'The main indoor season returns in September. Outdoor courts run April to October.' : 'Indoor courts run September to May and outdoor courts run April to October.');
    var angle = (m + (t.d - 1) / days) * 30;
    var hand = $('[data-dial-hand]', card);
    var apply = function () { hand.style.transform = 'rotate(' + angle + 'deg)'; };
    if (REDUCED) apply(); else { hand.style.transform = 'rotate(0deg)'; setTimeout(apply, 400); }
  });

  /* ---------- weather ---------- */
  safe(function () {
    var card = $('[data-weather]');
    if (!card || !window.fetch) return;
    var url = 'https://api.open-meteo.com/v1/forecast?latitude=40.3808&longitude=-74.5853&current=temperature_2m,precipitation,wind_speed_10m,weather_code&temperature_unit=fahrenheit&wind_speed_unit=mph&timezone=America%2FNew_York';
    var ctl = window.AbortController ? new AbortController() : null;
    var to = setTimeout(function () { if (ctl) ctl.abort(); }, 9000);
    fetch(url, ctl ? { signal: ctl.signal } : {}).then(function (r) { return r.ok ? r.json() : Promise.reject(); }).then(function (j) {
      clearTimeout(to);
      var c = j && j.current; if (!c || typeof c.temperature_2m !== 'number') return;
      var code = c.weather_code, temp = Math.round(c.temperature_2m), wind = Math.round(c.wind_speed_10m || 0), rain = c.precipitation || 0;
      var desc = 'Clear';
      if (code === 1) desc = 'Mostly clear'; else if (code === 2) desc = 'Partly cloudy'; else if (code === 3) desc = 'Overcast';
      else if (code === 45 || code === 48) desc = 'Fog';
      else if (code >= 51 && code <= 57) desc = 'Drizzle';
      else if (code >= 61 && code <= 67) desc = 'Rain';
      else if (code >= 71 && code <= 77) desc = 'Snow';
      else if (code >= 80 && code <= 82) desc = 'Rain showers';
      else if (code === 85 || code === 86) desc = 'Snow showers';
      else if (code >= 95) desc = 'Thunderstorms';
      var wet = (code >= 51 && code <= 67) || (code >= 80 && code <= 82) || rain > 0;
      var snow = (code >= 71 && code <= 77) || code === 85 || code === 86;
      var note;
      if (code >= 95) note = 'Thunderstorms nearby. Outdoor play is off for now.';
      else if (snow) note = 'Snow. Outdoor courts are not playable.';
      else if (wet) note = 'Wet right now. Har-Tru clay dries quickly after rain, so check back soon.';
      else if (code === 45 || code === 48) note = 'Foggy. Take care on court.';
      else if (temp >= 90) note = 'Hot out there. Bring water and plan for early or late play.';
      else if (temp <= 45) note = 'Cool for outdoor play. Layer up.';
      else if (wind >= 18) note = 'Windy today. Expect the ball to move around.';
      else note = 'Good conditions for outdoor tennis.';
      var t = et();
      var inSeason = t ? outdoorSeason(t) : true;
      if (!inSeason) note = 'Outdoor courts reopen in April. Indoor courts play in any weather.';
      var tEl = $('[data-wx-temp]', card);
      tEl.hidden = false; animateNumber(tEl, 0, temp, '', 1000);
      $('[data-wx-desc]', card).textContent = desc + ' in Princeton';
      $('[data-wx-wind]', card).textContent = 'Wind ' + wind + ' mph';
      $('[data-wx-rain]', card).textContent = 'Rain ' + rain.toFixed(1) + ' mm';
      $('[data-wx-meta]', card).hidden = false;
      $('[data-wx-note]', card).textContent = note;
      setTimeout(function () { tEl.textContent = temp + '\u00b0F'; }, REDUCED ? 0 : 1100);
      if (REDUCED) tEl.textContent = temp + '\u00b0F';
    }).catch(function () { clearTimeout(to); });
  });

  /* ---------- pickleball timeline and countdowns ---------- */
  var sessions = [];
  safe(function () {
    $$('.tl-bar').forEach(function (b, i) {
      b.style.setProperty('--k', i);
      var s = b.dataset.start.split(':'), e = b.dataset.end.split(':');
      sessions.push({ day: +b.dataset.day, s: +s[0] * 60 + +s[1], e: +e[0] * 60 + +e[1], kind: b.dataset.kind });
    });
  });
  function renderNext() {
    if (!sessions.length) return;
    var t = et(); if (!t) return;
    var nowAbs = t.dow * 1440 + t.min, best = null, cur = null;
    sessions.forEach(function (s) {
      var a = s.day * 1440 + s.s, b = s.day * 1440 + s.e;
      if (nowAbs >= a && nowAbs < b) cur = { s: s, left: b - nowAbs };
      var d = a - nowAbs; if (d < 0) d += 10080;
      if (!best || d < best.d) best = { s: s, d: d };
    });
    var label = function (s) { return (s.kind === 'sup' ? 'Supervised play' : 'Open play'); };
    var whenTxt = function (s) { return DAYFULL[s.day] + ' ' + clock12(s.s) + ' to ' + clock12(s.e); };
    var count, what, when;
    if (cur) {
      count = 'Live now';
      what = label(cur.s) + ' is on. ' + dur(cur.left) + ' left.';
      when = 'Next: ' + label(best.s) + ' ' + whenTxt(best.s) + '.';
      // find the following session after the current one
      var nxt = null;
      sessions.forEach(function (s) { var a = s.day * 1440 + s.s, d = a - nowAbs; if (d < 0) d += 10080; if (a !== cur.s.day * 1440 + cur.s.s && (!nxt || d < nxt.d)) nxt = { s: s, d: d }; });
      if (nxt) { best = nxt; when = 'Then: ' + label(nxt.s) + ' ' + whenTxt(nxt.s) + ', in ' + durSec(nxt.d * 60 - t.s) + '.'; }
    } else {
      count = durSec(best.d * 60 - t.s);
      what = label(best.s) + ', ' + whenTxt(best.s);
      when = 'Everyone plays with a free CourtReserve account.';
    }
    $$('[data-next-count]').forEach(function (el) { el.textContent = count; });
    $$('[data-next-what]').forEach(function (el) { el.textContent = what; });
    $$('[data-next-when]').forEach(function (el) { el.textContent = when; });
    $$('[data-next-count-inline]').forEach(function (el) { el.textContent = cur ? 'Live now: ' + label(cur.s) : 'Next session starts in ' + count; });
    $$('.tl-row').forEach(function (r) { r.classList.toggle('is-today', +r.dataset.row === t.dow); });
    $$('[data-tl-now]').forEach(function (el) {
      var p = (t.min / 60 - 6) / 16;
      if (p < 0 || p > 1) { el.hidden = true; return; }
      el.hidden = false; el.style.setProperty('--p', p.toFixed(4));
    });
  }

  /* ---------- tick loop (paused when the tab is hidden) ---------- */
  var loop = null;
  function tick(first) { safe(function () { renderOpen(first === true); }); safe(renderNext); }
  function startLoop() {
    if (loop) return;
    loop = setInterval(function () { if (!doc.hidden) tick(false); }, REDUCED ? 30000 : 1000);
  }
  tick(true);
  startLoop();

  /* ---------- court map ---------- */
  safe(function () {
    $$('[data-court-map]').forEach(function (box) {
      var svg = $('.map-svg', box), scroller = $('[data-map-scroll]', box);
      var card = $('#court-card', box);
      var courts = $$('.court', svg);
      var items = $$('.court-item', box);
      var info = {};
      items.forEach(function (li) {
        var chips = $('.chips-static', li), rate = $('.court-rate', li);
        info[li.dataset.group] = {
          eyebrow: $('.eyebrow-sm', li).textContent,
          title: $('h3', li).textContent,
          text: $('p', li).textContent,
          chips: chips ? chips.innerHTML : '',
          rate: rate ? rate.textContent : ''
        };
      });
      svg.setAttribute('role', 'group');
      svg.setAttribute('aria-label', 'Court map. Use the arrow keys to move between courts, or read the court list below.');
      var active = null;
      function scrollTo(c) {
        if (!scroller || scroller.scrollWidth <= scroller.clientWidth + 2) return;
        var r = c.getBoundingClientRect(), s = scroller.getBoundingClientRect();
        scroller.scrollTo({ left: scroller.scrollLeft + (r.left - s.left) - (s.width - r.width) / 2, behavior: REDUCED ? 'auto' : 'smooth' });
      }
      function select(c, scroll) {
        if (!c || c === active) return;
        active = c;
        var g = c.dataset.group, d = info[g];
        courts.forEach(function (x) { x.classList.toggle('is-active', x === c); x.classList.toggle('is-group', x.dataset.group === g && x !== c); });
        items.forEach(function (li) { li.classList.toggle('is-active', li.dataset.group === g); });
        if (d && card) {
          var multi = courts.filter(function (x) { return x.dataset.group === g; }).length > 1;
          $('[data-cc-eyebrow]', card).textContent = d.eyebrow;
          $('[data-cc-title]', card).textContent = multi ? c.dataset.name : d.title;
          $('[data-cc-text]', card).textContent = d.text;
          $('[data-cc-chips]', card).innerHTML = d.chips;
          var rt = $('[data-cc-rate]', card); rt.textContent = d.rate; rt.hidden = !d.rate;
          if (!REDUCED) { card.classList.remove('swap'); void card.offsetWidth; card.classList.add('swap'); }
        }
        if (scroll) scrollTo(c);
      }
      courts.forEach(function (c, i) {
        c.setAttribute('tabindex', i === 0 ? '0' : '-1');
        c.setAttribute('role', 'button');
        c.setAttribute('aria-label', c.dataset.name + '. ' + (info[c.dataset.group] ? info[c.dataset.group].eyebrow : ''));
        c.setAttribute('aria-controls', 'court-card');
        c.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') select(c, false); });
        c.addEventListener('click', function () { select(c, false); });
        c.addEventListener('focus', function () {
          courts.forEach(function (x) { x.setAttribute('tabindex', x === c ? '0' : '-1'); });
          select(c, true);
        });
        c.addEventListener('keydown', function (e) {
          var k = e.key, n = null;
          if (k === 'ArrowRight' || k === 'ArrowDown') n = courts[(i + 1) % courts.length];
          else if (k === 'ArrowLeft' || k === 'ArrowUp') n = courts[(i - 1 + courts.length) % courts.length];
          else if (k === 'Home') n = courts[0];
          else if (k === 'End') n = courts[courts.length - 1];
          else if (k === 'Enter' || k === ' ') { e.preventDefault(); select(c, true); return; }
          if (n) { e.preventDefault(); n.focus(); }
        });
      });
      $$('.pick', box).forEach(function (b) {
        b.addEventListener('click', function () {
          var c = courts.filter(function (x) { return x.dataset.group === b.dataset.pick; })[0];
          active = null; select(c, true);
          var st = $('.map-stage', box);
          if (st && st.getBoundingClientRect().top < 0) st.scrollIntoView({ block: 'start', behavior: REDUCED ? 'auto' : 'smooth' });
        });
      });
      var focus = box.dataset.focus;
      var start = courts[0];
      if (focus === 'outdoor') start = courts.filter(function (x) { return x.dataset.group === 'clay'; })[0] || start;
      select(start, false);
      if (focus === 'outdoor' && scroller) setTimeout(function () { scroller.scrollLeft = scroller.scrollWidth; }, 50);
    });
  });
})();
