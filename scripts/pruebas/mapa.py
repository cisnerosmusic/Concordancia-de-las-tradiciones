"""Prueba de humo del mapa «El mundo en el tiempo» en un navegador real.

Requiere Playwright con Chromium (pip install playwright; playwright install chromium) y el sitio
servido en local: desde la raíz del repositorio, `python3 -m http.server 8766`.
Uso: python3 scripts/pruebas/mapa.py [http://localhost:8766]

Comprueba que el mapa carga desde un enlace directo, que responden los botones principales
(detalle, filtros, clima, silencios, capas, temas, historias narradas, comparación, lupa, enlace
e imagen) y que la página no da errores de JavaScript. Termina con código 1 si algo falla.
"""
import sys
from playwright.sync_api import sync_playwright

BASE = (sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8766').rstrip('/')
fallos = []

def comprueba(cond, que):
    print(('ok    ' if cond else 'FALLA ') + que)
    if not cond: fallos.append(que)

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 1300, 'height': 900}, accept_downloads=True)
    pg = ctx.new_page(); errores = []
    pg.on('pageerror', lambda e: errores.append(str(e)))
    n = lambda sel: pg.evaluate(f"document.querySelectorAll('{sel}').length")

    pg.goto(BASE + '/atlas/#mundo?a=-1200'); pg.wait_for_timeout(4500)
    comprueba(n('#geo > g') > 3, 'el mapa se dibuja desde un enlace directo')
    comprueba('1200 a. C.' in pg.inner_text('#geoYr'), 'el enlace fija el año')
    total = n('.ge.on')
    pg.click('#geoFs'); pg.click('[data-dl=g]'); pg.wait_for_timeout(400)
    comprueba(n('.ge.on') == 0, 'el nivel general oculta los acontecimientos')
    pg.click('[data-dl=c]'); pg.click('[data-tf=guerra]'); pg.wait_for_timeout(400)
    comprueba(n('.ge.on') < total, 'el filtro por tipo oculta las guerras')
    pg.click('[data-tf=guerra]')

    pg.goto(BASE + '/atlas/#mundo?a=-20000'); pg.wait_for_timeout(4000)
    comprueba(n('.g-cli.on') == 1 and 'Último máximo glacial' in pg.inner_text('#geoP'), 'clima: hielos y fase del máximo glacial')
    pg.click('#geoS'); pg.wait_for_timeout(600)
    comprueba('Silencios.' in pg.inner_text('#geoP'), 'silencios: aviso en el panel')

    pg.goto(BASE + '/atlas/#mundo?a=800&cap=rel'); pg.wait_for_timeout(4500)
    comprueba(n('.gcp.on') > 3, 'capa de religiones en 800')
    pg.goto(BASE + '/atlas/#mundo?a=1000&t=dil'); pg.wait_for_timeout(4000)
    comprueba('tema: el diluvio' in pg.inner_text('#geoP').lower(), 'tema del diluvio desde un enlace')
    pg.click('[data-tr=p]'); pg.wait_for_timeout(400)
    comprueba(0 < n('.ge.on') < 9, 'solo paralelos independientes')
    pg.select_option('#geoT', ''); pg.wait_for_timeout(500)

    pg.select_option('#geoNs', 'pac'); pg.click('#geoNb'); pg.wait_for_timeout(2000)
    comprueba('Pacífico' in pg.inner_text('#geoNa'), 'historia narrada en marcha')
    pg.click('#geoNb'); pg.wait_for_timeout(300)

    pg.goto(BASE + '/atlas/#mundo?a=1000'); pg.wait_for_timeout(4000)
    pg.click('#geoC'); pg.evaluate("(()=>{const r=document.getElementById('geoR');r.value=1150;r.dispatchEvent(new Event('input'))})()"); pg.wait_for_timeout(600)
    comprueba('frente a' in pg.inner_text('#geoP').lower(), 'comparar dos fechas')
    pg.click('#geoC'); pg.click('#geoZt'); pg.wait_for_timeout(300)
    comprueba(pg.inner_text('#geoLt').startswith('Lupa: de'), 'lupa temporal')
    with pg.expect_download(timeout=30000) as d: pg.click('#geoX')
    comprueba(d.value.suggested_filename.endswith('.png'), 'descarga de la vista como imagen')
    pg.click('#geoL'); pg.wait_for_timeout(300)
    comprueba(pg.evaluate('location.hash').startswith('#mundo?a='), 'enlace a la vista')

    comprueba(not errores, 'sin errores de JavaScript' + ('' if not errores else ': ' + '; '.join(errores[:3])))
    b.close()

print('\n%d fallos' % len(fallos)); sys.exit(1 if fallos else 0)
