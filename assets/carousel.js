// Carrousel des livres : défile tout seul, en boucle ; flèches, glissement au doigt, pause
document.querySelectorAll('.caro').forEach(function (c) {
  var t = c.querySelector('.caro-track'), play = c.querySelector('.caro-play');
  var calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var on = !calm, hold = false, visible = false, wait = 0;
  function step() { return t.children[1].offsetLeft - t.children[0].offsetLeft; }
  function jump(x) { t.scrollTo({ left: x, behavior: 'instant' }); }
  function go(d) {
    var s = step(), x = Math.round(t.scrollLeft / s) * s, max = t.scrollWidth - t.clientWidth;
    if (d > 0 && x + s > max + 2) { t.appendChild(t.firstElementChild); x -= s; jump(x); }
    if (d < 0 && x - s < -2) { t.insertBefore(t.lastElementChild, t.firstElementChild); x += s; jump(x); }
    t.scrollTo({ left: x + d * s, behavior: calm ? 'instant' : 'smooth' });
    wait = 0;
  }
  function show() { play.setAttribute('aria-pressed', on); }
  c.querySelector('.caro-prev').onclick = function () { go(-1); };
  c.querySelector('.caro-next').onclick = function () { go(1); };
  play.onclick = function () { on = !on; wait = 0; show(); };
  t.addEventListener('mouseenter', function () { hold = true; });
  t.addEventListener('mouseleave', function () { hold = false; wait = 0; });
  t.addEventListener('focusin', function () { hold = true; });
  t.addEventListener('focusout', function () { hold = false; wait = 0; });
  t.addEventListener('touchstart', function () { wait = -5; }, { passive: true });
  new IntersectionObserver(function (e) { visible = e[0].isIntersecting; }, { threshold: .25 }).observe(t);
  setInterval(function () { if (on && !hold && visible && !document.hidden && ++wait >= 4) go(1); }, 1000);
  c.classList.add('ready'); show();
});
