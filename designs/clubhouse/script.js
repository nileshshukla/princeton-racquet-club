/* Clubhouse: mobile menu, submenu toggles, sticky bar state. No dependencies. */
(function () {
  var toggle = document.querySelector('.prc-menu-toggle');
  var nav = document.getElementById('prc-nav');
  var bar = document.querySelector('.prc-navbar');
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      var open = toggle.getAttribute('aria-expanded') !== 'true';
      toggle.setAttribute('aria-expanded', String(open));
      nav.classList.toggle('is-open', open);
    });
  }
  document.querySelectorAll('.prc-sub-toggle').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var li = btn.closest('.has-child');
      var open = !li.classList.contains('is-open');
      document.querySelectorAll('.has-child.is-open').forEach(function (o) {
        if (o !== li) { o.classList.remove('is-open'); o.querySelector('.prc-sub-toggle').setAttribute('aria-expanded', 'false'); }
      });
      li.classList.toggle('is-open', open);
      btn.setAttribute('aria-expanded', String(open));
    });
  });
  document.addEventListener('keydown', function (ev) {
    if (ev.key !== 'Escape') return;
    document.querySelectorAll('.has-child.is-open').forEach(function (li) {
      li.classList.remove('is-open'); li.querySelector('.prc-sub-toggle').setAttribute('aria-expanded', 'false');
    });
    if (toggle && toggle.getAttribute('aria-expanded') === 'true') { toggle.click(); toggle.focus(); }
  });
  document.addEventListener('click', function (ev) {
    if (!ev.target.closest('.has-child')) document.querySelectorAll('.has-child.is-open').forEach(function (li) {
      li.classList.remove('is-open'); li.querySelector('.prc-sub-toggle').setAttribute('aria-expanded', 'false');
    });
  });
  if (bar) {
    var onScroll = function () { bar.classList.toggle('is-stuck', bar.getBoundingClientRect().top <= 0); };
    window.addEventListener('scroll', onScroll, { passive: true }); onScroll();
  }
})();
