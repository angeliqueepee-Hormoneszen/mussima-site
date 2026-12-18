/* Mussima : apparition au défilement (fondu simple si l'utilisatrice a réduit les animations). */
(function () {
  // logo animé : on le fige si l'utilisatrice a réduit les animations
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) {
    document.querySelectorAll('video.logo-anim').forEach(function (v) { v.removeAttribute('autoplay'); v.pause(); v.currentTime = 0; });
  }
  if (!('IntersectionObserver' in window)) return;
  var sel = 'main .sec-head, main section h2, main .lead, main .card, main .photo, main .portrait, main .band, main .next, main .book, main .checks, main .steps, main .event, main .btns, main figure, main .prose > p, main .prose > ul, main details';
  var vh = innerHeight;
  [].slice.call(document.querySelectorAll(sel)).forEach(function (el) {
    if (el.closest('.hero-big') || el.closest('main > section:first-child') || el.parentElement.closest('.rv')) return;
    if (el.getBoundingClientRect().top < vh * 0.9) return;
    el.classList.add('rv');
    // dans une mise en page photo + texte, la photo glisse depuis son côté
    var split = el.parentElement && el.parentElement.classList.contains('split');
    if (split && (el.matches('.photo, .portrait, figure'))) {
      el.classList.add(el.previousElementSibling ? 'rv-r' : 'rv-l');
    }
    var sib = [].filter.call(el.parentElement.children, function (c) { return c.classList.contains('rv'); });
    var i = sib.indexOf(el);
    if (i > 0) el.style.transitionDelay = Math.min(i, 5) * 140 + 'ms';
  });
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) {
        var t = e.target; t.classList.add('in'); io.unobserve(t);
        setTimeout(function () { t.style.transitionDelay = ''; }, 1600); // le survol reste réactif ensuite
      }
    });
  }, { rootMargin: '0px 0px -6% 0px', threshold: 0 });
  document.querySelectorAll('.rv').forEach(function (el) { io.observe(el); });
})();
