from tkinter import messagebox
from src.data_service import get_layer

def show_layer_info():
    layer = get_layer()
    if layer is None:
        messagebox.showinfo("Brak danych", "Najpierw wczytaj warstwę wektorową!")
        return

    unique_geoms = ", ".join(layer.geom_type.unique())
    crs_name = layer.crs.name if layer.crs else "Brak zdefiniowanego CRS"

    info = (
        f"Liczba obiektów: {len(layer)}\n"
        f"Liczba kolumn: {len(layer.columns)}\n"
        f"Typ geometrii: {unique_geoms}\n"
        f"Układ współrzędnych: {crs_name}"
    )

    messagebox.showinfo("Informacje o warstwie", info)
