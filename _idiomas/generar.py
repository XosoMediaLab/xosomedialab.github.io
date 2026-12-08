# -*- coding: utf-8 -*-
"""Genera las versiones de idioma de la web del estudio a partir de /index.html (castellano).

Uso (desde la raíz del repo):  python _idiomas/generar.py

- /index.html es el original: se edita a mano. El script rellena en él (y en las traducciones)
  los bloques <!--hreflang-->, <!--selector--> y <!--pie-->.
- Las traducciones están en _idiomas/traducciones.txt: bloques «es: / va: / ca: / gl: / eu: / en:».
  Cada frase «es:» se busca literalmente en el HTML y se cambia por la de cada idioma.
  Si una frase en castellano ya no existe (porque se ha cambiado /index.html), el script se para
  y dice cuál: hay que actualizar la frase en traducciones.txt y sus traducciones.
- La carpeta empieza por «_» para que GitHub Pages (Jekyll) no la publique.
"""
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = "https://xosomedialab.com"

# código, ruta, lang/hreflang, nombre, código corto, «Idioma de la web»
IDIOMAS = [
    ("es", "/", "es", "Español", "ES", "Idioma de la web"),
    ("va", "/va/", "ca-ES-valencia", "Valencià", "VA", "Idioma de la web"),
    ("ca", "/ca/", "ca", "Català", "CA", "Idioma del web"),
    ("gl", "/gl/", "gl", "Galego", "GL", "Idioma da web"),
    ("eu", "/eu/", "eu", "Euskara", "EU", "Webgunearen hizkuntza"),
    ("en", "/en/", "en", "English", "EN", "Website language"),
]

_BORDE = '<rect width="27" height="18" fill="none" stroke="rgba(0,0,0,.18)"/>'
_SENYERA = ('<rect width="27" height="18" fill="#fcdd09"/><rect y="2" width="27" height="2" fill="#da121a"/>'
            '<rect y="6" width="27" height="2" fill="#da121a"/><rect y="10" width="27" height="2" fill="#da121a"/>'
            '<rect y="14" width="27" height="2" fill="#da121a"/>')
BANDERAS = {  # las mismas de fichasadaptadas.com; la del Reino Unido para el inglés
    "es": '<rect width="27" height="18" fill="#c60b1e"/><rect y="4.5" width="27" height="9" fill="#ffc400"/>',
    "va": _SENYERA + '<rect width="6" height="18" fill="#0f47af"/>',
    "ca": _SENYERA,
    "gl": '<rect width="27" height="18" fill="#fff"/><path d="M0 0L27 18" stroke="#0099cc" stroke-width="4"/>',
    "eu": ('<rect width="27" height="18" fill="#d52b1e"/><path d="M0 0L27 18M27 0L0 18" stroke="#009b48" stroke-width="2.6"/>'
           '<path d="M13.5 0V18M0 9H27" stroke="#fff" stroke-width="2.4"/>'),
    "en": ('<rect width="27" height="18" fill="#012169"/><path d="M0 0L27 18M27 0L0 18" stroke="#fff" stroke-width="3.6"/>'
           '<path d="M0 0L27 18M27 0L0 18" stroke="#c8102e" stroke-width="1.2"/>'
           '<path d="M13.5 0V18M0 9H27" stroke="#fff" stroke-width="6"/><path d="M13.5 0V18M0 9H27" stroke="#c8102e" stroke-width="3.6"/>'),
}


def bandera(cod):
    return ('<svg class="bandera" width="21" height="14" viewBox="0 0 27 18" aria-hidden="true" focusable="false">'
            + BANDERAS[cod] + _BORDE + '</svg>')


def enlace(idioma, actual):
    cod, ruta, lang, nombre = idioma[:4]
    cur = ' aria-current="true"' if cod == actual else ""
    return f'<a href="{ruta}" hreflang="{lang}" lang="{lang}"{cur}>{bandera(cod)} {nombre}</a>'


def bloque_hreflang():
    lineas = [f'<link rel="alternate" hreflang="{lang}" href="{WEB}{ruta}">' for _, ruta, lang, *_ in IDIOMAS]
    lineas.append(f'<link rel="alternate" hreflang="x-default" href="{WEB}/">')
    return "<!--hreflang-->\n" + "\n".join(lineas) + "\n<!--/hreflang-->"


def bloque_selector(actual):
    i = next(x for x in IDIOMAS if x[0] == actual)
    items = "".join(f"<li>{enlace(x, actual)}</li>" for x in IDIOMAS)
    return ('<!--selector--><details class="idioma">\n'
            f'      <summary aria-label="{i[5]}">{bandera(actual)} <span>{i[4]}</span></summary>\n'
            f'      <ul>{items}</ul>\n'
            '    </details><!--/selector-->')


def bloque_pie(actual):
    return ('<!--pie--><p class="idiomas-pie">' + " · ".join(enlace(x, actual) for x in IDIOMAS)
            + '</p><!--/pie-->')


def rellenar(html, actual):
    html = re.sub(r"<!--hreflang-->.*?<!--/hreflang-->", lambda m: bloque_hreflang(), html, count=1, flags=re.S)
    html = re.sub(r"<!--selector-->.*?<!--/selector-->", lambda m: bloque_selector(actual), html, count=1, flags=re.S)
    html = re.sub(r"<!--pie-->.*?<!--/pie-->", lambda m: bloque_pie(actual), html, count=1, flags=re.S)
    return html


def leer_traducciones():
    ruta = os.path.join(RAIZ, "_idiomas", "traducciones.txt")
    with open(ruta, encoding="utf-8") as f:
        texto = f.read()
    pares = []
    for n, bloque in enumerate(re.split(r"\n\s*\n", texto)):
        d = {}
        for linea in bloque.split("\n"):
            if not linea.strip() or linea.startswith("#"):
                continue
            m = re.match(r"^(es|va|ca|gl|eu|en): (.*)$", linea)
            if not m:
                sys.exit(f"traducciones.txt, bloque {n + 1}: línea no válida: {linea!r}")
            d[m.group(1)] = m.group(2)
        if d:
            if "es" not in d:
                sys.exit(f"traducciones.txt, bloque {n + 1}: falta la línea es:")
            pares.append(d)
    return pares


def main():
    ruta_es = os.path.join(RAIZ, "index.html")
    with open(ruta_es, encoding="utf-8") as f:
        original = f.read()
    es = rellenar(original, "es")
    if es != original:
        with open(ruta_es, "w", encoding="utf-8", newline="\n") as f:
            f.write(es)
    pares = leer_traducciones()
    errores = []
    for cod, ruta, lang, *_ in IDIOMAS[1:]:
        html = rellenar(es, cod)
        html = html.replace('<!DOCTYPE html>\n<html lang="es">',
                            f'<!DOCTYPE html>\n<!-- Generado por _idiomas/generar.py a partir de /index.html: no editar a mano -->\n<html lang="{lang}">', 1)
        html = html.replace(f'<link rel="canonical" href="{WEB}/">', f'<link rel="canonical" href="{WEB}{ruta}">', 1)
        html = html.replace(f'<meta property="og:url" content="{WEB}/">', f'<meta property="og:url" content="{WEB}{ruta}">', 1)
        for d in pares:
            if cod not in d:
                continue
            if d["es"] not in html:
                errores.append(f"[{cod}] no está en el HTML: {d['es']}")
                continue
            html = html.replace(d["es"], d[cod])
        os.makedirs(os.path.join(RAIZ, cod), exist_ok=True)
        with open(os.path.join(RAIZ, cod, "index.html"), "w", encoding="utf-8", newline="\n") as f:
            f.write(html)
        print(f"{cod}/index.html")
    if errores:
        print("\n".join(errores))
        sys.exit(1)


if __name__ == "__main__":
    main()
