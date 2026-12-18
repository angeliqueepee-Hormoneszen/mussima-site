/* Mussima : animations discrètes (apparition au défilement). Rien ne bouge si l'utilisatrice a réduit les animations. */
(function () {
  var d = document.documentElement;
  if (!('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var sel = 'main .sec-head, main section h2, main .lead, main .card, main .photo, main .portrait, main .band, main .next, main .book, main .checks, main .steps, main .event, main .btns, main figure';
  var els = [].slice.call(document.querySelectorAll(sel)).filter(function (el) {
    return !el.closest('.hero-big') && !el.parentElement.closest('.rv');
  });
  var vh = innerHeight;
  els.forEach(function (el) {
    if (el.getBoundingClientRect().top < vh * 0.92) return; // déjà visible au chargement : on ne cache rien
    el.classList.add('rv');
    var p = el.parentElement, sib = p ? [].filter.call(p.children, function (c) { return c.classList.contains('rv'); }) : [];
    var i = sib.indexOf(el);
    if (i > 0) el.style.transitionDelay = Math.min(i, 4) * 90 + 'ms';
  });
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
    });
  }, { rootMargin: '0px 0px -5% 0px', threshold: 0 });
  document.querySelectorAll('.rv').forEach(function (el) { io.observe(el); });
  d.classList.add('anim');
})();
