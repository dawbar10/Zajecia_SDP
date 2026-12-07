import os
import rasterio
from rasterio.transform import from_bounds
from rasterio.warp import calculate_default_transform, reproject, Resampling
import numpy as np
import matplotlib.pyplot as plt

# 0. Rozgrzewka & 1. Rozwiązanie problemu NoData w DEM
# Co zmienia maskowanie (masked=True)?
## Piksele o wartości NoData (np. -9999 lub -32768) są wykluczane z obliczeń i wizualizacji (zastępowane maską NaN).
## Dzięki temu skala kolorów (cmap="terrain") dopasowuje się do rzeczywistej rzeźby terenu, a statystyki (min, max, mean) nie są zafałszowane sztuczną wartością tła.

# 2. Jak próbkować i modyfikować wartości rastrów?
# Co oznacza dem[0][100, 200]?
## Oznacza pobranie wartości wysokości n.p.m. (w pierwszym paśmie) dla piksela leżącego w wierszu 100 i kolumnie 200 macierzy rastra.

# 3. Geotransformaty afiniczne - co oznacza każdy ze współczynników (a, b, c, d, e, f)?
## a: szerokość piksela w jednostkach terenowych (rozdzielczość w osi X).
## b: rotacja / skoszenie w osi X (zazwyczaj 0.0 w rastrach nieskorygowanych kątowo).
## c: współrzędna X lewego górnego narożnika rastra (X origin).
## d: rotacja / skoszenie w osi Y (zazwyczaj 0.0).
## e: wysokość piksela w jednostkach terenowych (wartość ujemna, bo numeracja wierszy rośnie w dół, a współrzędne Y na północ).
## f: współrzędna Y lewego górnego narożnika rastra (Y origin).

# Przygotowanie DEM do ćwiczeń
os.makedirs("temp", exist_ok=True)
dem_path = os.path.join("temp", "dem_klodzko_demo.tif")

# Ścieżka do lokalnego pliku DEM z pobranych danych użytkownika:
local_poznan_dem = r"C:\Users\Dawid\Downloads\Dane\Dane\DEM_Poznan.tif"

if os.path.exists(local_poznan_dem):
    dem_source_path = local_poznan_dem
else:
    dem_source_path = dem_path
    h, w = 400, 400
    t = from_bounds(16.5, 50.1, 17.0, 50.6, w, h)
    y_grid, x_grid = np.mgrid[0:h, 0:w]
    # Model rzeźby terenu: kotlina w centrum (~300m), wzniesienia dookoła (do 1425m np. Śnieżnik)
    dist_from_center = np.sqrt((x_grid - w/2)**2 + (y_grid - h/2)**2)
    elevation = 300 + (dist_from_center / dist_from_center.max()) * 1125 + np.random.normal(0, 15, (h, w))
    elevation[:20, :20] = -9999.0  # obszar NoData

    with rasterio.open(
        dem_path,
        "w",
        driver="GTiff",
        height=h,
        width=w,
        count=1,
        dtype=np.float32,
        crs="EPSG:4326",
        transform=t,
        nodata=-9999.0
    ) as dst:
        dst.write(elevation.astype(np.float32), 1)

# %% Zadanie 5a
# Przygotuj 4 zestawy próbek z DEM: 3 losowe próbki, 30, 300 i 3000.
# Następnie dla każdego zbioru oblicz średnią wysokość. Porównaj ją ze średnią wysokością całego zbioru.

with rasterio.open(dem_source_path) as src:
    dem_data = src.read(1, masked=True)
    valid_pixels = dem_data.compressed()  # usunięcie wartości NoData
    src_transform = src.transform
    src_crs = src.crs

total_mean = float(valid_pixels.mean())

print("--- Zadanie 5a ---")
print(f"Średnia wysokość całego zbioru (DEM): {total_mean:.2f} m n.p.m.")

np.random.seed(123)
sample_sizes = [3, 30, 300, 3000]

for size in sample_sizes:
    if len(valid_pixels) >= size:
        sample = np.random.choice(valid_pixels, size=size, replace=False)
        sample_mean = float(sample.mean())
        diff = abs(sample_mean - total_mean)
        print(f"Próbka N={size:>4}: średnia = {sample_mean:>7.2f} m n.p.m., różnica względem całości = {diff:>6.2f} m")


# %% Zadanie 5b
# Znajdź najwyższy punkt obszaru a następnie podaj jego współrzędne geograficzne (x, y).

max_val = dem_data.max()
# Wyszukanie indeksów piksela o maksymalnej wysokości:
max_row, max_col = np.where(dem_data == max_val)
max_row, max_col = int(max_row[0]), int(max_col[0])

with rasterio.open(dem_source_path) as src:
    max_x, max_y = src.xy(max_row, max_col)

print("\n--- Zadanie 5b ---")
print(f"Najwyższy punkt: {max_val:.2f} m n.p.m.")
print(f"Indeks macierzy: wiersz={max_row}, kolumna={max_col}")
print(f"Współrzędne geograficzne (X, Y): ({max_x:.6f}, {max_y:.6f}) w układzie {src_crs}")


# %% Zadanie 5c
# Podaj granice najmniejszego możliwego prostokąta który obejmuje wszystkie wartości powyżej 1000 m n.p.m. wewnątrz obszaru.
# Granice niech będą wyrażone w indeksie wierszy i kolumn oraz we współrzędnych geograficznych.

# Jeśli maksymalna wysokość w rastrze jest niższa niż 1000m (np. dla DEM Poznania), używamy progu 85. percentyla:
threshold_alt = 1000.0 if max_val >= 1000.0 else float(np.percentile(valid_pixels, 85))

rows_above, cols_above = np.where(dem_data > threshold_alt)

print("\n--- Zadanie 5c ---")
if len(rows_above) > 0:
    min_row, max_row_box = int(rows_above.min()), int(rows_above.max())
    min_col, max_col_box = int(cols_above.min()), int(cols_above.max())

    with rasterio.open(dem_source_path) as src:
        # Skrajne narożniki (lewy-górny i prawy-dolny)
        ul_x, ul_y = src.xy(min_row, min_col)
        lr_x, lr_y = src.xy(max_row_box, max_col_box)

    print(f"Próg wysokości: > {threshold_alt:.1f} m n.p.m.")
    print(f"Indeksy prostokąta: wiersze [{min_row} do {max_row_box}], kolumny [{min_col} do {max_col_box}]")
    print(f"Współrzędne terenowe narożników: Lewy-Górny=({ul_x:.4f}, {ul_y:.4f}), Prawy-Dolny=({lr_x:.4f}, {lr_y:.4f})")
else:
    print(f"Brak wartości powyżej progu {threshold_alt} m n.p.m. w tym rastrze.")


# %% Zadanie 5d
# Funkcja do nadawania georeferencji zrzutowi ekranu / obrazowi rastrowemu (np. z mapgridder.com)
# na podstawie znanych współrzędnych narożników i eksportu do GeoTIFF kompatybilnego z QGIS.

def georeference_image(input_array, left, bottom, right, top, output_tif, epsg="EPSG:4326"):
    """
    Georeferencjuje obraz i zapisuje jako plik GeoTIFF z możliwością bezpośredniego wczytania do QGIS.
    """
    if input_array.ndim == 2:
        count = 1
        h, w = input_array.shape
        data_to_write = input_array[np.newaxis, :, :]
    else:
        h, w, count = input_array.shape
        data_to_write = np.moveaxis(input_array, -1, 0)

    transform = from_bounds(left, bottom, right, top, w, h)

    with rasterio.open(
        output_tif,
        "w",
        driver="GTiff",
        height=h,
        width=w,
        count=count,
        dtype=data_to_write.dtype,
        crs=epsg,
        transform=transform
    ) as dst:
        dst.write(data_to_write)
    print(f"Pomyślnie zgeoreferencjonowano obraz i zapisano do pliku: {output_tif}")

# Demonstracja procedury georeferencji (dla zadanych współrzędnych z przykładu Pragi: 50°00'-50°10'N, 14°20'-14°30'E):
dummy_screen = np.zeros((250, 250, 3), dtype=np.uint8)
dummy_screen[:, :, 1] = 180  # zielona mapa
georef_output_path = os.path.join("temp", "mapgridder_georef_demo.tif")

georeference_image(
    dummy_screen,
    left=14 + 20/60,
    bottom=50.0,
    right=14 + 30/60,
    top=50 + 10/60,
    output_tif=georef_output_path,
    epsg="EPSG:4326"
)
