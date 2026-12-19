(function () {
  var doc = document.documentElement;

  /* sport switcher: accessible tablist, arrow keys, Home and End */
  var hero = document.querySelector('.hero');
  var tabs = Array.prototype.slice.call(document.querySelectorAll('.sport-tab'));
  var panels = Array.prototype.slice.call(document.querySelectorAll('.sport-panel'));
  function select(i, focus) {
    tabs.forEach(function (t, n) {
      var on = n === i;
      t.setAttribute('aria-selected', on ? 'true' : 'false');
      t.tabIndex = on ? 0 : -1;
      panels[n].hidden = !on;
    });
    if (hero) hero.setAttribute('data-sport', tabs[i].getAttribute('data-sport'));
    if (focus) tabs[i].focus();
  }
  if (tabs.length) {
    select(0, false);
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { select(i, false); });
      t.addEventListener('keydown', function (ev) {
        var n = null;
        if (ev.key === 'ArrowRight' || ev.key === 'ArrowDown') n = (i + 1) % tabs.length;
        else if (ev.key === 'ArrowLeft' || ev.key === 'ArrowUp') n = (i - 1 + tabs.length) % tabs.length;
        else if (ev.key === 'Home') n = 0;
        else if (ev.key === 'End') n = tabs.length - 1;
        if (n !== null) { ev.preventDefault(); select(n, true); }
      });
    });
  }

  /* mobile menu */
  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('site-nav');
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      var open = toggle.getAttribute('aria-expanded') !== 'true';
      toggle.setAttribute('aria-expanded', open);
      nav.classList.toggle('is-open', open);
    });
  }


  /* submenus */
  var subs = Array.prototype.slice.call(document.querySelectorAll('.sub-toggle'));
  function closeSubs(except) {
    subs.forEach(function (b) {
      if (b === except) return;
      b.setAttribute('aria-expanded', 'false');
      b.parentNode.classList.remove('is-open');
    });
  }
  subs.forEach(function (b) {
    b.addEventListener('click', function () {
      var open = b.getAttribute('aria-expanded') !== 'true';
      closeSubs(b);
      b.setAttribute('aria-expanded', open);
      b.parentNode.classList.toggle('is-open', open);
    });
  });
  document.addEventListener('keydown', function (ev) {
    if (ev.key === 'Escape') {
      closeSubs(null);
      if (toggle && toggle.getAttribute('aria-expanded') === 'true') {
        toggle.setAttribute('aria-expanded', 'false');
        nav.classList.remove('is-open');
        toggle.focus();
      }
    }
  });
  document.addEventListener('click', function (ev) {
    if (!ev.target.closest('.has-child')) closeSubs(null);
  });

  /* compact header on scroll */
  function onScroll() { doc.classList.toggle('is-scrolled', window.scrollY > 40); }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* program filter */
  var chips = Array.prototype.slice.call(document.querySelectorAll('.chip[data-filter]'));
  chips.forEach(function (c) {
    c.addEventListener('click', function () {
      var f = c.getAttribute('data-filter');
      chips.forEach(function (x) {
        var on = x === c;
        x.classList.toggle('is-on', on);
        x.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
      document.querySelectorAll('.pcard').forEach(function (p) {
        p.hidden = f !== 'all' && p.getAttribute('data-aud') !== f;
      });
    });
  });
})();
