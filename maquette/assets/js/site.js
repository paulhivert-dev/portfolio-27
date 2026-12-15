/* Barre de navigation : voile flou au défilement */
(function () {
  const hdr = document.getElementById('hdr');
  if (!hdr) return;
  const onScroll = () => hdr.classList.toggle('is-scrolled', scrollY > 40);
  onScroll();
  addEventListener('scroll', onScroll, { passive: true });
})();

/* Apparitions au défilement */
(function () {
  const els = document.querySelectorAll('.reveal');
  if (!els.length) return;
  const io = new IntersectionObserver(entries => {
    entries.forEach(en => { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
  }, { rootMargin: '-10% 0px -8% 0px' });
  els.forEach(el => io.observe(el));
})();

/* Ouverture : la couverture monte, les volets se referment, la page suit */
(function () {
  const decor = document.querySelector('.hero-decor');
  if (!decor) return;
  let frame = 0;
  const update = () => {
    frame = 0;
    const vh = innerHeight, y = scrollY;
    const t = Math.min(1, Math.max(0, (y - vh * 0.12) / (vh * 0.5)));
    const root = document.documentElement.style;
    root.setProperty('--decor', Math.max(0, 1 - y / (vh * 0.85)).toFixed(3));
    root.setProperty('--rise', Math.min(1, y / vh).toFixed(3));
    root.setProperty('--shut', (t < 0.7 ? t / 0.7 : 1 - (t - 0.7) / 0.3).toFixed(3));
  };
  update();
  addEventListener('scroll', () => { if (!frame) frame = requestAnimationFrame(update); }, { passive: true });
  addEventListener('resize', update);
})();

/* Menu mobile */
(function () {
  const burger = document.querySelector('.burger');
  const menu = document.getElementById('mobile-menu');
  if (!burger || !menu) return;
  function setMenu(open) {
    menu.hidden = !open;
    burger.setAttribute('aria-expanded', String(open));
    burger.setAttribute('aria-label', open ? 'Fermer le menu' : 'Ouvrir le menu');
    document.body.classList.toggle('menu-open', open);
  }
  burger.addEventListener('click', () => setMenu(menu.hidden));
  menu.querySelectorAll('a').forEach(a => a.addEventListener('click', () => setMenu(false)));
  document.addEventListener('keydown', e => { if (e.key === 'Escape') setMenu(false); });
})();

/* Logiciels : clic sur une puce → affiche/masque son niveau (indépendant des autres) */
(function () {
  document.querySelectorAll('.chip').forEach(chip => chip.addEventListener('click', () => {
    const open = chip.getAttribute('aria-expanded') === 'true';
    chip.setAttribute('aria-expanded', String(!open));
  }));
})();

/* Lightbox galerie (Agrandir) */
(function () {
  const buttons = Array.from(document.querySelectorAll('.gallery figure button'));
  if (!buttons.length) return;
  const srcs = buttons.map(b => ({ src: b.dataset.full || b.querySelector('img').src, alt: b.querySelector('img').alt }));
  let idx = 0, box = null;

  function render() {
    box.querySelector('img').src = srcs[idx].src;
    box.querySelector('img').alt = srcs[idx].alt;
    box.querySelector('.lb-count').textContent = (idx + 1) + ' / ' + srcs.length;
    box.querySelector('.lb-prev').hidden = srcs.length < 2;
    box.querySelector('.lb-next').hidden = srcs.length < 2;
  }
  function open(i) {
    idx = i;
    box = document.createElement('div');
    box.className = 'lightbox';
    box.setAttribute('role', 'dialog');
    box.setAttribute('aria-label', 'Image agrandie');
    box.innerHTML =
      '<button class="lb-close" aria-label="Fermer">✕</button>' +
      '<button class="lb-prev" aria-label="Précédent">←</button>' +
      '<img alt="">' +
      '<button class="lb-next" aria-label="Suivant">→</button>' +
      '<span class="lb-count"></span>';
    document.body.appendChild(box);
    document.body.classList.add('lb-open');
    render();
    box.querySelector('.lb-close').addEventListener('click', close);
    box.querySelector('.lb-prev').addEventListener('click', e => { e.stopPropagation(); step(-1); });
    box.querySelector('.lb-next').addEventListener('click', e => { e.stopPropagation(); step(1); });
    box.addEventListener('click', e => { if (e.target === box) close(); });
    document.addEventListener('keydown', onKey);
  }
  function step(d) { idx = (idx + d + srcs.length) % srcs.length; render(); }
  function close() {
    if (!box) return;
    box.remove(); box = null;
    document.body.classList.remove('lb-open');
    document.removeEventListener('keydown', onKey);
  }
  function onKey(e) {
    if (e.key === 'Escape') close();
    else if (e.key === 'ArrowLeft') step(-1);
    else if (e.key === 'ArrowRight') step(1);
  }
  buttons.forEach((b, i) => b.addEventListener('click', () => open(i)));
})();
