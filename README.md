# Proyecto Sostenible

Tablero 3D de insostenibilidad urbana: un globo interactivo que clasifica ciudades y países según indicadores de contaminación y sostenibilidad.

## Contenido

- `app-globo/globo_insostenibilidad_urbana.html`: versión autocontenida (ábrela directamente en el navegador; las capas en vivo funcionan aquí).
- `app-globo/index.html`, `data.json`, `countries.geojson`, `ciudades_mundo.json`: app y datos por separado.
- `app-globo/pipeline/`: scripts de datos (`build.py`, `match.py`, `world.py`, `build_world_cities.py`, `standalone.py`), auditorías (`audit.py`, `auditoria_playwright.py`) y fuentes crudas (`datos_mundo/`, `fuentes_ciudades/`, `epi.txt`, `iqair.csv`, `wb_*.txt`).
- `prompts/prompt_madre_tablero_3D_sostenibilidad.txt`: prompt madre original del proyecto.

## Fuentes principales

IQAir (PM2.5 2025), OWID, Banco Mundial (OMS/ODS), Yale EPI 2024, GHS-UCDB R2024A y EDGAR (emisiones urbanas). Capa en vivo: Open-Meteo/CAMS, Bluesky y Mastodon.

## Seguridad

- El tablero no usa ninguna clave ni token: todas las fuentes en vivo (Open-Meteo, Bluesky y Mastodon) son públicas y sin autenticación. Si algún día se agrega una fuente con clave (por ejemplo OpenAQ), debe ir en un archivo `.env` o en una variable de entorno, que `.gitignore` ya excluye, y nunca dentro del HTML: todo lo que va en el HTML es visible para cualquiera.
- El texto que llega de redes sociales se inserta siempre como texto escapado, nunca como HTML. El HTML de Mastodon se convierte en texto con `DOMParser`, que no ejecuta código.
- La página declara una política de seguridad de contenido (CSP) que solo permite conectarse a las fuentes de datos del tablero.
