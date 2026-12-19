(function () {
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* mobile menu + submenu toggles */
  var mt = $('.menu-toggle'), panel = $('#site-nav');
  if (mt && panel) {
    mt.addEventListener('click', function () {
      var o = mt.getAttribute('aria-expanded') === 'true';
      mt.setAttribute('aria-expanded', String(!o));
      panel.classList.toggle('is-open', !o);
    });
  }
  $$('.sub-toggle').forEach(function (b) {
    b.addEventListener('click', function () {
      var li = b.parentNode, o = b.getAttribute('aria-expanded') === 'true';
      $$('.has-child.is-open').forEach(function (x) { if (x !== li) { x.classList.remove('is-open'); x.querySelector('.sub-toggle').setAttribute('aria-expanded', 'false'); } });
      b.setAttribute('aria-expanded', String(!o));
      li.classList.toggle('is-open', !o);
    });
  });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    $$('.has-child.is-open').forEach(function (x) { x.classList.remove('is-open'); x.querySelector('.sub-toggle').setAttribute('aria-expanded', 'false'); });
    if (mt && mt.getAttribute('aria-expanded') === 'true') { mt.click(); mt.focus(); }
  });

  /* open now / closed (Eastern time) */
  function nyParts(d) {
    var f = new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', hour12: false, year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric', weekday: 'short' });
    var o = {};
    f.formatToParts(d).forEach(function (p) { o[p.type] = p.value; });
    return { y: +o.year, m: +o.month, d: +o.day, h: (+o.hour) % 24, mi: +o.minute, wd: o.weekday };
  }
  function mins(s) { var a = s.split(':'); return (+a[0]) * 60 + (+a[1]); }
  function fmt(m) {
    var h = Math.floor(m / 60), mi = m % 60, ap = h >= 12 ? 'pm' : 'am';
    h = h % 12 || 12;
    return h + ':' + (mi < 10 ? '0' : '') + mi + ' ' + ap;
  }
  /* approximate sunset for Princeton NJ (40.35 N, 74.66 W), minutes after midnight Eastern */
  function sunset(p) {
    var rad = Math.PI / 180, lat = 40.35 * rad;
    var start = Date.UTC(p.y, 0, 0), now = Date.UTC(p.y, p.m - 1, p.d);
    var n = Math.round((now - start) / 864e5);
    var g = (2 * Math.PI / 365) * (n - 1);
    var decl = 0.006918 - 0.399912 * Math.cos(g) + 0.070257 * Math.sin(g) - 0.006758 * Math.cos(2 * g) + 0.000907 * Math.sin(2 * g);
    var eqt = 229.18 * (0.000075 + 0.001868 * Math.cos(g) - 0.032077 * Math.sin(g) - 0.014615 * Math.cos(2 * g) - 0.040849 * Math.sin(2 * g));
    var ha = Math.acos(Math.cos(90.833 * rad) / (Math.cos(lat) * Math.cos(decl)) - Math.tan(lat) * Math.tan(decl)) / rad;
    var utcMin = 720 - 4 * (-74.66 - ha) - eqt; /* minutes UTC, sunset */
    var d = new Date(Date.UTC(p.y, p.m - 1, p.d) + utcMin * 60000);
    var q = nyParts(d);
    return q.h * 60 + q.mi;
  }
  function status(el) {
    var H = JSON.parse(el.getAttribute('data-hours')), p = nyParts(new Date());
    var weekend = p.wd === 'Sat' || p.wd === 'Sun', t = p.h * 60 + p.mi;
    var inM = H.indoor_months.indexOf(p.m) > -1, outM = H.outdoor_months.indexOf(p.m) > -1;
    var open = [], opens = [];
    function check(name, range, endLabel) {
      var a = mins(range[0]), b = range[1] === 'dusk' ? sunset(p) : mins(range[1]);
      if (t >= a && t < b) open.push(name + ' until ' + (range[1] === 'dusk' ? 'dusk' : fmt(b)));
      else if (t < a) opens.push(a);
    }
    if (inM) check('Indoor', weekend ? H.we : H.wk);
    if (outM) check('Outdoor', H.out);
    var main = $('.status__main', el), sub = $('.status__sub', el);
    if (open.length) {
      el.setAttribute('data-state', 'open'); main.textContent = 'Open now'; sub.textContent = open.join(' \u00b7 ');
    } else {
      el.setAttribute('data-state', 'closed'); main.textContent = 'Closed';
      sub.textContent = opens.length ? 'Opens today at ' + fmt(Math.min.apply(null, opens)) : 'Opens tomorrow at 6:30 am';
    }
  }
  var sts = $$('.status[data-hours]');
  if (sts.length) { var run = function () { sts.forEach(status); }; run(); setInterval(run, 60000); }

  /* schedule tabs */
  $$('[data-tabs]').forEach(function (root) {
    var groups = $$('.sched-group', root), cur = 'winter';
    groups.forEach(function (g) { if ($('.is-current', g)) cur = $('.is-current', g).getAttribute('data-season'); });
    var bar = document.createElement('div');
    bar.className = 'tabs-bar';
    var aud = document.createElement('div'); aud.className = 'tabs'; aud.setAttribute('role', 'tablist'); aud.setAttribute('aria-label', 'Audience');
    var sea = document.createElement('div'); sea.className = 'tabs tabs--seasons'; sea.setAttribute('role', 'tablist'); sea.setAttribute('aria-label', 'Season');
    var sel = { aud: groups[0].getAttribute('data-aud'), season: cur };
    function render() {
      groups.forEach(function (g) {
        var on = g.getAttribute('data-aud') === sel.aud; g.hidden = !on;
        var list = $('.sched-list', g); list.classList.add('is-single');
        $$('.sched-item', g).forEach(function (i) { i.hidden = i.getAttribute('data-season') !== sel.season; });
      });
      $$('button', aud).forEach(function (b) { b.setAttribute('aria-selected', String(b.dataset.v === sel.aud)); });
      $$('button', sea).forEach(function (b) { b.setAttribute('aria-selected', String(b.dataset.v === sel.season)); });
    }
    function mk(parent, v, label, key) {
      var b = document.createElement('button'); b.type = 'button'; b.setAttribute('role', 'tab'); b.dataset.v = v; b.textContent = label;
      b.addEventListener('click', function () { sel[key] = v; render(); });
      parent.appendChild(b);
    }
    groups.forEach(function (g) { mk(aud, g.getAttribute('data-aud'), g.getAttribute('data-label'), 'aud'); });
    ['fall', 'winter', 'spring', 'summer'].forEach(function (s) { mk(sea, s, s.charAt(0).toUpperCase() + s.slice(1), 'season'); });
    bar.appendChild(aud); bar.appendChild(sea);
    root.insertBefore(bar, root.firstChild);
    bar.style.display = 'flex'; bar.style.flexWrap = 'wrap';
    render();
  });
})();
