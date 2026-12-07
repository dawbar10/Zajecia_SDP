import rasterio
from rasterio.warp import calculate_default_transform, reproject, Resampling
import numpy as np
import matplotlib.pyplot as plt
from tkinter import filedialog, messagebox, simpledialog
from src.data_service import set_raster, get_raster, get_raster_profile

def load_raster():
    path = filedialog.askopenfilename(
        title="Wybierz plik rastrowy",
        filetypes=[("GeoTIFF", "*.tif *.tiff"), ("Wszystkie pliki", "*.*")]
    )
    if not path:
        return

    try:
        with rasterio.open(path) as src:
            data = src.read()
            profile = src.profile.copy()
            set_raster(data, profile)
        messagebox.showinfo("Sukces", f"Pomyślnie załadowano raster:\n{path}")
    except Exception as exc:
        messagebox.showwarning("Błąd odczytu rastra", f"Nie udało się wczytać: {exc}")

def show_raster():
    data = get_raster()
    if data is None:
        messagebox.showinfo("Brak danych", "Najpierw wczytaj plik rastrowy!")
        return

    fig, ax = plt.subplots(figsize=(8, 6))
    if data.shape[0] == 1:
        im = ax.imshow(data[0], cmap="terrain")
        plt.colorbar(im, ax=ax)
    elif data.shape[0] >= 3:
        rgb = np.moveaxis(data[:3], 0, -1)
        if rgb.max() > 1.0 and rgb.dtype != np.uint8:
            rgb = rgb / rgb.max()
        ax.imshow(rgb)
    ax.set_title("Podgląd rastra")
    ax.axis("off")
    plt.tight_layout()
    plt.show()

def show_raster_info():
    profile = get_raster_profile()
    data = get_raster()
    if profile is None or data is None:
        messagebox.showinfo("Brak danych", "Najpierw wczytaj plik rastrowy!")
        return

    info = (
        f"Wymiary (C, H, W): {data.shape}\n"
        f"Typ danych: {data.dtype}\n"
        f"Układ współrzędnych: {profile.get('crs')}\n"
        f"Transformacja: {profile.get('transform')}\n"
        f"NoData: {profile.get('nodata')}"
    )
    messagebox.showinfo("Informacje o rastrze", info)

def save_raster():
    data = get_raster()
    profile = get_raster_profile()
    if data is None or profile is None:
        messagebox.showinfo("Brak danych", "Najpierw wczytaj plik rastrowy!")
        return

    path = filedialog.asksaveasfilename(
        title="Zapisz raster",
        defaultextension=".tif",
        filetypes=[("GeoTIFF", "*.tif *.tiff")]
    )
    if not path:
        return

    try:
        profile_to_save = profile.copy()
        profile_to_save.update(
            count=data.shape[0],
            height=data.shape[1],
            width=data.shape[2],
            dtype=data.dtype
        )
        with rasterio.open(path, "w", **profile_to_save) as dst:
            dst.write(data)
        messagebox.showinfo("Zapisano", f"Raster zapisany pomyślnie:\n{path}")
    except Exception as exc:
        messagebox.showwarning("Błąd zapisu rastra", f"Nie udało się zapisać: {exc}")

def reproject_raster():
    data = get_raster()
    profile = get_raster_profile()
    if data is None or profile is None:
        messagebox.showinfo("Brak danych", "Najpierw wczytaj plik rastrowy!")
        return

    new_crs = simpledialog.askstring(
        "Reprojekcja rastra",
        "Podaj docelowy kod EPSG (np. EPSG:2180):",
        initialvalue="EPSG:2180"
    )
    if not new_crs:
        return

    try:
        src_crs = profile.get("crs")
        src_transform = profile.get("transform")
        width = profile.get("width")
        height = profile.get("height")

        dst_transform, dst_width, dst_height = calculate_default_transform(
            src_crs, new_crs, width, height,
            left=src_transform.c,
            bottom=src_transform.f + src_transform.e * height,
            right=src_transform.c + src_transform.a * width,
            top=src_transform.f
        )

        dst_data = np.empty((data.shape[0], dst_height, dst_width), dtype=data.dtype)

        for i in range(data.shape[0]):
            reproject(
                source=data[i],
                destination=dst_data[i],
                src_transform=src_transform,
                src_crs=src_crs,
                dst_transform=dst_transform,
                dst_crs=new_crs,
                resampling=Resampling.bilinear
            )

        new_profile = profile.copy()
        new_profile.update(
            crs=new_crs,
            transform=dst_transform,
            width=dst_width,
            height=dst_height
        )

        set_raster(dst_data, new_profile)
        messagebox.showinfo("Sukces", f"Pomyślnie przetransformowano raster do {new_crs}!")
    except Exception as exc:
        messagebox.showwarning("Błąd reprojekcji", f"Wystąpił błąd podczas reprojekcji: {exc}")
