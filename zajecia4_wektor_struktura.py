import geopandas as gpd
from shapely.geometry import Point, LineString, Polygon, MultiLineString, box, GeometryCollection

# 1. Rozgrzewka przed tematem - Porównanie struktur wektorowych
# Czy dane zapisane są w postaci binarnej czy tekstowej?
## GeoJSON, KML, CSV (WKT) są formatami tekstowymi (czytelnymi dla człowieka w Notatniku).
## Shapefile (.shp/.dbf) oraz GeoPackage (.gpkg) to formaty binarne (GeoPackage bazuje na relacyjnej bazie SQLite).

# Czym się charakteryzuje dana struktura? Czy można zapisać wiele warstw w jednym pliku?
## Shapefile składa się z minimum 3 plików (.shp, .shx, .dbf) i mieści tylko jedną warstwę o jednym typie geometrii (limit 2GB na plik, obcinanie nazw kolumn do 10 znaków).
## GeoPackage (.gpkg) to pojedynczy plik binarnej bazy SQLite, który może przechowywać wiele warstw wektorowych i rastrowych, bez limitów Shapefile'a.
## GeoJSON to lekki, jednolicowy format tekstowy oparty na JSON, idealny do aplikacji webowych, ale nieoptymalny dla ogromnych zbiorów danych.

# 2. Jak zapisywać załadowane dane do różnych formatów?
# cities.to_file("dane.gpkg", layer="miasta")
# cities.to_csv("dane.csv", index=False, sep=";", decimal=",", encoding="utf-8")
# Czy odpalając dwa razy ten sam zapis pliku geopandas nadpisze dane czy zgłosi błąd?
## Dla GeoPackage dopisanie nowej warstwy wymaga odpowiedniego trybu (mode="w" lub "a"). Dla plików jednolicowych jak GeoJSON lub CSV plik zostanie domyślnie nadpisany.

# 3. Jak odczytywać informacje z geometrii?
# print(cities.iloc[0].geometry.geom_type)
# print(cities.geometry.x, cities.geometry.y) # dla punktów
# print(rivers.geometry.length) # długość
# print(zones.geometry.area) # pole powierzchni
# print(zones.geometry.bounds) # granice: minx, miny, maxx, maxy
# print(zones.geometry.centroid) # środek ciężkości

# 4. Jak zarządzać układem współrzędnych danych?
# print(cities.crs)
# cities.set_crs("EPSG:4326", inplace=True) # Dlaczego set_crs nie jest transformacją?
## set_crs jedynie definiuje lub koryguje metadane układu, nie zmieniając samych liczb współrzędnych.
## Do faktycznego matematycznego przeliczenia współrzędnych służy to_crs("EPSG:2180").

# 5. Jak zarządzać wieloma warstwami w jednym pliku?
# gpd.list_layers("polska.gpkg")
# pl = gpd.read_file("polska.gpkg") # Co będzie wynikiem takiej operacji?
## Wczytana zostanie domyślnie pierwsza warstwa z pliku wielowarstwowego.

# 6. Czym jest GeometryCollection? Jaka jest relacja Shapely do GDF?
## Shapely dostarcza obiekty geometrii bazujące na bibliotece GEOS (Point, LineString, Polygon, GeometryCollection).
## GeoPandas integruje obiekty Shapely z tabelami Pandas, tworząc kolumny przestrzenne 'geometry'.

# Przygotowanie danych demonstracyjnych
zones = gpd.GeoDataFrame({
    "nazwa": ["Pas Wybrzeża", "Pas Nizin", "Pas Wyżyn", "Pas Gór"],
    "geometry": [
        Polygon([(14, 54), (19, 54), (19, 55), (14, 55)]),
        Polygon([(14, 52), (23, 52), (23, 54), (14, 54)]),
        Polygon([(15, 50.5), (23, 50.5), (23, 52), (15, 52)]),
        Polygon([(15, 49), (23, 49), (23, 50.5), (15, 50.5)])
    ]
}, crs="EPSG:4326")

cities = gpd.GeoDataFrame({
    "nazwa": ["Warszawa", "Kraków", "Poznań", "Gdańsk", "Wrocław"],
    "geometry": [
        Point(21.01, 52.23),
        Point(19.94, 50.06),
        Point(16.93, 52.41),
        Point(18.65, 54.35),
        Point(17.03, 51.11)
    ]
}, crs="EPSG:4326")

rivers = gpd.GeoDataFrame({
    "nazwa": ["Rzeka A", "Rzeka B"],
    "geometry": [
        MultiLineString([
            LineString([(16.0, 52.0), (16.5, 52.5), (17.0, 52.8)]),
            LineString([(17.0, 52.8), (17.5, 53.0)])
        ]),
        LineString([(19.0, 50.0), (19.5, 51.0), (20.0, 52.0), (20.5, 53.0)])
    ]
}, crs="EPSG:4326")


# %% Zadanie 7a
# Dla warstwy z pasami ukształtowania policz ich powierzchnie w m2, korzystając z układu epsg:2180.

zones_2180 = zones.to_crs("EPSG:2180")
zones["powierzchnia_m2"] = zones_2180.geometry.area

print("--- Zadanie 7a ---")
for _, row in zones.iterrows():
    print(f"{row['nazwa']}: {row['powierzchnia_m2']:,.2f} m² ({row['powierzchnia_m2'] / 1e6:,.2f} km²)")

# %% Zadanie 7b
# Stwórz obiekt Bounding Box dla warstwy z miastami wojewódzkimi, a następnie oblicz jego obwód.

# Bounding box całej warstwy miast:
total_bounds = cities.total_bounds  # [minx, miny, maxx, maxy]
bbox_geom = box(*total_bounds)

# Obliczenie obwodu w układzie metrycznym (EPSG:2180):
cities_2180 = cities.to_crs("EPSG:2180")
bbox_2180 = box(*cities_2180.total_bounds)
perimeter_m = bbox_2180.length

print("--- Zadanie 7b ---")
print("Współrzędne Bounding Box (WGS84):", total_bounds)
print(f"Obwód Bounding Box: {perimeter_m:,.2f} m ({perimeter_m / 1000:,.2f} km)")

# %% Zadanie 7c
# Dla warstwy z rzekami stwórz nową kolumnę w której wyliczysz liczbę linii (LineString) znajdujących się wewnątrz.
# Analogicznie stwórz następnie drugą kolumnę w której wyliczysz łączną liczbę punktów składających się na geometrię.

def get_linestring_count(geom):
    if geom is None:
        return 0
    if geom.geom_type == "MultiLineString":
        return len(geom.geoms)
    elif geom.geom_type == "LineString":
        return 1
    return 0

def get_total_points_count(geom):
    if geom is None:
        return 0
    if geom.geom_type == "LineString":
        return len(geom.coords)
    elif geom.geom_type == "MultiLineString":
        return sum(len(line.coords) for line in geom.geoms)
    return 0

rivers["liczba_linii"] = rivers.geometry.apply(get_linestring_count)
rivers["liczba_punktow"] = rivers.geometry.apply(get_total_points_count)

print("--- Zadanie 7c ---")
print(rivers[["nazwa", "liczba_linii", "liczba_punktow"]])
