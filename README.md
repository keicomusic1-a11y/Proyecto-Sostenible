# Proyecto Sostenible

Tablero 3D de insostenibilidad urbana: un globo interactivo que clasifica ciudades y países según indicadores de contaminación y sostenibilidad.

## Contenido

- `app-globo/globo_insostenibilidad_urbana.html`: versión autocontenida (ábrela directamente en el navegador; las capas en vivo funcionan aquí).
- `app-globo/index.html`, `data.json`, `countries.geojson`, `ciudades_mundo.json`: app y datos por separado.
- `app-globo/pipeline/`: scripts de datos (`build.py`, `match.py`, `world.py`, `build_world_cities.py`, `standalone.py`), auditorías (`audit.py`, `auditoria_playwright.py`) y fuentes crudas (`datos_mundo/`, `fuentes_ciudades/`, `epi.txt`, `iqair.csv`, `wb_*.txt`).
- `prompts/prompt_madre_tablero_3D_sostenibilidad.txt`: prompt madre original del proyecto.

## Fuentes principales

IQAir (PM2.5 2025), OWID, Banco Mundial (OMS/ODS), Yale EPI 2024, GHS-UCDB R2024A y EDGAR (emisiones urbanas). Capa en vivo: Open-Meteo/CAMS, Bluesky y Mastodon.
