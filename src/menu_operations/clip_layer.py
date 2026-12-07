import geopandas as gpd
from tkinter import filedialog, messagebox
from src.data_service import get_layer

def clip_layer():
    base_layer = get_layer()
    if base_layer is None:
        messagebox.showinfo("Brak danych", "Najpierw wczytaj warstwę bazową do przycięcia!")
        return

    messagebox.showinfo(
        "Krok 1",
        "Wybierz plik z warstwą maski (obszarem do którego przycinamy)."
    )

    mask_path = filedialog.askopenfilename(
        title="Wybierz warstwę maski (clip)",
        filetypes=[("Warstwy wektorowe", "*.geojson *.gpkg *.shp *.csv"), ("Wszystkie", "*.*")]
    )
    if not mask_path:
        return

    try:
        mask_layer = gpd.read_file(mask_path)
        if base_layer.crs != mask_layer.crs and base_layer.crs is not None:
            mask_layer = mask_layer.to_crs(base_layer.crs)

        clipped = gpd.clip(base_layer, mask_layer)

        save_path = filedialog.asksaveasfilename(
            title="Zapisz przyciętą warstwę",
            defaultextension=".geojson",
            filetypes=[("GeoJSON", "*.geojson"), ("GeoPackage", "*.gpkg"), ("Shapefile", "*.shp")]
        )
        if save_path:
            clipped.to_file(save_path)
            messagebox.showinfo("Sukces", "Warstwa została pomyślnie przycięta i zapisana!")
    except Exception as exc:
        messagebox.showwarning("Błąd clipowania", f"Wystąpił błąd: {exc}")
