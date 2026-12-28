# Portafolio de José Tirabanti

La página (`index.html`) se arma sola a partir del catálogo en Google Sheets.

- `plantilla.html`: diseño y partes interactivas de la página (diagnóstico, demos, lotes EUDR, casos, mapa con línea de tiempo).
- `img/compartir.jpg`: imagen que aparece al compartir el enlace por WhatsApp.
- `build.py`: lee el catálogo y el mapa, y escribe `index.html`. Solo publica filas con «Publicar» = Sí.
- `datos/catalogo/`: copia del catálogo en CSV.
- `datos/geo/`: límites del INEI para el mapa.
- `.github/workflows/actualizar.yml`: actualiza la página cada día y con el botón «Run workflow».

Para que la actualización automática funcione, la hoja debe estar compartida como «Cualquier persona con el enlace puede ver».
