import os
import matplotlib.pyplot as plt
import geopandas as gpd
import pandas as pd
from shapely.geometry import Point, MultiLineString, LineString, Polygon, MultiPolygon

# 1. Jak wczytywać dane w Geopandas?
path_to_files = "../dane/wulkany/"

# SHP:
# shp_v = gpd.read_file(path_to_files + "wulkany.shp")
# print(shp_v.head())

# GEOJSON:
# geojson_v = gpd.read_file(path_to_files + "wulkany.geojson")
# print(geojson_v.head())

# GPKG:
# gpkg_v = gpd.read_file(path_to_files + "wulkany.gpkg")
# print(gpkg_v.head())

# CSV:
# csv_v_raw = pd.read_csv(path_to_files + "wulkany.csv")
# csv_v = gpd.GeoDataFrame(
#     csv_v_raw,
#     geometry=gpd.points_from_xy(csv_v_raw["x"], csv_v_raw["y"]),
#     crs="EPSG:4326"
# )
# Skąd wynika większe skomplikowanie przy CSV?
## Zwykły plik CSV jest formatem tabelarycznym, który nie posiada natywnego zapisu geometrii ani nagłówka CRS.
## Aby utworzyć GeoDataFrame, musimy jawnie zdefiniować kolumny współrzędnych za pomocą gpd.points_from_xy oraz wskazać właściwy układ współrzędnych (CRS).

# 2. Jak wyświetlać wczytane dane?
# geojson_v.plot(marker="^", color="red", markersize=20)
# plt.show()

# 3. Jak odczytywać różne typy geometrii danych?
# print(vulcans.geom_type.unique()) # Co oznaczają MultiPoint / MultiLineString / MultiPolygon?
## Typy z prefiksem 'Multi' to geometrie złożone (kolekcje pojedynczych elementów tego samego typu), reprezentujące jeden rekord atrybutowy (np. archipelag wysp jako jeden MultiPolygon).

# 4. Jak filtrować dane?
# Standaryzacja kolumn tekstowych (usunięcie jednostek 'km', białych znaków, konwersja do float):
# rivers["długość_stand"] = (
#     rivers["długość"].astype(str)
#     .str.replace("km", "", regex=False)
#     .str.replace(r"\s+", "", regex=True)
#     .astype(float)
# )

# Przygotowanie danych demonstracyjnych (w razie braku lokalnych plików kursu)
if not os.path.exists("../dane/wulkany/"):
    vulcans = gpd.GeoDataFrame({
        "nazwa": ["Etna", "Erebus", "Helens", "Rainier", "Kilauea", "Yellowstone", "Vesuvius"],
        "kraj": ["Italy", "Antarctica", "United States", "United States", "United States", "United States", "Italy"],
        "typ": ["Stratovolcano", "Stratovolcano", "Stratovolcano", "Stratovolcano", "Shield Volcano", "Caldera", "Stratovolcano"],
        "geometry": [Point(15, 37), Point(167, -77), Point(-122, 46), Point(-121, 46), Point(-155, 19), Point(-110, 44), Point(14, 40)]
    }, crs="EPSG:4326")

    rivers = gpd.GeoDataFrame({
        "nazwa": ["Wisła", "Odra", "Amazonka", "Nil"],
        "długość": ["1047 km", "854 km", "6400 km", "6650 km"],
        "geometry": [
            MultiLineString([LineString([(0, 0), (1, 1)]), LineString([(1, 1), (2, 2)]), LineString([(2, 2), (3, 3)])]),
            MultiLineString([LineString([(0, 1), (1, 2)])]),
            LineString([(0, 0), (10, 10)]),
            MultiLineString([LineString([(i, i), (i + 1, i + 1)]) for i in range(15)])
        ]
    }, crs="EPSG:4326")

    demography = gpd.GeoDataFrame({
        "nazwa": ["Polska", "Japonia", "Niemcy", "Niger"],
        "odsetek_65": [19.2, 29.8, 22.4, 2.6],
        "geometry": [
            Polygon([(14, 49), (24, 49), (24, 54), (14, 54)]),
            MultiPolygon([Polygon([(130, 30), (135, 30), (135, 35), (130, 35)])]),
            Polygon([(6, 47), (15, 47), (15, 55), (6, 55)]),
            Polygon([(0, 12), (15, 12), (15, 23), (0, 23)])
        ]
    }, crs="EPSG:4326")
else:
    vulcans = gpd.read_file("../dane/wulkany/wulkany.geojson")
    rivers = gpd.read_file("../dane/rzeki/rzeki.shp")
    demography = gpd.read_file("../dane/demografia/demografia.geojson")

# %% Zadanie 5a
# Dla warstwy z rzekami policz ile jest obiektów których MultiLineString zawiera dokładnie między 2 a 10 części składowych geometrii.

def count_parts(geom):
    if geom is not None and geom.geom_type == "MultiLineString":
        return len(geom.geoms)
    return 1

parts_series = rivers.geometry.apply(count_parts)
rivers_between_2_and_10 = rivers[(parts_series >= 2) & (parts_series <= 10)]

print("--- Zadanie 5a ---")
print("Liczba rzek mających od 2 do 10 części składowych:", len(rivers_between_2_and_10))

# %% Zadanie 5b
# Dla warstwy demograficznej wyświetl na mapie kraje, w których odsetek osób w wieku 65+ wynosi ponad 18%.

col_name = "odsetek_65" if "odsetek_65" in demography.columns else demography.columns[1]
demography_filtered = demography[demography[col_name] > 18.0]

print("--- Zadanie 5b ---")
print(demography_filtered[["nazwa", col_name]])

fig, ax = plt.subplots(figsize=(8, 5))
demography_filtered.plot(ax=ax, color="darkorange", edgecolor="black")
ax.set_title("Kraje z odsetkiem 65+ powyżej 18%")
plt.tight_layout()
# plt.show() # do odkomentowania w interaktywnej sesji

# %% Zadanie 5c
# Dla warstwy z wulkanami stwórz podzbiór wulkanów znajdujących się w Stanach Zjednoczonych.
# Następnie wypisz wszystkie typy wulkanów występujące w tym podzbiorze oraz oblicz, jaki procent wszystkich wulkanów w USA stanowi każdy z typów.

kraj_col = "kraj" if "kraj" in vulcans.columns else "Country"
typ_col = "typ" if "typ" in vulcans.columns else "Type"

usa_vulcans = vulcans[vulcans[kraj_col].astype(str).str.contains("United States|USA", case=False, na=False)]
type_counts = usa_vulcans[typ_col].value_counts()
type_percentages = (type_counts / len(usa_vulcans)) * 100

print("--- Zadanie 5c ---")
print("Wszystkie typy wulkanów w USA:\n", list(type_counts.index))
print("\nUdział procentowy każdego typu wulkanu w USA:")
for v_type, pct in type_percentages.items():
    print(f"- {v_type}: {pct:.2f}%")
