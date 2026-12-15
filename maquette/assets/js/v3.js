/* DA « papier » — menu, carrousel, visionneuse, apparitions au scroll. */
(function () {
  'use strict';

  /* ---- menu mobile ---- */
  var burger = document.querySelector('.burger');
  var menu = document.getElementById('mm');
  if (burger && menu) {
    burger.addEventListener('click', function () {
      var open = burger.getAttribute('aria-expanded') === 'true';
      burger.setAttribute('aria-expanded', String(!open));
      menu.hidden = open;
      document.body.classList.toggle('menu-open', !open);
    });
    menu.addEventListener('click', function (ev) {
      if (ev.target.tagName === 'A') { burger.click(); }
    });
  }

  /* ---- carrousel de projets : moteur continu ----
     La position n'est pas un entier mais un nombre à virgule, tiré vers sa
     cible par un ressort. Chaque image, on recalcule la place de chaque
     diapositive à partir de sa distance à cette position. C'est ce qui donne
     le glissé plutôt qu'un saut, et ce qui permet au doigt d'entraîner tout
     l'anneau en direct. */
  var car = document.querySelector('[data-carousel]');
  if (car) {
    var stage = car.querySelector('.car-stage');
    var ring = document.createElement('div');
    ring.className = 'car-ring';
    while (stage.firstChild) { ring.appendChild(stage.firstChild); }
    stage.appendChild(ring);

    var toutes = Array.prototype.slice.call(ring.querySelectorAll('.slide'));
    var info = document.querySelector('.car-info');
    var champs = {
      meta: info.querySelector('.car-meta'),
      titre: info.querySelector('.car-titre'),
      sub: info.querySelector('.car-sub'),
      lien: info.querySelector('.car-lien'),
      count: info.querySelector('.car-count'),
      barre: info.querySelector('.car-bar i')
    };
    var sobre = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    var visibles = toutes.slice();
    var pos = 0, cible = 0, vit = 0, affiche = -1;
    var tire = false, xDepart = 0, posDepart = 0, dernierX = 0, elan = 0;
    var carteVisee = null;   /* la carte sous le doigt au pointerdown */
    var roule = false;   /* la molette entraîne l'anneau : le ressort se tait */

    function pas() { return Math.max(190, stage.offsetWidth * 0.17); }
    function deuxChiffres(n) { return String(n).padStart(2, '0'); }

    /* la boucle ne tourne que si le carrousel est à l'écran : inutile de
       recalculer soixante fois par seconde une section qu'on ne voit pas */
    var enVue = true;
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (es) { enVue = es[0].isIntersecting; },
                               { rootMargin: '150px' }).observe(car);
    }

    function boucle(t) {
      if (!enVue) { requestAnimationFrame(boucle); return; }
      var n = visibles.length;
      if (n) {
        if (!tire && !roule) {
          var d = cible - pos;
          vit += d * 0.09;      /* raideur du ressort */
          vit *= 0.80;          /* amortissement : pas d'oscillation */
          pos += vit;
          if (Math.abs(d) < 0.0005 && Math.abs(vit) < 0.0005) { pos = cible; vit = 0; }
        }
        rendu(t, n);
        var centre = ((Math.round(pos) % n) + n) % n;
        if (centre !== affiche) { affiche = centre; texte(centre, n); }
      }
      requestAnimationFrame(boucle);
    }

    function rendu(t, n) {
      for (var k = 0; k < toutes.length; k++) {
        var s = toutes[k];
        var i = visibles.indexOf(s);
        if (i < 0) { s.style.visibility = 'hidden'; s.classList.remove('actif'); continue; }

        var d = i - pos;                       /* distance circulaire signée */
        if (d > n / 2) { d -= n; }
        if (d < -n / 2) { d += n; }
        var a = Math.abs(d);
        s.dataset.d = a.toFixed(3);   /* sert au clic : la plus en avant gagne */

        if (a > 4.4) { s.style.visibility = 'hidden'; s.classList.remove('actif'); continue; }
        s.style.visibility = 'visible';

        var signe = d < 0 ? -1 : 1;
        var flot = sobre ? 0 : Math.sin(t * 0.0011 + k * 1.7) * 7 / (1 + a);

        /* Écartement large, fuite en profondeur douce. C'est le rapport des
           deux qui décide si l'anneau déborde de l'écran : un --z trop fort
           ramenait toutes les diapos vers le centre par la perspective, quel
           que soit le --x. Au-delà de a=2 elles sortent franchement du cadre. */
        s.style.setProperty('--x', (signe * 105 * Math.pow(a, 0.92)).toFixed(2) + '%');
        s.style.setProperty('--z', (-190 * a).toFixed(1) + 'px');
        s.style.setProperty('--y', flot.toFixed(2) + 'px');
        s.style.setProperty('--r', Math.max(-36, Math.min(36, -20 * d)).toFixed(2) + 'deg');
        s.style.setProperty('--s', (1 / (1 + 0.13 * a)).toFixed(3));
        s.style.setProperty('--o', Math.max(0, Math.min(1, 1.15 - 0.19 * a)).toFixed(3));
        s.style.setProperty('--b', Math.max(0, Math.min(3, (a - 1.2) * 1.1)).toFixed(2) + 'px');
        /* Couleur au centre, teinte retenue sur les côtés.

           La première version poussait jusqu'au gris complet dès 1,2
           diapositive d'écart : l'anneau devenait un couloir gris avec une
           seule carte colorée au milieu. On plafonne à 0,6, donc les cartes
           lointaines gardent 40 % de leur couleur — l'œil sait toujours où se
           poser, sans que le reste soit éteint. */
        s.style.setProperty('--g', Math.min(0.6, a * 0.42).toFixed(3));
        s.style.zIndex = String(100 - Math.round(a * 10));
        s.classList.toggle('actif', a < 0.5);
      }
    }

    function texte(i, n) {
      var a = visibles[i];
      if (!a) { return; }
      info.classList.add('change');
      setTimeout(function () {
        champs.meta.textContent = a.dataset.tag + ' · ' + a.dataset.date;
        champs.titre.textContent = a.dataset.titre;
        champs.sub.textContent = a.dataset.sub;
        champs.lien.setAttribute('href', a.getAttribute('href'));
        champs.count.textContent = deuxChiffres(i + 1) + ' / ' + deuxChiffres(n);
        champs.barre.style.width = ((i + 1) / n * 100).toFixed(1) + '%';
        info.classList.remove('change');
      }, sobre ? 0 : 230);
    }

    function va(n) { cible = n; }

    car.querySelector('.car-prev').addEventListener('click', function () { va(cible - 1); });
    car.querySelector('.car-next').addEventListener('click', function () { va(cible + 1); });

    /* glisser : l'anneau suit le doigt au pixel, puis part sur son élan */
    stage.addEventListener('pointerdown', function (ev) {
      carteVisee = ev.target.closest('.slide');
      tire = true; xDepart = dernierX = ev.clientX; posDepart = pos; elan = 0;
      stage.classList.add('tire');
      stage.setPointerCapture(ev.pointerId);
    });
    stage.addEventListener('pointermove', function (ev) {
      if (!tire) { return; }
      elan = ev.clientX - dernierX; dernierX = ev.clientX;
      pos = posDepart - (ev.clientX - xDepart) / pas();
    });
    function lache(ev) {
      if (!tire) { return; }
      tire = false;
      stage.classList.remove('tire');
      var projection = pos - (elan / pas()) * 7;   /* l'élan prolonge le geste */
      cible = Math.round(projection);
      vit = 0;
      if (Math.abs(ev.clientX - xDepart) > 6) { stage.dataset.glisse = '1'; }
      setTimeout(function () { delete stage.dataset.glisse; }, 60);
    }
    stage.addEventListener('pointerup', lache);
    stage.addEventListener('pointercancel', function () { tire = false; stage.classList.remove('tire'); cible = Math.round(pos); });

    /* Quelle carte se trouve sous un point ?

       On ne peut pas le demander au navigateur. .car-stage et .car-ring sont
       deux boîtes pleine scène au plan z = 0, et les cartes de côté sont
       reculées derrière ce plan : le test de survol les rate toujours et
       renvoie l'un des deux ancêtres. Les rendre transparents aux événements
       ne change rien, l'autre prend le relais. On compare donc nous-mêmes le
       point aux rectangles projetés des cartes visibles, et en cas de
       recouvrement on garde celle qui est le plus en avant. */
    function carteSous(x, y) {
      var gagnante = null, mini = Infinity;
      for (var k = 0; k < toutes.length; k++) {
        var s = toutes[k];
        if (s.style.visibility === 'hidden') { continue; }
        var r = s.getBoundingClientRect();
        if (x < r.left || x > r.right || y < r.top || y > r.bottom) { continue; }
        var a = parseFloat(s.dataset.d || '99');
        if (a < mini) { mini = a; gagnante = s; }
      }
      return gagnante;
    }

    /* Clic : la carte au centre ouvre le projet, une carte de côté revient
       d'abord au centre.

       stage.setPointerCapture() dans pointerdown fait que le navigateur
       réoriente pointerup ET le clic vers l'élément qui capture — .car-stage —
       et non vers la carte. ev.target ne désignait donc jamais la diapositive :
       le lien ne recevait aucun clic, et cliquer une carte ne faisait rien.
       D'où la carte retenue au pointerdown, et la navigation faite à la main
       puisque l'action par défaut du lien ne se déclenche pas davantage. */
    stage.addEventListener('click', function (ev) {
      var s = carteSous(ev.clientX, ev.clientY);
      carteVisee = null;
      if (!s) { return; }
      ev.preventDefault();
      if (stage.dataset.glisse) { return; }   /* c'était un glissé, pas un clic */
      if (s.classList.contains('actif')) { location.href = s.href; return; }
      var i = visibles.indexOf(s), n = visibles.length;
      var d = i - ((Math.round(pos) % n) + n) % n;
      if (d > n / 2) { d -= n; }
      if (d < -n / 2) { d += n; }
      va(Math.round(pos) + d);
    });

    /* Défilement horizontal au trackpad.

       L'ancienne version avançait d'un cran par événement, avec un frein de
       260 ms. Or un seul geste de trackpad émet des dizaines d'événements,
       élan compris : l'anneau partait en avance rapide sur plusieurs projets,
       puis sautait en arrière quand deltaX changeait de signe en fin de
       course. Ici la molette entraîne l'anneau au pixel, comme un glissé, et
       le ressort reprend la main 110 ms après le dernier événement.

       L'axe est verrouillé pour toute la durée du geste. Sans ça, une descente
       de page un peu de travers passait par moments le test horizontal et
       déclenchait preventDefault par intermittence, ce qui hachait le
       défilement vertical au-dessus du carrousel. */
    var finRoue = null, axe = null, tempsRoue = 0;

    function pasRoue() { return pas() * 0.85; }

    stage.addEventListener('wheel', function (ev) {
      var dx = ev.deltaX, dy = ev.deltaY;
      if (ev.deltaMode === 1) { dx *= 16; dy *= 16; }
      else if (ev.deltaMode === 2) { dx *= stage.offsetWidth; dy *= stage.offsetHeight; }

      var t = Date.now();
      if (t - tempsRoue > 180) { axe = null; }   /* silence = nouveau geste */
      tempsRoue = t;

      if (axe === null) {
        if (Math.abs(dx) < 2 && Math.abs(dy) < 2) { return; }
        axe = Math.abs(dx) > Math.abs(dy) * 1.3 ? 'x' : 'y';
      }
      if (axe === 'y') { return; }               /* on laisse la page défiler */

      ev.preventDefault();
      roule = true;
      pos += dx / pasRoue();
      clearTimeout(finRoue);
      finRoue = setTimeout(function () {
        roule = false; vit = 0; cible = Math.round(pos);
      }, 110);
    }, { passive: false });

    stage.setAttribute('tabindex', '0');
    stage.addEventListener('keydown', function (ev) {
      if (ev.key === 'ArrowRight') { ev.preventDefault(); va(cible + 1); }
      if (ev.key === 'ArrowLeft') { ev.preventDefault(); va(cible - 1); }
    });

    /* l'anneau s'incline en suivant la souris */
    if (!sobre) {
      stage.addEventListener('mousemove', function (ev) {
        var r = stage.getBoundingClientRect();
        ring.style.setProperty('--mx', (((ev.clientX - r.left) / r.width * 2 - 1) * 5).toFixed(2) + 'deg');
        ring.style.setProperty('--my', (-((ev.clientY - r.top) / r.height * 2 - 1) * 3).toFixed(2) + 'deg');
      });
      stage.addEventListener('mouseleave', function () {
        ring.style.setProperty('--mx', '0deg'); ring.style.setProperty('--my', '0deg');
      });
    }

    requestAnimationFrame(boucle);
  }

  /* ---- visionneuse de la galerie ---- */
  var shots = Array.prototype.slice.call(document.querySelectorAll('.gallery button'));
  if (shots.length) {
    var box = null, idx = 0;

    function show(i) {
      idx = (i + shots.length) % shots.length;
      var src = shots[idx].querySelector('img');
      box.querySelector('img').src = src.currentSrc || src.src;
      box.querySelector('.lb-count').textContent =
        String(idx + 1).padStart(2, '0') + ' / ' + String(shots.length).padStart(2, '0');
    }

    function close() {
      if (!box) { return; }
      box.remove(); box = null;
      document.body.classList.remove('lb-open');
      document.removeEventListener('keydown', onKey);
    }

    function onKey(ev) {
      if (ev.key === 'Escape') { close(); }
      if (ev.key === 'ArrowRight') { show(idx + 1); }
      if (ev.key === 'ArrowLeft') { show(idx - 1); }
    }

    function open(i) {
      box = document.createElement('div');
      box.className = 'lightbox';
      box.innerHTML =
        '<img alt="">' +
        '<button class="lb-close" type="button" aria-label="Fermer">✕</button>' +
        '<button class="lb-prev" type="button" aria-label="Précédent">←</button>' +
        '<button class="lb-next" type="button" aria-label="Suivant">→</button>' +
        '<span class="lb-count"></span>';
      document.body.appendChild(box);
      document.body.classList.add('lb-open');
      box.addEventListener('click', function (ev) {
        if (ev.target.closest('.lb-close') || ev.target === box) { close(); }
        else if (ev.target.closest('.lb-next')) { show(idx + 1); }
        else if (ev.target.closest('.lb-prev')) { show(idx - 1); }
      });
      document.addEventListener('keydown', onKey);
      show(i);
    }

    shots.forEach(function (b, i) {
      b.addEventListener('click', function () { open(i); });
    });
  }

  /* ---- le clip des coulisses se lance quand on arrive dessus ----

     Il reste muet et en boucle, et se met en pause dès qu'il sort de l'écran :
     une vidéo de 2,4 Mo n'a pas à se charger pour quelqu'un qui ne descendra
     jamais jusqu'à elle, d'où preload="none" côté balise. Les commandes
     restent là pour qui veut la reprendre à la main. */
  var clips = document.querySelectorAll('.clip video');
  if (clips.length && 'IntersectionObserver' in window &&
      !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var ioClip = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.play().catch(function () {}); }
        else { en.target.pause(); }
      });
    }, { threshold: 0.35 });
    Array.prototype.forEach.call(clips, function (v) { ioClip.observe(v); });
  }

  /* ---- apparitions ---- */
  var targets = document.querySelectorAll('.reveal');
  if (targets.length && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px' });
    targets.forEach(function (t) { io.observe(t); });
  } else {
    targets.forEach(function (t) { t.classList.add('in'); });
  }
})();

/* ---- parallaxe des notifications : la scène bouge avec la souris ---- */
(function () {
  'use strict';
  var stage = document.querySelector('.stage');
  if (!stage || window.matchMedia('(prefers-reduced-motion: reduce)').matches) { return; }
  var cards = stage.querySelectorAll('.card, .pane');
  if (!cards.length) { return; }
  var pending = false, mx = 0, my = 0;

  function apply() {
    pending = false;
    cards.forEach(function (c) {
      c.style.setProperty('--px', (mx * 7).toFixed(2) + 'deg');
      c.style.setProperty('--py', (-my * 5).toFixed(2) + 'deg');
    });
  }

  stage.addEventListener('mousemove', function (ev) {
    var r = stage.getBoundingClientRect();
    mx = (ev.clientX - r.left) / r.width * 2 - 1;   /* -1 … 1 */
    my = (ev.clientY - r.top) / r.height * 2 - 1;
    if (!pending) { pending = true; requestAnimationFrame(apply); }
  });

  stage.addEventListener('mouseleave', function () {
    cards.forEach(function (c) {
      c.style.setProperty('--px', '0deg');
      c.style.setProperty('--py', '0deg');
    });
  });
})();

/* Bascule de titrage : ?titres=serif revient à Instrument Serif,
   ?titres=barconat force la variante. Rien d'autre ne change. */
(function () {
  var q = new URLSearchParams(location.search).get('titres');
  if (q === 'serif' || q === 'barconat') {
    document.documentElement.setAttribute('data-titres', q);
  }
})();
