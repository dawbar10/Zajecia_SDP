import geopandas as gpd
from tkinter import filedialog, messagebox
from src.data_service import set_layer

def load_data():
    path = filedialog.askopenfilename(
        title="Wybierz warstwę wektorową",
        filetypes=[
            ("Pliki wektorowe", "*.geojson *.gpkg *.shp *.csv *.kml"),
            ("GeoPackage", "*.gpkg"),
            ("Shapefile", "*.shp"),
            ("GeoJSON", "*.geojson"),
            ("Wszystkie pliki", "*.*")
        ]
    )
    if not path:
        return None
    try:
        layer = gpd.read_file(path)
        return layer
    except Exception as exc:
        messagebox.showwarning(
            "Błąd wczytywania",
            f"Nie udało się wczytać wybranego pliku.\nSzczegóły: {exc}"
        )
        return None

def load_data_and_remember_outcome():
    layer = load_data()
    if layer is not None:
        set_layer(layer)
