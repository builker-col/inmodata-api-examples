# ¿Cuánto menos se pide por un apartamento usado?

Comparación de apartamentos en venta del mismo barrio, estrato y tamaño similar según su antigüedad, con la [API de InmoData](https://docs.inmodata.builker.com).

**Publicación:** [Apartamento nuevo vs. antiguo: por qué uno de más de 30 años cuesta hasta 34 % menos en el mismo barrio](https://inmodata.builker.com/blog/apartamento-nuevo-vs-antiguo-precio-bogota)

**Notebook:** [antiguedad_precio_vivienda.ipynb](antiguedad_precio_vivienda.ipynb) · [Abrir en Colab](https://colab.research.google.com/github/builker-col/inmodata-api-examples/blob/main/antiguedad-vivienda/antiguedad_precio_vivienda.ipynb)

El notebook explica el estudio paso a paso: descarga, depuración, por qué los promedios engañan, grupos comparables, intervalos de confianza, pruebas de robustez y un mapa. Si es tu primera vez con la API, empieza por [primeros pasos](../primeros-pasos/).

## Resultados

Avisos vigentes al 11 de diciembre de 2026. Diferencia frente a edificios de 0 a 8 años en Bogotá:

| Antigüedad | Precio pedido por m² | Cuota de administración |
|---|---|---|
| 9 a 15 años | -9 % | +4 % |
| 16 a 30 años | -25 % | -3 % |
| Más de 30 años | -34 % (IC 95 %: -38 a -31) | -6 % |

Controlando además parqueaderos, baños y habitaciones, la diferencia para más de 30 años es de -27 %.

![Promedios frente a comparación justa](figures/02_promedios_vs_comparacion.png)

![Mapas de antigüedad y precio](figures/01_mapas_antiguedad_y_precio.png)

![Distribución por grupo comparable](figures/03_distribucion_por_grupo.png)

![Precio y administración](figures/04_precio_y_administracion.png)

![Mapa por localidad](figures/05_mapa_por_localidad.png)

![Comparación entre ciudades](figures/06_ciudades.png)

## Contenido

| Ruta | Qué es |
|---|---|
| `antiguedad_precio_vivienda.ipynb` | El estudio, con sus salidas |
| `scripts/figuras.py` | Genera la portada, los mapas y las gráficas de publicación |
| `figures/` | Las imágenes que produce el script |
| `results/` | Tablas agregadas por ciudad, estrato, localidad y prueba de sensibilidad |
| `data/` | Copia local de los avisos (la crea el notebook; git la ignora) |

## Reproducirlo

Necesitas una [API key](https://inmodata.builker.com/home/developer/keys). La primera ejecución tarda unos tres minutos; las siguientes usan la copia en `data/` (pon `REFRESH = True` para descargar de nuevo).

**En local** (Python 3.10 o posterior), desde esta carpeta:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # y escribe tu API key
jupyter lab antiguedad_precio_vivienda.ipynb
```

**En Google Colab o Kaggle:** importa el notebook y crea el secreto `INMODATA_API_KEY`. En Kaggle, activa además *Internet*.

**Figuras de publicación** (después de ejecutar el notebook):

```bash
pip install -r scripts/requirements.txt
python scripts/figuras.py
```

## Límites

- Son precios pedidos, no de cierre.
- Compara edificios distintos en un mismo momento: no es una tasa de depreciación.
- No se sabe si un apartamento antiguo fue remodelado.
- La antigüedad la declara el anunciante, por rangos.

Los resultados cambian con cada actualización de los datos.
