"""Genera las figuras de publicación (portada, mapas y gráficas 16:9) en figures/.

Antes hay que ejecutar el notebook, que deja los datos en data/ y results/.

    pip install -r scripts/requirements.txt
    python scripts/figuras.py
"""
import math
import os
import time
from pathlib import Path

import h3
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
from matplotlib.collections import PolyCollection
from matplotlib.colors import LinearSegmentedColormap

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR, RESULTS_DIR, FIGURES_DIR = ROOT / "data", ROOT / "results", ROOT / "figures"
FIGURES_DIR.mkdir(exist_ok=True)

BASE_URL = "https://api.inmodata.builker.com"
CITIES = {"bogota": "Bogotá", "medellin": "Medellín", "cali": "Cali", "barranquilla": "Barranquilla"}
BANDS = ["0-8 años", "9-15 años", "16-30 años", "Más de 30 años"]
BASE_BAND = BANDS[0]

# Figuras 16:9 en tema oscuro (1600 x 900 px)
BG, INK, MUTED, LINE = "#0a0a0a", "#ededed", "#9c9c9c", "#2a2a2a"
BLUE, ORANGE, AQUA, YELLOW = "#3987e5", "#d95926", "#199e70", "#c98500"
RAMP = ["#10233d", "#17406e", "#1f5fa8", "#3987e5", "#7fb5f2", "#cce3fd"]   # secuencial, un solo tono
plt.rcParams.update({
    "figure.figsize": (12.8, 7.2), "figure.dpi": 125, "savefig.dpi": 125,
    "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG,
    "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "font.size": 15, "axes.edgecolor": LINE, "axes.spines.top": False, "axes.spines.right": False,
    "axes.spines.left": False, "axes.grid": True, "axes.grid.axis": "y", "grid.color": LINE,
    "xtick.major.size": 0, "ytick.major.size": 0, "legend.frameon": False,
})


def title(fig, text: str, subtitle: str = ""):
    fig.text(0.05, 0.93, text, fontsize=25, fontweight="bold", color=INK)
    fig.text(0.05, 0.875, subtitle, fontsize=15, color=MUTED)


def save(fig, name: str) -> None:
    fig.savefig(FIGURES_DIR / f"{name}.png")
    plt.close(fig)
    print(f"figures/{name}.png")


def get_api_key() -> str:
    """Lee la API key del entorno o de .env. Nunca la imprime."""
    key = os.getenv("INMODATA_API_KEY", "")
    env_file = ROOT / ".env"
    if not key and env_file.exists():
        for line in env_file.read_text().splitlines():
            if line.startswith("INMODATA_API_KEY="):
                key = line.split("=", 1)[1].strip().strip("\"'")
    if not key.strip():
        raise RuntimeError("Define INMODATA_API_KEY antes de ejecutar el script.")
    return key.strip()


session = requests.Session()
session.headers["X-Api-Key"] = get_api_key()


def api(method: str, path: str, **kwargs) -> dict:
    """Petición con reintentos, respetando el límite de peticiones por minuto."""
    for attempt in range(5):
        response = session.request(method, BASE_URL + path, timeout=60, **kwargs)
        if response.status_code == 429 or response.status_code >= 500:
            reset = int(response.headers.get("X-RateLimit-Reset", 0))
            time.sleep(max(reset - time.time(), 2 ** attempt))
            continue
        if not response.ok:
            raise RuntimeError(f"HTTP {response.status_code} en {path}: {response.text[:300]}")
        if response.headers.get("X-RateLimit-Remaining") == "0":
            time.sleep(max(int(response.headers["X-RateLimit-Reset"]) - time.time(), 1))
        return response.json()
    raise RuntimeError(f"Reintentos agotados en {path}")


def count(value: float) -> str:
    return f"{value:,.0f}".replace(",", ".")


def pct(value: float, digits: int = 0, sign: bool = True) -> str:
    return "-" if pd.isna(value) else f"{value:{'+' if sign and round(value, digits) else ''}.{digits}f} %".replace(".", ",")


def cop(value: float) -> str:
    return "$" + count(value)


# --- Datos que dejó el notebook ---
if not (DATA_DIR / "apartamentos.csv.gz").exists():
    raise SystemExit("Faltan los datos: ejecuta primero el notebook.")
df = pd.read_csv(DATA_DIR / "apartamentos.csv.gz")
df["locality_name"] = df.locality_name.fillna("")
pairs = pd.read_csv(DATA_DIR / "grupos.csv")
by_city = pd.read_csv(RESULTS_DIR / "ciudades.csv")
localities = pd.read_csv(DATA_DIR / "localidades_15.csv", index_col="locality_name")

# --- Geometrías de la API y mapas ---
def locality_shape(name: str) -> list:
    """Anillos exteriores del polígono oficial de una localidad de Bogotá."""
    items = api("GET", "/v1/geo/zones/search", params={
        "q": name, "kinds": "locality", "include_geom": "true", "limit": 5})["items"]
    for item in items:
        if item["city_slug"] == "bogota":
            geometry = item["geometry"]
            polygons = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
            return [np.array(polygon[0]) for polygon in polygons]
    return []


def layer_rings(system: str) -> list:
    rings, offset = [], 0
    while True:
        page = api("GET", "/v1/geo/features", params={
            "city": "bogota", "system": system, "limit": 2500, "offset": offset})
        for item in page["features"]:
            geometry = item["geometry"]
            polygons = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
            rings += [np.array(polygon[0]) for polygon in polygons]
        offset += 2500
        if page["count"] < 2500:
            return rings


bog = df[(df.city == "bogota") & df.latitude.notna()].copy()
bog = bog[bog.latitude.between(4.45, 4.85) & bog.longitude.between(-74.25, -73.98)]
shapes = {name: locality_shape(name.title()) for name in sorted(set(bog.locality_name)) if name}
parks, water = layer_rings("idrd_parks"), layer_rings("cuerpo_agua")
XLIM, YLIM = (-74.215, -73.985), (4.545, 4.835)   # zona urbana con oferta
ACCENTS = {"USAQUEN": "Usaquén", "FONTIBON": "Fontibón", "ENGATIVA": "Engativá", "SAN CRISTOBAL": "San Cristóbal"}


def pretty(name: str) -> str:
    return ACCENTS.get(name.upper(), name.title())
print(f"Localidades con polígono: {sum(bool(v) for v in shapes.values())} | parques: {count(len(parks))} | agua: {count(len(water))}")


def base_map(ax):
    ax.add_collection(PolyCollection(parks, facecolor="#10261b", edgecolor="none", zorder=1))
    ax.add_collection(PolyCollection(water, facecolor="#10202f", edgecolor="none", zorder=1))
    for rings in shapes.values():
        for ring in rings:
            ax.plot(ring[:, 0], ring[:, 1], color="#4a4a4a", linewidth=0.7, zorder=3)
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    ax.set_aspect(1 / math.cos(math.radians(4.65)))
    ax.set_axis_off()


# Cinco clases por cuantiles: cada color cubre la quinta parte de las celdas
PRICE_COLORS = ["#1f8fa8", "#7cc5d3", "#d4d4d8", "#eb8fb0", "#d6336c"]   # divergente: teal barato, rosa caro
AGE_COLORS = ["#4a2c17", "#8a4a12", "#c96f10", "#f2a33c", "#ffe0a3"]     # secuencial: más claro = más antiguo
H3_RESOLUTION, MIN_PER_CELL = 8, 8
bog["cell"] = [h3.latlng_to_cell(lat, lon, H3_RESOLUTION) for lat, lon in zip(bog.latitude, bog.longitude)]


def hex_map(ax, column: str, reduce: str, colors: list) -> np.ndarray:
    """Pinta celdas H3 por quintiles y devuelve los límites de las clases."""
    cells = bog.groupby("cell")[column].agg([reduce, "size"])
    cells = cells[cells["size"] >= MIN_PER_CELL]
    edges = np.quantile(cells[reduce], np.linspace(0, 1, len(colors) + 1))
    classes = np.clip(np.searchsorted(edges[1:-1], cells[reduce], side="right"), 0, len(colors) - 1)
    hexagons = [[(lon, lat) for lat, lon in h3.cell_to_boundary(cell)] for cell in cells.index]
    base_map(ax)
    ax.add_collection(PolyCollection(hexagons, facecolor=[colors[i] for i in classes],
                                     edgecolor=BG, linewidth=0.6, zorder=2))
    return edges


def class_legend(fig, left: float, width: float, colors: list, edges: np.ndarray, fmt) -> None:
    step = width / len(colors)
    for i, color in enumerate(colors):
        fig.add_artist(plt.Rectangle((left + i * step, 0.075), step - 0.003, 0.022, color=color,
                                     transform=fig.transFigure))
    for i, edge in enumerate(edges):
        fig.text(left + i * step, 0.035, fmt(edge), ha="center", fontsize=12.5, color=MUTED)


fig = plt.figure()
title(fig, "Lo antiguo y lo caro no están repartidos igual", "Apartamentos en venta en Bogotá, por zonas")
bog["old_share"] = (bog.antiquity_years > 15).astype(float) * 100
bog["price_millions"] = bog.price_m2 / 1e6
for left, column, reduce, colors, label, fmt in (
        (0.02, "old_share", "mean", AGE_COLORS, "Avisos en edificios de más de 15 años", lambda v: f"{v:.0f} %"),
        (0.51, "price_millions", "median", PRICE_COLORS, "Precio pedido por m² (COP millones)",
         lambda v: f"{v:.1f}".replace(".", ","))):
    ax = fig.add_axes([left, 0.14, 0.47, 0.66])
    edges = hex_map(ax, column, reduce, colors)
    fig.text(left + 0.235, 0.815, label, ha="center", fontsize=15)
    class_legend(fig, left + 0.09, 0.29, colors, edges, fmt)
save(fig, "01_mapas_antiguedad_y_precio")


# --- Gráficas ---
bogota = by_city[by_city.city == "bogota"]
naive = df[df.city == "bogota"].groupby("band").price_m2.median()
naive_gap = [(naive[b] / naive[BASE_BAND] - 1) * 100 for b in BANDS[1:]]
x = np.arange(3)
fig = plt.figure()
title(fig, "El promedio general esconde parte de la diferencia", "Bogotá: diferencia en el precio pedido por m² frente a edificios de 0 a 8 años")
ax = fig.add_axes([0.08, 0.11, 0.88, 0.67])
for offset, values, color, label in ((-0.2, naive_gap, "#565656", "Todos contra todos"),
                                     (0.2, bogota.precio_m2_pct.tolist(), BLUE, "Mismo barrio, estrato y tamaño")):
    bars = ax.bar(x + offset, values, width=0.38, color=color, label=label)
    ax.bar_label(bars, labels=[pct(v) for v in values], padding=4, fontsize=19, fontweight="bold")
ax.axhline(0, color=MUTED, linewidth=1)
ax.set_xticks(x, ["9 a 15 años", "16 a 30 años", "Más de 30 años"], fontsize=17)
ax.set_yticks([])
ax.grid(False)
ax.spines["bottom"].set_visible(False)
ax.set_ylim(min(naive_gap + bogota.precio_m2_pct.tolist()) * 1.25, 3)
ax.legend(loc="lower left", fontsize=15)
save(fig, "02_promedios_vs_comparacion")


oldest_gaps = pairs[(pairs.city == "bogota") & (pairs.band == BANDS[-1])].price_gap
negative = int((oldest_gaps < 0).sum())
fig = plt.figure()
title(fig, f"En {negative} de {len(oldest_gaps)} grupos, lo antiguo se pide más barato",
      "Bogotá, más de 30 años frente a 0 a 8 años. Cada unidad es un grupo de barrio, estrato y tamaño")
ax = fig.add_axes([0.08, 0.13, 0.88, 0.65])
edges = np.arange(-70, 25, 5)
heights, _, patches = ax.hist(oldest_gaps.clip(-70, 19.9), bins=edges, rwidth=0.9, color=BLUE)
for patch, left_edge in zip(patches, edges):
    if left_edge >= 0:
        patch.set_facecolor(ORANGE)
ax.axvline(oldest_gaps.median(), color=INK, linewidth=2, linestyle="--")
ax.text(oldest_gaps.median() - 1.5, heights.max() * 0.97, f"Mediana {pct(oldest_gaps.median())}", ha="right", fontsize=17)
ax.axvline(0, color=MUTED, linewidth=1)
ax.set_xticks(range(-70, 30, 10), [pct(v) for v in range(-70, 30, 10)])
ax.set_ylabel("Grupos")
save(fig, "03_distribucion_por_grupo")


fig = plt.figure()
title(fig, "El precio baja mucho; la administración, poco", "Bogotá, frente a apartamentos comparables de 0 a 8 años")
ax = fig.add_axes([0.08, 0.11, 0.88, 0.67])
for offset, column, color, label in ((-0.2, "precio_m2_pct", BLUE, "Precio por m²"),
                                     (0.2, "administracion_pct", ORANGE, "Cuota de administración")):
    bars = ax.bar(x + offset, bogota[column], width=0.38, color=color, label=label)
    ax.bar_label(bars, labels=[pct(v) for v in bogota[column]], padding=4, fontsize=19, fontweight="bold")
ax.axhline(0, color=MUTED, linewidth=1)
ax.set_xticks(x, ["9 a 15 años", "16 a 30 años", "Más de 30 años"], fontsize=17)
ax.set_yticks([])
ax.grid(False)
ax.spines["bottom"].set_visible(False)
ax.set_ylim(bogota.precio_m2_pct.min() * 1.3, 12)
ax.legend(loc="lower left", fontsize=15)
save(fig, "04_precio_y_administracion")


colormap = LinearSegmentedColormap.from_list("b", RAMP[1:5])
low, high = -localities["median"].max(), -localities["median"].min()
fig = plt.figure()
title(fig, "Cuánto menos se pide por un edificio de más de 15 años",
      "Por localidad, frente a apartamentos comparables de 0 a 8 años")
ax = fig.add_axes([0.03, 0.04, 0.52, 0.79])
base_map(ax)
for name, row in localities.iterrows():
    strength = (-row["median"] - low) / max(high - low, 1e-9)
    ax.add_collection(PolyCollection(shapes[name], facecolor=colormap(strength), edgecolor=BG,
                                     linewidth=1.5, alpha=0.92, zorder=2))
for number, (name, row) in enumerate(localities.iterrows()):
    ring = max(shapes[name], key=len)
    inside = bog[bog.locality_name == name]
    ax.text(inside.longitude.median(), inside.latitude.median(), str(number + 1), ha="center", va="center",
            fontsize=15, fontweight="bold", color=BG, zorder=5,
            bbox={"boxstyle": "circle", "facecolor": INK, "edgecolor": "none"})
    y = 0.70 - number * 0.095
    fig.text(0.60, y, f"{number + 1}", fontsize=17, color=MUTED)
    fig.text(0.635, y, pretty(name), fontsize=21)
    fig.text(0.94, y, pct(row["median"]), fontsize=23, fontweight="bold", ha="right", color=INK)
fig.text(0.60, 0.70 - len(localities) * 0.095 - 0.03, "Las localidades sin color no tienen\nsuficientes grupos comparables.",
         fontsize=14, color=MUTED, va="top")
save(fig, "05_mapa_por_localidad")


fig = plt.figure()
title(fig, "El patrón se repite en otras ciudades, con distinta fuerza",
      "Precio pedido por m² frente a apartamentos comparables de 0 a 8 años, con intervalo del 95 %")
ax = fig.add_axes([0.09, 0.19, 0.87, 0.61])
for i, (city, color) in enumerate(zip(CITIES, (BLUE, ORANGE, AQUA, YELLOW))):
    part = by_city[by_city.city == city]
    position = np.array([BANDS.index(b) for b in part.band]) - 1 + (i - 1.5) * 0.17
    ax.errorbar(position, part.precio_m2_pct,
                yerr=[part.precio_m2_pct - part.ic_bajo, part.ic_alto - part.precio_m2_pct],
                fmt="o", markersize=11, capsize=0, elinewidth=3, color=color, label=CITIES[city])
    for where, value in zip(position, part.precio_m2_pct):
        ax.text(where + 0.03, value, pct(value), fontsize=13, va="center")
ax.axhline(0, color=MUTED, linewidth=1)
ax.set_xticks(range(3), ["9 a 15 años", "16 a 30 años", "Más de 30 años"], fontsize=17)
ax.set_xlim(-0.5, 2.55)
ax.yaxis.set_major_formatter(lambda v, _: pct(v))
ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.09), fontsize=15)
save(fig, "06_ciudades")


fig = plt.figure()
ax = fig.add_axes([0.54, 0.09, 0.42, 0.87])
hex_map(ax, "price_millions", "median", PRICE_COLORS)
fig.text(0.07, 0.72, "APARTAMENTOS USADOS EN BOGOTÁ", fontsize=16, color=MUTED, fontweight="bold")
fig.text(0.07, 0.42, pct(bogota.precio_m2_pct.iloc[-1]), fontsize=130, fontweight="bold", color=INK)
fig.text(0.07, 0.31, "por metro cuadrado en edificios\nde más de 30 años", fontsize=26, color=INK, va="top", linespacing=1.4)
fig.text(0.07, 0.12, "Mismo barrio, estrato y tamaño", fontsize=17, color=BLUE)
fig.text(0.73, 0.04, "Precio pedido por m²: teal más barato, rosa más caro", fontsize=12, color=MUTED, ha="center")
save(fig, "00_portada")
