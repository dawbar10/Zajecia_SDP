import os
import geopandas as gpd
import matplotlib.pyplot as plt
from shapely.geometry import Point, LineString, Polygon, MultiPoint, MultiPolygon

# 1. Jak tworzyć własne dane punktowe, liniowe i poligony?
p1 = Point(10, 10)
p2 = Point(20, 20)
p3 = Point(40, 10)
p4 = Point(30, 0)

line = LineString([p1, p2, p3, p4])
polygon = Polygon([p1, p2, p3, p4])  # Dlaczego ten print zwraca poligon?
## Shapely automatycznie zamyka pierścień geometrii Polygon, łącząc ostatni punkt z pierwszym (p4 -> p1).

# 2. Jak tworzyć poligony z dziurami?
outer = [(10, 10), (50, 10), (50, 50), (10, 50)]
hole1 = [(15, 25), (25, 15), (25, 25), (15, 30)]
hole2 = [(15, 35), (45, 25), (35, 45)]
polygon_with_holes = Polygon(outer, holes=[hole1, hole2])

# 3. Jak rozbijać obiekt na nowe, mniejsze elementy?
## Funkcja explode() rozbija geometrie wieloczęściowe (np. MultiPolygon) na pojedyncze rekordy w tabeli.
## Funkcja dissolve() agreguje obiekty i łączy ich geometrie (np. według określonego atrybutu).

# Jaka jest największa wada liczenia powierzchni (area) na surowych danych WGS84?
## W układzie EPSG:4326 współrzędne są kątowe (stopnie), więc obliczona powierzchnia jest w stopniach kwadratowych, a nie w metrach kwadratowych.

# 4. Jak wykorzystywać operacje na warstwach by tworzyć nowe geometrie?
# Jak interpretować drugi parametr w buffer(10, 3)?
## Parametr 'quad_segs' (lub resolution) określa liczbę odcinków aproksymujących ćwiartkę okręgu bufora.

# Czemu buffer był wywoływany z nawiasami, a convex_hull bez?
## buffer() jest metodą wymagającą argumentów (promień bufora), natomiast convex_hull i centroid są właściwościami (property) zwracającymi geometrię bez dodatkowych parametrów.

# Czym różni się convex_hull od zwykłego Polygon ze zbioru punktów?
## Polygon łączy punkty w zadanej kolejności (ryzyko samoprzecięć), natomiast convex_hull znajduje najmniejszy wypukły wielokąt obejmujący wszystkie punkty.

# Co oznacza wartość parametru w simplify(tolerance)?
## Wartość parametru to tolerancja odległości (w jednostkach układu) dla algorytmu Douglasa-Peuckera; im większa, tym silniejsze uproszczenie kształtu.

# Przygotowanie danych demonstracyjnych wysp
islands_demo = gpd.GeoDataFrame({
    "nazwa": ["Honshu", "Hokkaido", "Kyushu", "Shikoku", "Okinawa", "Wolin", "Uznam", "Gotlandia"],
    "kraj": ["Japan", "Japan", "Japan", "Japan", "Japan", "Poland", "Poland", "Sweden"],
    "ocean": ["Pacific", "Pacific", "Pacific", "Pacific", "Pacific", "Baltic", "Baltic", "Baltic"],
    "geometry": [
        Polygon([(135, 34), (140, 35), (141, 40), (139, 37), (136, 35)]),
        Polygon([(140, 42), (145, 43), (144, 45), (141, 45)]),
        Polygon([(130, 31), (132, 31), (132, 33), (130, 33)]),
        Polygon([(133, 33), (134, 33), (134, 34), (133, 34)]),
        Polygon([(127.5, 26.2), (128.2, 26.8), (128.0, 26.9)]),
        Polygon([(14.4, 53.8), (14.7, 53.8), (14.7, 54.0), (14.4, 54.0)]),
        Polygon([(14.1, 53.8), (14.4, 53.8), (14.4, 54.0), (14.1, 54.0)]),
        Polygon([(18.1, 57.0), (19.0, 57.0), (19.0, 58.0), (18.1, 58.0)])
    ]
}, crs="EPSG:4326")

# %% Zadanie 5a
# Stwórz warstwę liniową, która po wyświetleniu będzie zawierała pierwsze 3 drukowane litery Twojego imienia (D, A, W)
# i pierwsze 3 drukowane litery Twojego nazwiska (np. N, A, Z).
# Każda literka powinna być osobnym rekordem w GeoDataFrame. Wyeksportuj te dane do pliku GeoJSON.

letters_geoms = {
    # Litera D:
    "D": MultiLineString([
        LineString([(0, 0), (0, 10)]),
        LineString([(0, 10), (4, 8), (4, 2), (0, 0)])
    ]),
    # Litera A:
    "A": MultiLineString([
        LineString([(6, 0), (9, 10), (12, 0)]),
        LineString([(7.5, 4), (10.5, 4)])
    ]),
    # Litera W:
    "W": LineString([(14, 10), (15.5, 0), (17, 6), (18.5, 0), (20, 10)]),
    # Litera N:
    "N": LineString([(23, 0), (23, 10), (28, 0), (28, 10)]),
    # Litera O:
    "O": LineString([(31, 0), (35, 0), (35, 10), (31, 10), (31, 0)]),
    # Litera W_2:
    "W2": LineString([(38, 10), (39.5, 0), (41, 6), (42.5, 0), (44, 10)])
}

letters_gdf = gpd.GeoDataFrame({
    "znak": list(letters_geoms.keys()),
    "geometry": list(letters_geoms.values())
}, crs="EPSG:2180")

os.makedirs("temp", exist_ok=True)
letters_output_path = os.path.join("temp", "inicjaly_linie.geojson")
letters_gdf.to_file(letters_output_path, driver="GeoJSON")

print("--- Zadanie 5a ---")
print(f"Wygenerowano warstwę liter i zapisano do: {letters_output_path}")
print(letters_gdf[["znak", "geometry"]])

# %% Zadanie 5b
# Z danych o wyspach stwórz słownik, gdzie kluczem będą nazwy krajów a wartością lista geometrii wysp do nich przypisanych.
# Następnie stwórz ranking top 10 krajów które mają największą sumaryczną powierzchnię wysp w m2.

islands_dict = {}
for country, group in islands_demo.groupby("kraj"):
    islands_dict[country] = list(group.geometry)

# Obliczenie powierzchni w układzie metrycznym (dla dokładności):
islands_metric = islands_demo.to_crs("EPSG:3857")
islands_metric["area_m2"] = islands_metric.geometry.area

country_area_ranking = (
    islands_metric.groupby("kraj")["area_m2"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

print("--- Zadanie 5b ---")
print("Słownik - liczba wysp na kraj:", {k: len(v) for k, v in islands_dict.items()})
print("\nRanking Top 10 powierzchni wysp:")
for pos, (c_name, area) in enumerate(country_area_ranking.items(), 1):
    print(f"{pos}. {c_name}: {area:,.2f} m² ({area / 1e6:,.2f} km²)")

# %% Zadanie 5c
# Z danych o wyspach stwórz nowy GeoDataFrame zawierający tylko wyspy należące do Japonii.
# Przeprowadź dla nich 3 wizualizacje różniące się poziomem uproszczenia geometrii.
# Dla każdego poziomu wypisz: ilość krawędzi (linii) oraz ilość wierzchołków (punktów) z których się składa.

japan_islands = islands_demo[islands_demo["kraj"] == "Japan"].copy().to_crs("EPSG:3857")

tolerances = [10000, 50000, 100000]

def count_geometry_stats(gdf):
    total_vertices = 0
    total_edges = 0
    for geom in gdf.geometry:
        if geom is None:
            continue
        polys = geom.geoms if geom.geom_type == "MultiPolygon" else [geom]
        for p in polys:
            ext_coords = len(p.exterior.coords)
            total_vertices += ext_coords
            total_edges += (ext_coords - 1)
            for interior in p.interiors:
                int_coords = len(interior.coords)
                total_vertices += int_coords
                total_edges += (int_coords - 1)
    return total_edges, total_vertices

print("--- Zadanie 5c ---")
orig_edges, orig_verts = count_geometry_stats(japan_islands)
print(f"Oryginał: Krawędzie = {orig_edges}, Wierzchołki = {orig_verts}")

for tol in tolerances:
    simplified = japan_islands.copy()
    simplified["geometry"] = japan_islands.geometry.simplify(tol)
    edges, verts = count_geometry_stats(simplified)
    print(f"Tolerancja {tol} m: Krawędzie = {edges}, Wierzchołki = {verts}")
