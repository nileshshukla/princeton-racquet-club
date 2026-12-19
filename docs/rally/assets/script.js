(function () {
  var d = document;
  var header = d.querySelector('.site-header');
  var onScroll = function () { if (header) header.classList.toggle('is-scrolled', window.scrollY > 8); };
  onScroll(); window.addEventListener('scroll', onScroll, { passive: true });

  var menuBtn = d.querySelector('.menu-toggle'), nav = d.getElementById('primary-nav');
  if (menuBtn && nav) {
    menuBtn.addEventListener('click', function () {
      var open = menuBtn.getAttribute('aria-expanded') !== 'true';
      menuBtn.setAttribute('aria-expanded', open); nav.classList.toggle('is-open', open);
    });
  }
  d.querySelectorAll('.sub-toggle').forEach(function (b) {
    b.addEventListener('click', function () {
      var li = b.closest('.has-child'), open = !li.classList.contains('is-open');
      d.querySelectorAll('.has-child.is-open').forEach(function (o) { if (o !== li) { o.classList.remove('is-open'); o.querySelector('.sub-toggle').setAttribute('aria-expanded', 'false'); } });
      li.classList.toggle('is-open', open); b.setAttribute('aria-expanded', open);
    });
  });
  d.addEventListener('keydown', function (ev) {
    if (ev.key !== 'Escape') return;
    d.querySelectorAll('.has-child.is-open').forEach(function (o) { o.classList.remove('is-open'); o.querySelector('.sub-toggle').setAttribute('aria-expanded', 'false'); });
    if (menuBtn && nav.classList.contains('is-open')) { nav.classList.remove('is-open'); menuBtn.setAttribute('aria-expanded', 'false'); menuBtn.focus(); }
  });
  d.addEventListener('click', function (ev) {
    if (!ev.target.closest('.has-child')) d.querySelectorAll('.has-child.is-open').forEach(function (o) { o.classList.remove('is-open'); o.querySelector('.sub-toggle').setAttribute('aria-expanded', 'false'); });
  });

  var tick = d.querySelector('.ticker'), tb = d.querySelector('.ticker-toggle');
  if (tick && tb) tb.addEventListener('click', function () {
    var p = tb.getAttribute('aria-pressed') !== 'true';
    tb.setAttribute('aria-pressed', p); tb.setAttribute('aria-label', p ? 'Play alerts' : 'Pause alerts'); tick.classList.toggle('is-paused', p);
  });

  var filters = d.querySelector('.filters');
  if (filters) {
    filters.hidden = false;
    var cards = d.querySelectorAll('.program');
    filters.addEventListener('click', function (ev) {
      var b = ev.target.closest('.filter'); if (!b) return;
      filters.querySelectorAll('.filter').forEach(function (x) { var on = x === b; x.classList.toggle('is-active', on); x.setAttribute('aria-pressed', on); });
      var k = b.dataset.filter;
      cards.forEach(function (c) { c.hidden = !(k === 'all' || c.dataset.aud === k); });
    });
  }
})();
