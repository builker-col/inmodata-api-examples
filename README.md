# Ejemplos de la API de InmoData

Notebooks para aprender a usar la [API de InmoData](https://docs.inmodata.builker.com) y replicar estudios del mercado inmobiliario.

## Ruta de aprendizaje

| Paso | Qué aprendes | Abrir |
|---|---|---|
| 1. [Primeros pasos](primeros-pasos/) | Autenticación, filtros, errores, límites, paginación, polígonos y contexto urbano | [![Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/builker-col/inmodata-api-examples/blob/main/primeros-pasos/primeros_pasos.ipynb) |
| 2. [¿Cuánto menos se pide por un apartamento usado?](antiguedad-vivienda/) | Un estudio completo: descarga, depuración, grupos comparables, incertidumbre y mapas ([publicación](https://inmodata.builker.com/blog/apartamento-nuevo-vs-antiguo-precio-bogota)) | [![Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/builker-col/inmodata-api-examples/blob/main/antiguedad-vivienda/antiguedad_precio_vivienda.ipynb) |

Cada carpeta es independiente, con su propio README y dependencias. Los notebooks se guardan ejecutados: puedes leerlos en GitHub sin instalar nada.

## Inicio rápido

Necesitas Python 3.10 o posterior y una [API key](https://inmodata.builker.com/home/developer/keys) ([planes](https://inmodata.builker.com/pricing)).

```bash
git clone https://github.com/builker-col/inmodata-api-examples.git
cd inmodata-api-examples/primeros-pasos
python -m venv .venv
source .venv/bin/activate        # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # y escribe tu API key
jupyter lab primeros_pasos.ipynb
```

En Google Colab, crea el secreto `INMODATA_API_KEY` antes de ejecutar.

## Endpoints que se usan

| Endpoint | Para qué |
|---|---|
| `GET /v1/markets/coverage` | Ciudades disponibles (no pide clave) |
| `GET /v1/listings` | Avisos de venta y arriendo, con filtros |
| `POST /v1/listings/search` | Avisos dentro de un polígono |
| `GET /v1/geo/zones/search` | Límites de ciudades, localidades y barrios |
| `POST /v1/geo/enrich` | Contexto urbano de unas coordenadas |
| `GET /v1/geo/nearby` y `/v1/geo/features` | Transporte, parques y otras capas en GeoJSON |

## Cuida tu clave y los datos

- La clave va en `.env` o en los secretos de tu entorno, nunca en el código.
- No subas descargas de avisos individuales: las carpetas `data/` están ignoradas por git.
