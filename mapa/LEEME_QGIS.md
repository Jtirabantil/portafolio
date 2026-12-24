# Mapa «Dónde he trabajado»: cómo abrirlo y mejorarlo en QGIS 3.44

## Archivos de esta carpeta
- `mapa_donde_he_trabajado_A4.pdf`: mapa listo para imprimir o adjuntar (A4 vertical).
- `mapa_donde_he_trabajado.png`: el mismo mapa en alta resolución (300 ppp).
- `mapa_web.jpg`: versión liviana para la página web.
- `regiones.geojson`: límites de Cajamarca, Amazonas y San Martín.
- `distritos_trabajados.geojson`: los 19 distritos donde trabajaste, con su UBIGEO.
- `lugares.geojson`: capitales de esos distritos, con zona y proyectos.

Los límites vienen de los límites censales del INEI en versión simplificada. Sistema de coordenadas del mapa: WGS 84 / UTM zona 18S (EPSG:32718).

## Pasos en QGIS (unos 20 minutos)
1. Copia la carpeta `mapa` a tu laptop.
2. Abre QGIS y crea un proyecto nuevo. En Proyecto > Propiedades > SRC elige **EPSG:32718**.
3. Arrastra a QGIS los tres archivos `.geojson`, en este orden: regiones, distritos_trabajados, lugares.
4. Si tienes los límites oficiales completos del INEI o del IGN en shapefile, agrégalos también y úsalos en lugar de `regiones.geojson` para tener bordes más finos.
5. Simbología de `distritos_trabajados`: Categorizado por el campo `departamento`, con verde para San Martín, azul petróleo para Amazonas y ocre para Cajamarca, y transparencia de 40%.
6. Etiquetas de `lugares`: campo `lugar`, letra en negrita de 9 pt con búfer blanco de 1 mm.
7. Fondo opcional: con el complemento **QuickMapServices**, agrega «ESRI Satellite» o «OpenTopoMap».
8. Proyecto > Nuevo diseño de impresión: agrega el mapa, la leyenda, la barra de escala, la flecha del norte y un mapa pequeño del Perú. Exporta a PDF y a PNG de 300 ppp.

Si guardas tu versión como `mapa_donde_he_trabajado.png`, la página nueva la usará en lugar de la que preparé.
