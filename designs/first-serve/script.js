(function () {
  var btn = document.querySelector('.fs-menu-btn');
  var wrap = document.getElementById('fs-nav');
  if (btn && wrap) {
    btn.addEventListener('click', function () {
      var open = btn.getAttribute('aria-expanded') === 'true';
      btn.setAttribute('aria-expanded', String(!open));
      wrap.classList.toggle('is-open', !open);
    });
  }
  document.querySelectorAll('.fs-caret').forEach(function (c) {
    c.addEventListener('click', function () {
      var open = c.getAttribute('aria-expanded') === 'true';
      c.setAttribute('aria-expanded', String(!open));
      c.parentNode.classList.toggle('is-open', !open);
    });
  });
  document.addEventListener('keydown', function (ev) {
    if (ev.key !== 'Escape') return;
    document.querySelectorAll('.fs-caret[aria-expanded="true"]').forEach(function (c) {
      c.setAttribute('aria-expanded', 'false');
      c.parentNode.classList.remove('is-open');
    });
  });

  var chooser = document.querySelector('.fs-chooser');
  if (!chooser) return;
  var chips = chooser.querySelectorAll('.fs-chip');
  var cards = chooser.querySelectorAll('.fs-program');
  var count = chooser.querySelector('[data-count]');
  function apply(key) {
    var n = 0;
    cards.forEach(function (card) {
      var groups = (card.getAttribute('data-groups') || '').split(' ');
      var show = key === 'all' || groups.indexOf(key) > -1;
      card.hidden = !show;
      if (show) n++;
    });
    chips.forEach(function (c) {
      c.setAttribute('aria-pressed', String(c.getAttribute('data-filter') === key));
    });
    if (count) count.textContent = key === 'all' ? '' : 'Showing ' + n + ' program' + (n === 1 ? '' : 's');
  }
  chips.forEach(function (c) {
    c.addEventListener('click', function () { apply(c.getAttribute('data-filter')); });
  });
  var hash = (location.hash || '').match(/^#age-(.+)$/);
  if (hash) apply(hash[1]);
})();
