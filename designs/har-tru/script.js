(function () {
  var header = document.getElementById('site-header');
  var toggle = document.querySelector('.menu-toggle');
  var nav = document.getElementById('primary-nav');

  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      var open = toggle.getAttribute('aria-expanded') === 'true';
      toggle.setAttribute('aria-expanded', String(!open));
      nav.classList.toggle('is-open', !open);
    });
  }

  document.querySelectorAll('.sub-toggle').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var li = btn.closest('.has-sub');
      var open = btn.getAttribute('aria-expanded') === 'true';
      document.querySelectorAll('.has-sub.is-open').forEach(function (o) {
        if (o !== li) {
          o.classList.remove('is-open');
          o.querySelector('.sub-toggle').setAttribute('aria-expanded', 'false');
        }
      });
      btn.setAttribute('aria-expanded', String(!open));
      li.classList.toggle('is-open', !open);
    });
  });

  document.addEventListener('keydown', function (ev) {
    if (ev.key !== 'Escape') return;
    document.querySelectorAll('.has-sub.is-open').forEach(function (o) {
      o.classList.remove('is-open');
      o.querySelector('.sub-toggle').setAttribute('aria-expanded', 'false');
    });
    if (toggle && toggle.getAttribute('aria-expanded') === 'true') {
      toggle.setAttribute('aria-expanded', 'false');
      nav.classList.remove('is-open');
      toggle.focus();
    }
  });

  // Program filter tabs
  var tabs = document.querySelectorAll('.filter-tabs button');
  var cards = document.querySelectorAll('.prog-card');
  tabs.forEach(function (tab) {
    tab.addEventListener('click', function () {
      var f = tab.getAttribute('data-filter');
      tabs.forEach(function (t) {
        var on = t === tab;
        t.classList.toggle('is-active', on);
        t.setAttribute('aria-pressed', String(on));
      });
      cards.forEach(function (c) {
        c.hidden = !(f === 'all' || c.getAttribute('data-audience') === f);
      });
    });
  });
})();
