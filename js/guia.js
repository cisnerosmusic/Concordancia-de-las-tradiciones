/* Guía del Atlas Comparado de las Culturas: índice siempre a mano y memoria de navegación.
   Todo lo que recuerda (el último punto, los marcadores y el recorrido) se guarda solo en este navegador,
   con localStorage. No hay cuentas ni servidores, y nada sale del equipo del lector. */
(function () {
  'use strict';
  if (window.__guiaAtlas) return; window.__guiaAtlas = 1;
  var AREAS = [
    ['Creencias y pensamiento', [['Caminos para curiosos', '/caminos/'], ['Fichas temáticas', '/fichas/'], ['Cruces entre disciplinas', '/cruces/'], ['Historia del pensamiento', '/pensamiento/'], ['Fuentes', '/fuentes/'], ['Biblioteca', '/atlas/#biblioteca'], ['Textos', '/textos/'], ['Palabras que se pierden', '/palabras/'], ['Los orishas', '/atlas/#orishas'], ['Cristianismo', '/atlas/#cristianismo']]],
    ['El mundo en el tiempo', [['Mapa del mundo en el tiempo', '/atlas/#mundo'], ['Capas del tiempo', '/atlas/#mapa'], ['El mundo moderno', '/moderno/']]],
    ['Lenguas', [['El mundo en lenguajes', '/atlas/#lenguas'], ['Catálogo de lenguas', '/lenguas/']]],
    ['Las artes', [['Historia de la música', '/artes/#musica'], ['Historia del arte', '/artes/#arte'], ['Historia de la arquitectura', '/artes/#arquitectura'], ['Historia de la literatura', '/artes/#literatura']]],
    ['Las ciencias', [['Matemáticas', '/atlas/#matematicas'], ['El dinero', '/atlas/#dinero'], ['Historia de las ciencias', '/ciencias/#ciencia'], ['Tecnología', '/ciencias/#tecnologia'], ['Computación', '/ciencias/#computacion'], ['Lenguajes de programación', '/ciencias/#programacion'], ['Inteligencia artificial', '/ciencias/#ia'], ['El clima y la Tierra', '/ciencias/#clima'], ['Química y elementos', '/ciencias/#quimica'], ['Las estrellas y el origen de los átomos', '/ciencias/#estrellas']]],
    ['La vida', [['Historia de la medicina', '/vida/#medicina'], ['El cuerpo humano', '/vida/#cuerpo'], ['Las etapas de la vida', '/vida/#etapas'], ['Entender la salud', '/vida/#salud'], ['Los caminos de las poblaciones', '/vida/#poblaciones'], ['La pandemia y el ARN mensajero', '/vida/#covid']]],
    ['La curiosidad', [['El humor, el absurdo, el error y las paradojas', '/curiosidad/humor/']]],
    ['El proyecto', [['Inicio', '/'], ['La sala del atlas', '/atlas/'], ['Para docentes', '/profesores/'], ['Buscar', '/buscar/'], ['Acerca del atlas', '/acerca/'], ['Hoja de ruta', '/atlas/#hoja']]]
  ];
  var ZONAS = {'': 'Inicio', atlas: 'La sala del atlas', caminos: 'Caminos para curiosos', fichas: 'Fichas temáticas', pensamiento: 'Historia del pensamiento', fuentes: 'Fuentes', textos: 'Textos', biblioteca: 'Biblioteca', palabras: 'Palabras', lenguas: 'Lenguas', moderno: 'El mundo moderno', artes: 'Las artes', musica: 'Las artes', arte: 'Las artes', arquitectura: 'Las artes', literatura: 'Las artes', ciencias: 'Las ciencias', matematicas: 'Las ciencias', dinero: 'Las ciencias', ciencia: 'Las ciencias', tecnologia: 'Las ciencias', computacion: 'Las ciencias', programacion: 'Las ciencias', ia: 'Las ciencias', clima: 'Las ciencias', quimica: 'Las ciencias', estrellas: 'Las ciencias', vida: 'La vida', medicina: 'La vida', poblaciones: 'La vida', profesores: 'Para profesores', buscar: 'Buscar', acerca: 'Acerca del atlas', pasajes: 'Pasajes', curiosidad: 'La curiosidad'};
  var SUF = / · Atlas Comparado de las Culturas$/;
  function get(k, d) { try { var v = localStorage.getItem('atlas:' + k); return v ? JSON.parse(v) : d; } catch (e) { return d; } }
  function put(k, v) { try { localStorage.setItem('atlas:' + k, JSON.stringify(v)); } catch (e) {} }
  function esc(t) { return String(t).replace(/[&<>"]/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]; }); }
  function aqui() { return location.pathname + location.search + location.hash; }
  function titulo() { return (document.title || 'Atlas').replace(SUF, '').trim(); }
  // la sección visible: el último encabezado o bloque con id que queda por encima del borde superior
  function seccion() {
    var best = null, top = 120;
    var els = document.querySelectorAll('main section[id], main h2[id], main h3[id], main details[id], section[id], h2[id]');
    for (var i = 0; i < els.length; i++) {
      var r = els[i].getBoundingClientRect();
      if (r.height === 0 && r.width === 0) continue;
      if (r.top <= top) best = els[i]; else if (best) break;
    }
    if (!best) return null;
    var h = best.matches('h2,h3') ? best : best.querySelector('h2,h3,h4,summary');
    return {id: best.id, t: h ? h.textContent.replace(/\s+/g, ' ').trim().slice(0, 80) : ''};
  }
  function punto() {
    var s = seccion(), u = location.pathname + location.search;
    var hashApp = location.hash && /[?=]/.test(location.hash);  // vistas que viven en el hash (mapa, lenguas, gráficos)
    var url = hashApp ? u + location.hash : (s ? u + '#' + s.id : aqui());
    var t = titulo(); if (s && s.t && t.indexOf(s.t) < 0) t = t + ' · ' + s.t;
    return {u: url, y: Math.round(window.scrollY), t: t, ts: Date.now()};
  }
  // memoria automática: el último punto y el recorrido
  var timer = 0;
  function guardarUltimo() { if (!/\/buscar\//.test(location.pathname)) put('ultimo', punto()); }
  window.addEventListener('scroll', function () { clearTimeout(timer); timer = setTimeout(guardarUltimo, 1200); }, {passive: true});
  window.addEventListener('pagehide', guardarUltimo);
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'hidden') guardarUltimo(); });
  window.addEventListener('hashchange', function () { setTimeout(function () { guardarUltimo(); anotar(); }, 600); });
  function anotar() {
    var r = get('recorrido', []), p = {u: aqui(), t: titulo(), ts: Date.now()};
    if (r.length && r[0].u === p.u) return;
    r = r.filter(function (x) { return x.u !== p.u; }); r.unshift(p); put('recorrido', r.slice(0, 10));
  }
  // volver a un punto guardado: se pide el desplazamiento antes de salir y se aplica al llegar
  function irA(x) { put('volver', {u: x.u, y: x.y || 0}); location.href = x.u; }
  function restaurar() {
    var v = get('volver', null); if (!v) return;
    var u = location.pathname + location.search + location.hash;
    if (v.u === u || v.u.split('#')[0] === location.pathname + location.search) {
      try { localStorage.removeItem('atlas:volver'); } catch (e) {}
      if (v.y > 0) { var n = 0, f = function () { window.scrollTo(0, v.y); if (++n < 4) setTimeout(f, 500); }; setTimeout(f, 150); }
    }
  }
  // interfaz
  var css = '#guiaB{position:fixed;right:16px;bottom:16px;z-index:150;font:600 15px Spectral,Georgia,serif;background:#B08D57;color:#0B0F0D;border:0;border-radius:999px;padding:10px 18px;min-height:44px;box-shadow:0 4px 14px rgba(0,0,0,.35);cursor:pointer}' +
    '#guiaB:focus-visible,#guiaP button:focus-visible,#guiaP a:focus-visible,#guiaP input:focus-visible{outline:2px solid #E8D9B0;outline-offset:2px}' +
    '#guiaV{position:fixed;inset:0;z-index:180;background:rgba(0,0,0,.45)}' +
    '#guiaP{position:fixed;top:0;right:0;bottom:0;z-index:190;width:min(92vw,400px);background:#0F1512;color:#E8E2D0;border-left:1px solid #2C3A31;overflow-y:auto;overscroll-behavior:contain;padding:18px 18px 40px;font:15px/1.45 Spectral,Georgia,serif;box-shadow:-8px 0 30px rgba(0,0,0,.4)}' +
    '#guiaP h2{font:600 20px/1.2 Spectral,Georgia,serif;margin:0 0 6px;color:#E8D9B0}#guiaP h3{font:600 13px/1.3 system-ui,sans-serif;letter-spacing:.06em;text-transform:uppercase;color:#9FB39A;margin:18px 0 6px}' +
    '#guiaP a{color:#E8D9B0;text-decoration:none}#guiaP a:hover{text-decoration:underline}#guiaP ul{list-style:none;margin:0;padding:0}#guiaP li{margin:3px 0;display:flex;gap:6px;align-items:baseline}#guiaP li a{flex:1}' +
    '#guiaP .gx{background:none;border:0;color:#9FB39A;cursor:pointer;font-size:16px;padding:0 4px}#guiaP .gc{position:absolute;top:12px;right:12px;font-size:22px}' +
    '#guiaP .gm{font-size:13px;color:#9FB39A}#guiaP .gb{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0}#guiaP .gb button{font:600 14px Spectral,Georgia,serif;background:#1E2A23;color:#E8D9B0;border:1px solid #3A4B40;border-radius:999px;padding:7px 12px;cursor:pointer;min-height:36px}' +
    '#guiaP form{display:flex;gap:6px;margin:10px 0}#guiaP input{flex:1;font:15px Spectral,Georgia,serif;background:#0B0F0D;color:#E8E2D0;border:1px solid #3A4B40;border-radius:8px;padding:8px 10px}' +
    '#guiaP details{border-top:1px solid #22302A;padding:4px 0}#guiaP summary{cursor:pointer;padding:5px 0;font-weight:600}#guiaP details ul{padding:0 0 6px 12px}' +
    '#guiaP .gs{background:#1A241F;border:1px solid #33453A;border-radius:10px;padding:10px 12px;margin:10px 0}#guiaP .gs a{font-weight:600}' +
    '#guiaP .gok{color:#9FB39A;font-size:13px;min-height:1.2em}' +
    '@media (max-width:700px){#guiaB{right:10px;bottom:10px;padding:8px 14px;font-size:14px;opacity:.94}body{padding-bottom:64px}}' +
    '@media print{#guiaB,#guiaP,#guiaV{display:none!important}}';
  function hora(ts) { try { return new Date(ts).toLocaleString('es', {day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit'}); } catch (e) { return ''; } }
  function lista(arr, clave) {
    if (!arr.length) return '<p class="gm">' + (clave === 'marcas' ? 'Todavía no hay marcadores. Pulsa «Guardar este punto» donde quieras volver.' : 'Aún no hay recorrido.') + '</p>';
    return '<ul>' + arr.map(function (x, i) { return '<li><a href="' + esc(x.u) + '" data-g="' + clave + '" data-i="' + i + '">' + esc(x.t) + '</a>' + (clave === 'marcas' ? '<button class="gx" type="button" data-del="' + i + '" aria-label="Borrar el marcador ' + esc(x.t) + '">×</button>' : '') + '</li>'; }).join('') + '</ul>';
  }
  function migas() {
    var seg = location.pathname.split('/').filter(Boolean), z = ZONAS[seg[0] || ''] || '', s = seccion();
    var m = ['<a href="/">Inicio</a>'];
    if (seg.length) m.push('<a href="/' + esc(seg[0]) + '/">' + esc(z || seg[0]) + '</a>');
    var t = titulo(); if (seg.length > 1 || !z) m.push(esc(t));
    if (s && s.t) m.push(esc(s.t));
    return m.join(' › ');
  }
  function areas() {
    var p = location.pathname;
    return AREAS.map(function (a) {
      var dentro = a[1].some(function (x) { return x[1].split('#')[0] === p && p !== '/'; });
      return '<details' + (dentro ? ' open' : '') + '><summary>' + esc(a[0]) + '</summary><ul>' + a[1].map(function (x) { return '<li><a href="' + x[1] + '">' + esc(x[0]) + '</a></li>'; }).join('') + '</ul></details>';
    }).join('');
  }
  var P, Vl, B, ultimoAbierto = null;
  function pintar() {
    var u = get('ultimo', null), m = get('marcas', []), r = get('recorrido', []).filter(function (x) { return x.u !== aqui(); });
    var seguir = (ultimoAbierto && ultimoAbierto.u && ultimoAbierto.u.split('#')[0] !== location.pathname + location.search) ? ultimoAbierto : null;
    P.innerHTML = '<button class="gx gc" type="button" id="guiaX" aria-label="Cerrar el índice">×</button>' +
      '<h2 id="guiaT">Índice del atlas</h2><p class="gm">Estás en: ' + migas() + '</p>' +
      '<form action="/buscar/" method="get" role="search"><input name="q" type="search" placeholder="Buscar en todo el atlas" aria-label="Buscar en todo el atlas"><button class="gx" type="submit" aria-label="Buscar">→</button></form>' +
      '<div class="gb"><button type="button" id="guiaS">★ Guardar este punto</button><button type="button" id="guiaC">Copiar enlace a este punto</button></div><p class="gok" id="guiaOk" aria-live="polite"></p>' +
      (seguir ? '<div class="gs"><span class="gm">Seguir donde lo dejaste (' + esc(hora(seguir.ts)) + ')</span><br><a href="' + esc(seguir.u) + '" data-g="seguir">' + esc(seguir.t) + '</a></div>' : '') +
      '<h3>Tus marcadores</h3>' + lista(m, 'marcas') +
      '<h3>Tu recorrido</h3>' + lista(r.slice(0, 10), 'recorrido') +
      '<h3>Todo el atlas</h3>' + areas() +
      '<p class="gm" style="margin-top:16px">Los marcadores, el recorrido y el último punto se guardan solo en este navegador. No salen de tu equipo.' + (m.length || r.length ? ' <button class="gx" type="button" id="guiaBorrar" style="font-size:13px;text-decoration:underline">Borrar todo</button>' : '') + '</p>';
    P.querySelector('#guiaX').onclick = cerrar;
    P.querySelector('#guiaS').onclick = function () {
      var p = punto(), m = get('marcas', []); m = m.filter(function (x) { return x.u !== p.u; }); m.unshift(p); put('marcas', m.slice(0, 50));
      pintar(); P.querySelector('#guiaOk').textContent = 'Guardado: ' + p.t;
    };
    P.querySelector('#guiaC').onclick = function () {
      var p = punto(), url = location.origin + p.u, ok = function () { var o = P.querySelector('#guiaOk'); if (o) o.textContent = 'Enlace copiado: puedes pegarlo en otro equipo o enviarlo.'; };
      try { navigator.clipboard.writeText(url).then(ok, function () { prompt('Copia este enlace:', url); }); } catch (e) { prompt('Copia este enlace:', url); }
    };
    var bo = P.querySelector('#guiaBorrar'); if (bo) bo.onclick = function () { if (confirm('¿Borrar los marcadores y el recorrido de este navegador?')) { put('marcas', []); put('recorrido', []); pintar(); } };
    P.querySelectorAll('[data-del]').forEach(function (b) { b.onclick = function () { var m = get('marcas', []); m.splice(+b.dataset.del, 1); put('marcas', m); pintar(); }; });
    P.querySelectorAll('a[data-g]').forEach(function (a) {
      a.onclick = function (e) {
        var g = a.dataset.g, x = g === 'seguir' ? seguir : g === 'marcas' ? get('marcas', [])[+a.dataset.i] : get('recorrido', []).filter(function (y) { return y.u !== aqui(); })[+a.dataset.i];
        if (!x) return; e.preventDefault(); cerrar(); irA(x);
      };
    });
    P.querySelectorAll('details a, form').forEach(function (n) { n.addEventListener(n.tagName === 'FORM' ? 'submit' : 'click', function () { setTimeout(cerrar, 10); }); });
  }
  function abrir() {
    if (!P) {
      Vl = document.createElement('div'); Vl.id = 'guiaV'; Vl.onclick = cerrar;
      P = document.createElement('aside'); P.id = 'guiaP'; P.setAttribute('role', 'dialog'); P.setAttribute('aria-modal', 'true'); P.setAttribute('aria-labelledby', 'guiaT');
      document.body.appendChild(Vl); document.body.appendChild(P);
    }
    pintar(); Vl.hidden = false; P.hidden = false; B.setAttribute('aria-expanded', 'true');
    var i = P.querySelector('input'); if (i && window.matchMedia('(min-width: 700px)').matches) i.focus(); else P.querySelector('#guiaX').focus();
  }
  function cerrar() { if (!P) return; P.hidden = true; Vl.hidden = true; B.setAttribute('aria-expanded', 'false'); B.focus(); }
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && P && !P.hidden) cerrar();
    if (e.key === 'Tab' && P && !P.hidden) {  // el foco no sale del panel mientras está abierto
      var f = P.querySelectorAll('a,button,input'); if (!f.length) return;
      if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
    }
  });
  function iniciar() {
    ultimoAbierto = get('ultimo', null);  // el punto anterior, antes de que esta visita lo sustituya
    var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
    B = document.createElement('button'); B.id = 'guiaB'; B.type = 'button'; B.textContent = '☰ Índice'; B.setAttribute('aria-haspopup', 'dialog'); B.setAttribute('aria-expanded', 'false'); B.onclick = abrir;
    document.body.appendChild(B);
    anotar(); restaurar();
    window.guiaAtlas = {abrir: abrir, ultimo: function () { return ultimoAbierto; }, irA: irA};
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', iniciar); else iniciar();
})();
