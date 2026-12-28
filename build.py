#!/usr/bin/env python3
"""Arma index.html a partir del catálogo en Google Sheets.

Uso:
  python3 build.py              usa los CSV de datos/catalogo/
  python3 build.py --descargar  baja primero el catálogo de Google Sheets

Para --descargar, la hoja debe estar compartida como «Cualquier persona con el
enlace puede ver». Solo se publican las filas con «Publicar» = Sí.
No necesita librerías externas.
"""
import csv, json, math, os, re, sys, unicodedata, urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
HOJA = os.environ.get('CATALOGO_ID', '1h3npwXCSTX6-h_rkpl5rw2yaVSIv7y8Pbf-WQvif6KI')
PESTANAS = {'Componentes': 1, 'Servicios': 2, 'Proyectos': 3, 'Aplicativos': 4, 'Ubicaciones': 5}
CAT_DIR = os.path.join(AQUI, 'datos', 'catalogo')
GEO_DIR = os.path.join(AQUI, 'datos', 'geo')

REGIONES = {  # clave de la página, nombre en el catálogo, nombre INEI, subtítulo
    'cajamarca': ('Cajamarca', 'CAJAMARCA', 'Jaén, San Ignacio y el departamento de Cajamarca'),
    'amazonas': ('Amazonas', 'AMAZONAS', 'Bagua Grande, Bagua y Chachapoyas'),
    'sanmartin': ('San Martín', 'SAN MARTIN', 'Alto Mayo, Moyobamba, Lamas y Sisa'),
}
# posición de la etiqueta respecto del punto (en píxeles); los lugares nuevos van a la derecha
DESPLAZA = {'Moyobamba': (8, -4), 'Jepelacio': (8, 12), 'Soritor': (-8, 16), 'Rioja': (-8, 0), 'Alonso de Alvarado': (-8, 4), 'Lamas': (8, 4), 'Tabalosos': (0, -10), 'Shanao': (0, 21),
            'San José de Sisa': (8, 6), 'Bagua Grande': (8, 14), 'Bagua': (-8, 0), 'La Peca': (8, -2), 'Aramango': (8, 2),
            'Copallín': (8, 6), 'Chachapoyas': (-8, 4), 'Jaén': (-8, 4), 'San Ignacio': (8, 4), 'Tabaconas': (8, 14), 'Cajamarca': (8, 4)}
ETIQUETAS = {'cajamarca': (-78.75, -6.5), 'amazonas': (-78.08, -4.3), 'sanmartin': (-76.9, -7.2)}
RIOS_ROTULOS = [('Río Marañón', -77.95, -5.05, 35), ('Río Huallaga', -76.25, -6.95, -62)]


def descargar():
    os.makedirs(CAT_DIR, exist_ok=True)
    for nombre, gid in PESTANAS.items():
        url = f'https://docs.google.com/spreadsheets/d/{HOJA}/export?format=csv&gid={gid}'
        with urllib.request.urlopen(url, timeout=60) as r:
            datos = r.read().decode('utf-8')
        if datos.lstrip().startswith('<'):
            sys.exit('La hoja no está compartida con enlace: no se pudo bajar ' + nombre)
        with open(os.path.join(CAT_DIR, nombre + '.csv'), 'w', encoding='utf-8', newline='') as f:
            f.write(datos)
        print('Descargado', nombre)


def leer(nombre):
    with open(os.path.join(CAT_DIR, nombre + '.csv'), encoding='utf-8') as f:
        filas = list(csv.DictReader(f))
    return [{k.strip(): (v or '').strip() for k, v in r.items() if k} for r in filas]


def si(v):
    return v.strip().lower() in ('sí', 'si', 'x', 'true', 'verdadero')


def slug(t):
    t = unicodedata.normalize('NFD', t)
    return ''.join(c for c in t.lower() if 'a' <= c <= 'z')


def orden(r):
    try:
        return float(r.get('Orden') or 999)
    except ValueError:
        return 999


def periodo(a):
    """«2013-2016» -> [2013, 2016]; «2021» -> [2021, 2021]"""
    n = [int(x) for x in re.findall(r'\d{4}', a)]
    return [n[0], n[-1]] if n else [0, 0]


def lugares(p, ubic):
    """Distritos de un proyecto: los que nombra su texto del mapa o, si no nombra ninguno, los de su zona."""
    region = [u for u in ubic if u['Región'] == p['Región']]
    corto = lambda u: u['Lugar'].split(' (')[0]
    # «Cooperativa Bagua Grande» es el nombre de una organización, no el lugar del trabajo
    limpio = lambda t: re.sub(r'Cooperativa(?: [A-ZÁÉÍÓÚ]\w+)+', '', t)

    def nombrados(texto):
        hay = []
        for u in region:
            n = corto(u)
            if n == p['Región'] and p['Zona'] != n:
                continue  # el texto se refiere a la región, no al distrito del mismo nombre
            if re.search(r'(?<!\w)' + re.escape(n) + r'(?!\w|\s+Grande)', limpio(texto)):
                hay.append(n)
        return hay

    hay = nombrados(p.get('Texto en el mapa') or p['Descripción']) or nombrados(p.get('Título en el mapa', ''))
    return (hay or [corto(u) for u in region if corto(u) == p['Zona']]
            or [corto(u) for u in region if u.get('Zona del mapa') == p['Zona'] and p['Zona'] != p['Región']])


def catalogo():
    comps = sorted([r for r in leer('Componentes') if si(r.get('Publicar', ''))], key=orden)
    serv = sorted([r for r in leer('Servicios') if si(r.get('Publicar', ''))], key=orden)
    proy = [r for r in leer('Proyectos') if si(r.get('Publicar', ''))]
    ubic = leer('Ubicaciones')

    cat = {
        'serv': [{'id': s['ID'], 'nombre': s['Nombre'], 'desc': s['Descripción'], 'dest': si(s.get('Destacado', '')), 'top': si(s.get('Principal (máx. 6)', s.get('Principal', '')))} for s in serv],
        'comps': [{'nombre': c['Nombre'], 'para': c['Para quién'], 'foto': c.get('Foto') or 'img/c1b.jpg', 'alt': c.get('Texto alternativo') or c['Nombre'],
                   'serv': [s['ID'] for s in serv if s['Componente'] == c['ID']]} for c in comps],
        'casos': [{'id': p['ID'], 'cifra': p['Cifra'], 'texto': p['Texto de la cifra'], 'desc': p['Descripción']}
                  for p in proy if p['Tipo'] == 'Caso destacado'],
    }
    # textos alternativos de las fotos de componentes que ya tenía la página
    alt = {'img/c1b.jpg': 'Equipo técnico revisa fichas de campo en una parcela de cacao', 'img/c2b.jpg': 'Parcela de cacao con árboles de sombra',
           'img/c3.jpg': 'Vivero agroforestal con plantones bajo malla', 'img/c4.jpg': 'Productoras muestran granos de cacao fermentado',
           'img/c5.jpg': 'Capacitación a productores en un cafetal'}
    for c in cat['comps']:
        c['alt'] = alt.get(c['foto'], c['alt'])

    cat['regiones'] = {k: [v[0], v[2]] for k, v in REGIONES.items()}
    cat['subs'] = {slug(p['Zona']): p['Zona'] for p in proy
                   if p['Región'] == REGIONES['sanmartin'][0] and p['Zona'] and p['Zona'] != 'Toda la región'}
    # recorrido: alimenta la lista, el mapa y la línea de tiempo
    claves = {v[0]: k for k, v in REGIONES.items()}
    cat['recorrido'] = sorted([{
        'id': p['ID'], 'caso': p['Tipo'] == 'Caso destacado', 'cifra': p['Cifra'],
        'titulo': p.get('Título en el mapa') or p['Organización'],
        'texto': p.get('Texto en el mapa') or p['Descripción'], 'cargo': p['Cargo'],
        'foto': p.get('Foto', ''), 'nota': p.get('Nota de la foto', ''),
        'anios': periodo(p['Años']), 'region': claves[p['Región']], 'zona': p['Zona'],
        'lugares': lugares(p, ubic),
    } for p in proy if p['Región'] in claves], key=lambda x: x['anios'][::-1], reverse=True)
    return cat, ubic


# ---------- mapa SVG a partir de los límites del INEI ----------
def mapa_svg(ubic):
    cargar = lambda n: json.load(open(os.path.join(GEO_DIR, n), encoding='utf-8'))
    dep = cargar('peru_departamental_simple.geojson')
    dist = cargar('peru_distrital_simple.geojson')
    opc = lambda n: cargar(n) if os.path.exists(os.path.join(GEO_DIR, n)) else {'features': []}
    paises, rios, vias = opc('contexto_paises.geojson'), opc('rios.geojson'), opc('vias.geojson')
    inei = {v[1]: k for k, v in REGIONES.items()}
    focos = [f for f in dep['features'] if f['properties']['NOMBDEP'] in inei]

    def anillos(geom):
        if geom['type'] == 'Polygon':
            return geom['coordinates']
        return [r for p in geom['coordinates'] for r in p]

    def lineas(geom):
        if geom['type'] == 'LineString':
            return [geom['coordinates']]
        if geom['type'] == 'MultiLineString':
            return geom['coordinates']
        return []

    xs = [c[0] for f in focos for r in anillos(f['geometry']) for c in r]
    ys = [c[1] for f in focos for r in anillos(f['geometry']) for c in r]
    lat0 = math.radians((min(ys) + max(ys)) / 2)
    kx = math.cos(lat0)
    W, pad = 800, 46
    esc = (W - 2 * pad) / ((max(xs) - min(xs)) * kx)
    H = round((max(ys) - min(ys)) * esc + 2 * pad)
    x0, y1 = min(xs), max(ys)

    def P(lon, lat):
        return ((lon - x0) * kx * esc + pad, (y1 - lat) * esc + pad)

    def d(geom):
        return ''.join('M' + 'L'.join('%.1f %.1f' % P(*c[:2]) for c in r) + 'Z' for r in anillos(geom))

    def dl(geom):
        return ''.join('M' + 'L'.join('%.1f %.1f' % P(*c[:2]) for c in r) for r in lineas(geom))

    partes = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Mapa de Cajamarca, Amazonas y San Martín con los distritos donde he trabajado">',
              f'<defs><clipPath id="marco"><rect x="0" y="0" width="{W}" height="{H}" rx="18"/></clipPath></defs>',
              f'<g clip-path="url(#marco)"><rect x="0" y="0" width="{W}" height="{H}" class="m-mar"/>']
    for f in paises['features']:
        partes.append(f'<path class="m-tierra" d="{d(f["geometry"])}"/>')
    for f in dep['features']:
        if f['properties']['NOMBDEP'] not in inei:
            partes.append(f'<path class="m-vec" d="{d(f["geometry"])}"/>')
    for f in focos:
        clave = inei[f['properties']['NOMBDEP']]
        partes.append(f'<g class="zona z-{clave}" data-z="{clave}" tabindex="0" role="button" aria-label="Región {REGIONES[clave][0]}"><path d="{d(f["geometry"])}"/></g>')
    for f in vias['features']:
        if (f['properties'].get('scalerank') or 99) <= 7:
            partes.append(f'<path class="m-via" d="{dl(f["geometry"])}"/>')
    for f in rios['features']:
        partes.append(f'<path class="m-rio" d="{dl(f["geometry"])}"/>')
    # distritos: cada uno abre sus proyectos
    lug = {}
    for u in ubic:
        cod = (u.get('UBIGEO (INEI)') or '').zfill(6)
        if cod.strip('0'):
            lug[cod] = u
    for f in dist['features']:
        cod = f['properties']['IDDIST']
        if cod in lug:
            u = lug[cod]
            clave = next((k for k, v in REGIONES.items() if v[0] == u['Región']), '')
            nombre = u['Lugar'].split(' (')[0]
            partes.append(f'<path class="m-dist d-{clave}" d="{d(f["geometry"])}" data-z="{clave}" data-lugar="{nombre}" data-zona="{u.get("Zona del mapa", "")}" tabindex="0" role="button" aria-label="Distrito {f["properties"]["NOMBDIST"].title()}"><title>{f["properties"]["NOMBDIST"].title()}</title></path>')
    for clave, (lo, la) in ETIQUETAS.items():
        x, y = P(lo, la)
        partes.append(f'<text x="{x:.0f}" y="{y:.0f}" class="zl zl-{clave}" text-anchor="middle">{REGIONES[clave][0]}</text>')
    for nombre, lo, la, rot in RIOS_ROTULOS:
        x, y = P(lo, la)
        partes.append(f'<text class="m-rrot" transform="translate({x:.0f} {y:.0f}) rotate({rot})" text-anchor="middle">{nombre}</text>')
    x, y = P(-79.2, -4.15)
    partes.append(f'<text x="{x:.0f}" y="{y:.0f}" class="m-pais" text-anchor="middle">ECUADOR</text>')
    partes.append(f'<text x="{pad - 6}" y="{H - 30}" class="m-oceano">Océano Pacífico</text>')
    partes.append('<g class="m-pts">')
    for u in ubic:
        try:
            lat, lon = float(u['Latitud']), float(u['Longitud'])
        except (KeyError, ValueError):
            continue
        x, y = P(lon, lat)
        nombre = u['Lugar'].split(' (')[0]
        dx, dy = DESPLAZA.get(nombre, (8, 4))
        ancla = ' text-anchor="end"' if dx < 0 else (' text-anchor="middle"' if dx == 0 else '')
        # desplazamiento en em: la etiqueta conserva su distancia al punto cuando el mapa se acerca
        partes.append(f'<g data-lugar="{nombre}"><circle cx="{x:.1f}" cy="{y:.1f}" r="4.5"/><text x="{x:.1f}" y="{y:.1f}" dx="{dx / 16:.2f}em" dy="{dy / 16:.2f}em"{ancla}>{nombre}</text></g>')
    partes.append('</g></g></svg>')
    return '\n'.join(partes)


def main():
    if '--descargar' in sys.argv:
        descargar()
    cat, ubic = catalogo()
    html = open(os.path.join(AQUI, 'plantilla.html'), encoding='utf-8').read()
    datos = json.dumps(cat, ensure_ascii=False).replace('</', '<\\/')
    html = html.replace('/*CATALOGO*/null', datos).replace('<!--MAPA_SVG-->', mapa_svg(ubic))
    with open(os.path.join(AQUI, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"index.html listo: {len(cat['serv'])} servicios, {len(cat['comps'])} componentes, {len(cat['casos'])} casos")


if __name__ == '__main__':
    main()
