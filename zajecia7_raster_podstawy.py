import os
import rasterio
from rasterio.transform import from_bounds
import numpy as np
import matplotlib.pyplot as plt

# 1. Jak odczytywać i wyświetlać dane rastrowe pochodzące z 1 pliku?
# Co jest wynikiem print(raster)?
## Wynikiem jest trójwymiarowa tablica NumPy (nd-array) o kształcie (liczba_kanałów, wysokość_piksele, szerokość_piksele).

# Jak interpretować raster.shape?
## shape = (C, H, W):
## - C (count): liczba pasm / kanałów spektralnych (np. 1 dla DEM, 3 dla RGB),
## - H (height): liczba wierszy (pikseli w pionie),
## - W (width): liczba kolumn (pikseli w poziomie).

# Czym różni się plt.imshow(raster[0], cmap="Reds") od RGB?
## Wyświetla pojedynczy kanał z paletą pseudokolorów 'Reds', gdzie jasność barwy odpowiada intensywności piksela w tym paśmie, zamiast pełnej syntezy barwnej.

# 2. Jak odczytywać i wyświetlać dane rastrowe z wielu plików z kanałami?
# Dlaczego surowy obraz satelitarny (np. Sentinel-2) jest ciemny lub niewidoczny w imshow?
## Surowe dane rejestrowane są w głębokości 12-16 bitów (zakres wartości rzędu 0-10000+).
## Biblioteka matplotlib dla liczb zmiennoprzecinkowych oczekuje zakresu [0.0, 1.0], a dla całkowitych [0, 255]. Bez skalowania (normalizacji) obraz jest zniekształcony tonalnie.

# Jakie obrazy wyszłyby gdybyśmy zmienili kolejność kanałów?
## Powstanie kompozycja w barwach fałszywych (false-color), np. CIR (Color Infrared) z wykorzystaniem kanału bliskiej podczerwieni (NIR), uwydatniająca stan wegetacji roślin.

# 3. Jak badać przestrzenne właściwości rastra?
# Jak rozumieć właściwości src.nodata, src.crs, src.bounds, src.res, src.transform?
## nodata: wartość umowna reprezentująca brak danych (np. -9999).
## crs: układ współrzędnych przestrzennych (np. EPSG:32633).
## bounds: granice terenowe rastra (minx, miny, maxx, maxy).
## res: terenowy wymiar pojedynczego piksela (rozdzielczość przestrzenna w jednostkach CRS, np. 10m x 10m).
## transform: 6-parametrowa macierz afiniczna wiążąca indeksy (wiersz, kolumna) z koordynatami terenowymi (X, Y).

# Czym różnią się obie wersje zapisu do GeoTIFF?
## Zapis z ręcznym profilem bez podania 'crs' i 'transform' produkuje plik TIF pozbawiony georeferencji (nieprzestrzenny).
## Zapis wykorzystujący kopię src.profile zachowuje pełne metadane geodezyjne i georeferencję rastra.

# Przygotowanie przykładowego pliku rastrowego RGB
os.makedirs("temp", exist_ok=True)
demo_tif_path = os.path.join("temp", "sentinel_rgb_demo.tif")

height, width = 300, 300
transform_demo = from_bounds(350000, 5800000, 353000, 5803000, width, height)

# Generowanie syntetycznych kanałów B04 (Red), B03 (Green), B02 (Blue) w zakresie Sentinel-2 (0-3000)
np.random.seed(42)
b04 = np.random.normal(loc=1200, scale=300, size=(height, width)).clip(200, 4000).astype(np.uint16)
b03 = np.random.normal(loc=1400, scale=350, size=(height, width)).clip(200, 4000).astype(np.uint16)
b02 = np.random.normal(loc=1000, scale=250, size=(height, width)).clip(200, 4000).astype(np.uint16)

with rasterio.open(
    demo_tif_path,
    "w",
    driver="GTiff",
    height=height,
    width=width,
    count=3,
    dtype=np.uint16,
    crs="EPSG:32633",
    transform=transform_demo
) as dst:
    dst.write(b04, 1)
    dst.write(b03, 2)
    dst.write(b02, 3)


# %% Zadanie 6a
# Wyświetl raster w kolorach możliwie odzwierciedlających rzeczywistość (True Color RGB z normalizacją percentylową 2%-98%).

with rasterio.open(demo_tif_path) as src:
    raw_rgb = src.read()  # (3, H, W)
    raster_crs = src.crs
    raster_transform = src.transform
    raster_bounds = src.bounds

# Przekształcenie do wymiarów (H, W, 3) dla biblioteki matplotlib:
rgb_norm = np.moveaxis(raw_rgb, 0, -1).astype(float)

# Rozciągnięcie histogramu (contrast stretch 2-98 percentile) dla każdego pasma:
for i in range(3):
    p2 = np.percentile(rgb_norm[:, :, i], 2)
    p98 = np.percentile(rgb_norm[:, :, i], 98)
    rgb_norm[:, :, i] = np.clip((rgb_norm[:, :, i] - p2) / (p98 - p2), 0.0, 1.0)

print("--- Zadanie 6a ---")
print("Kształt znormalizowanej macierzy RGB:", rgb_norm.shape)

fig, ax = plt.subplots(figsize=(6, 6))
ax.imshow(rgb_norm)
ax.set_title("Sentinel-2 RGB (True Color - rozciągnięty kontrast)")
ax.axis("off")
plt.tight_layout()
# plt.show()


# %% Zadanie 6b
# Przedstaw i krótko opisz histogram wartości dla każdego kanału.

print("--- Zadanie 6b ---")
channel_names = ["Czerwony (B04)", "Zielony (B03)", "Niebieski (B02)"]

for idx, ch_name in enumerate(channel_names):
    ch_data = raw_rgb[idx].flatten()
    print(f"{ch_name} -> Średnia: {ch_data.mean():.1f}, Mediana: {np.median(ch_data):.1f}, Min: {ch_data.min()}, Max: {ch_data.max()}, Std: {ch_data.std():.1f}")

# Wizualizacja histogramów:
fig, axes = plt.subplots(1, 3, figsize=(12, 3.5))
colors = ["red", "green", "blue"]
for idx in range(3):
    axes[idx].hist(raw_rgb[idx].flatten(), bins=40, color=colors[idx], alpha=0.7)
    axes[idx].set_title(channel_names[idx])
    axes[idx].set_xlabel("Wartość odbicia (DN)")
    axes[idx].set_ylabel("Liczba pikseli")
plt.tight_layout()
# plt.show()


# %% Zadanie 6c
# Podziel wartości rastra na 9 równych części (3 x 3), a następnie podaj współrzędne w układzie odniesienia rastra środka każdej z tych części.

print("--- Zadanie 6c ---")
step_rows = height // 3
step_cols = width // 3

with rasterio.open(demo_tif_path) as src:
    print("Środki 9 części rastra w układzie terenowym (X, Y):")
    for r_idx in range(3):
        for c_idx in range(3):
            center_row = r_idx * step_rows + step_rows // 2
            center_col = c_idx * step_cols + step_cols // 2
            x_coord, y_coord = src.xy(center_row, center_col)
            print(f"Sektor [{r_idx+1}, {c_idx+1}] (piksel r={center_row}, c={center_col}) -> X: {x_coord:.2f}, Y: {y_coord:.2f}")


# %% Zadanie 6d
# Zapisz raster do 1 pliku RGB złożonego z zaciągniętych 3 kanałów (np. znormalizowanych do zakresu uint8 0-255).

output_rgb_8bit = os.path.join("temp", "sentinel_rgb_8bit.tif")
rgb_uint8 = (rgb_norm * 255).astype(np.uint8)
rgb_to_write = np.moveaxis(rgb_uint8, -1, 0)  # powrót do (3, H, W)

with rasterio.open(demo_tif_path) as src:
    out_profile = src.profile.copy()
    out_profile.update(
        dtype=np.uint8,
        count=3
    )

with rasterio.open(output_rgb_8bit, "w", **out_profile) as dst:
    dst.write(rgb_to_write)

print("--- Zadanie 6d ---")
print(f"Zapisano gotowy plik RGB do: {output_rgb_8bit}")
