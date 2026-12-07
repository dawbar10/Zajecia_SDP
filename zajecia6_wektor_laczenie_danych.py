import geopandas as gpd
import pandas as pd
from shapely.geometry import Point, LineString, Polygon, MultiPolygon

# 1. W jaki sposób możemy testować relacje przestrzenne między geometriami?
# Za co odpowiada argument align w operacjach przestrzennych?
## Argument align decyduje, czy przed wykonaniem testu geometrycznego indeksy obu serii GeoSeries mają zostać ze sobą dopasowane (zrównane).

# Jaka jest różnica pomiędzy contains() a within()?
## A.contains(B) sprawdza, czy geometria A zawiera w całości geometrię B.
## B.within(A) to relacja odwrotna – sprawdza, czy geometria B leży wewnątrz geometrii A.

# Czym charakteryzują się relacje przestrzenne (model DE-9IM)?
## intersects: geometrie mają co najmniej jeden wspólny punkt (przeciwieństwo disjoint).
## touches: geometrie stykają się wyłącznie swoimi brzegami (granicami), ich wnętrza są rozłączne.
## disjoint: geometrie nie mają żadnego punktu wspólnego.
## equals: geometrie są topologicznie identyczne.
## overlaps: geometrie tego samego wymiaru nakładają się częściowo (ich wnętrza mają część wspólną, ale żadna nie zawiera drugiej w całości).
## crosses: linia przecina poligon lub inną linię (wnętrza przecinają się, ale wymiar przecięcia jest niższy niż maksymalny).

# 2. W jaki sposób możemy wykonywać operacje na wielu warstwach?
## Metoda gpd.overlay() wykonuje operacje boolowskie na wektorach:
## - intersection (iloczyn / część wspólna obu warstw)
## - difference (różnica / wycięcie geometrii warstwy B z warstwy A)
## - union (suma geometryczna z podziałem na nakładające się i nienakładające segmenty)
## - symmetric_difference (różnica symetryczna / obszary należące do A lub B, z wyłączeniem ich części wspólnej)
## gpd.sjoin() wykonuje złączenie atrybutów na podstawie relacji przestrzennej (predicate='within', 'intersects' itp.).

# Przygotowanie danych demonstracyjnych
continents = gpd.GeoDataFrame({
    "nazwa": ["Europa", "Azja", "Ameryka Północna"],
    "geometry": [
        Polygon([(0, 40), (40, 40), (40, 70), (0, 70)]),
        Polygon([(40, 10), (120, 10), (120, 75), (40, 75)]),
        Polygon([(-140, 20), (-60, 20), (-60, 70), (-140, 70)])
    ]
}, crs="EPSG:4326")

countries = gpd.GeoDataFrame({
    "kraj": ["Rosja", "Turcja", "Chiny", "Mongolia", "USA", "Francja"],
    "geometry": [
        Polygon([(30, 50), (100, 50), (100, 70), (30, 70)]),      # Transkontynentalna: Europa i Azja
        Polygon([(26, 36), (45, 36), (45, 42), (26, 42)]),        # Transkontynentalna: Europa i Azja
        Polygon([(75, 20), (115, 20), (115, 45), (75, 45)]),      # Chiny (Azja)
        Polygon([(90, 45), (110, 45), (110, 52), (90, 52)]),      # Mongolia (Azja)
        Polygon([(-125, 25), (-75, 25), (-75, 49), (-125, 49)]),  # USA
        Polygon([(0, 43), (8, 43), (8, 50), (0, 50)])             # Francja (Europa)
    ]
}, crs="EPSG:4326")

lakes = gpd.GeoDataFrame({
    "nazwa_jeziora": ["Jezioro Bajkał", "Jezioro Chubsugul", "Pojang Hu", "Jezioro Górne", "Genewskie"],
    "powierzchnia_km2": [31722, 2760, 3585, 82103, 580],
    "geometry": [
        Polygon([(103, 51), (108, 51), (108, 55), (103, 55)]),    # Rosja
        Polygon([(100, 50), (101, 50), (101, 51.5), (100, 51.5)]),# Mongolia
        Polygon([(115.5, 28.5), (116.5, 28.5), (116.5, 29.5), (115.5, 29.5)]), # Chiny
        Polygon([(-90, 46.5), (-85, 46.5), (-85, 48.5), (-90, 48.5)]), # USA/Kanada
        Polygon([(6.1, 46.2), (6.9, 46.2), (6.9, 46.5), (6.1, 46.5)])  # Europa
    ]
}, crs="EPSG:4326")


# %% Zadanie 4a
# Pobierz dane o państwach i wykorzystując relacje przestrzenne z warstwą o kontynentach,
# wypisz wszystkie państwa które mają swoje fragmenty w przynajmniej 2 różnych kontynentach.

# Przestrzenne złączenie państw z kontynentami (relacja intersects):
joined_countries_continents = gpd.sjoin(
    countries,
    continents,
    how="inner",
    predicate="intersects"
)

# Zliczenie liczby unikalnych kontynentów dla każdego państwa:
continent_counts_per_country = (
    joined_countries_continents.groupby("kraj")["nazwa"]
    .nunique()
)

transcontinental_countries = continent_counts_per_country[continent_counts_per_country >= 2].index.tolist()

print("--- Zadanie 4a ---")
print("Państwa leżące na co najmniej 2 kontynentach:")
for c in transcontinental_countries:
    conts = joined_countries_continents[joined_countries_continents["kraj"] == c]["nazwa"].unique()
    print(f"- {c}: {', '.join(conts)}")


# %% Zadanie 4b
# Stwórz nowy GeoDataFrame który będzie zawierał w sobie jeziora znajdujące się - przynajmniej częściowo - w Chinach lub Mongolii.
# Dane te powinny zawierać wszystkie oryginalne atrybuty warstwy z jeziorami + dodatkowo kolumnę "Kraj" wypełnioną nazwą przeniesioną z warstwy z państwami.

target_countries = countries[countries["kraj"].isin(["Chiny", "Mongolia"])]

lakes_with_country = gpd.sjoin(
    lakes,
    target_countries[["kraj", "geometry"]],
    how="inner",
    predicate="intersects"
).rename(columns={"kraj": "Kraj"}).drop(columns=["index_right"])

print("--- Zadanie 4b ---")
print(lakes_with_country[["nazwa_jeziora", "powierzchnia_km2", "Kraj"]])


# %% Zadanie 4c
# Samodzielnie wypróbuj kolejną metodę działania na 2 warstwach - clip().
# Używając dokumentacji, AI oraz własnej wiedzy wytłumacz jak działa i zaprezentuj jej działanie w geopandas przycinając warstwę z jeziorami do granic Stanów Zjednoczonych.

## Metoda gpd.clip(gdf, mask) odcina (przycina) geometrie wejściowe do dokładnego obrysu poligonu maski.
## W przeciwieństwie do filtrowania przestrzennego (np. intersects/within), clip() modyfikuje samą geometrię – obcina wystające fragmenty obiektów dokładnie wzdłuż krawędzi maski.

usa_mask = countries[countries["kraj"] == "USA"]
clipped_lakes = gpd.clip(lakes, usa_mask)

print("--- Zadanie 4c ---")
print(f"Liczba przyciętych obiektów jezior w granicach USA: {len(clipped_lakes)}")
print(clipped_lakes[["nazwa_jeziora", "powierzchnia_km2"]])
