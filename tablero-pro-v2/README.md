# Tablero Pro v2: Observatorio de sostenibilidad urbana

Segunda versión del tablero 3D, separada de la versión original (`../app-globo/`), que queda intacta.

## Cómo abrirlo

Abre `globo_insostenibilidad_urbana.html` directamente en el navegador. Es autocontenido y las capas en vivo funcionan aquí.

## Novedades frente a la versión original

- **Comparar**: 2 o 3 países, o 2 o 3 ciudades del mundo, lado a lado (radar, barras, evolución y tabla).
- **Compartir**: enlace directo a cada ficha (`#globo/pais/COL`, `#globo/ciudad/<id>`), imagen PNG y PDF.
- **Series históricas reales** (`historico.json`):
  - Países: GEI por habitante, % de electricidad con carbón y % de renovables, 2000–2025 (Our World in Data). Los GEI incluyen el cambio de uso del suelo.
  - Ciudades: emisiones 1975–2022 (EDGAR), verdor NDVI 1985–2025 y días de calor extremo 1970–2020 (GHS-UCDB R2024A).
- **Tema claro/oscuro** y pestaña **Resumen** con 10 cifras clave.
- **Alertas de aire en vivo** cuando el AQI de una ciudad supera 151, 201 o 301.

## Límites

- No hay serie anual de PM2.5 medido para todas las ciudades.
- Las series de ciudad son emisiones totales, no por habitante (no hay población histórica en las fuentes).

## Carpetas

- `index.html`, `data.json`, `countries.geojson`, `ciudades_mundo.json`, `historico.json`: app y datos por separado.
- `pipeline/`: scripts de datos (incluye `build_historico.py`), `standalone.py` y la auditoría `audit.py` (66 pruebas con Playwright).
