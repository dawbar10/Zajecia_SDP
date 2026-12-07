import tkinter as tk
from tkinter import messagebox, simpledialog
from src.data_service import get_layer, set_layer

def reproject_layer():
    layer = get_layer()
    if layer is None:
        messagebox.showinfo("Brak danych", "Najpierw wczytaj warstwę wektorową!")
        return

    new_epsg = simpledialog.askstring(
        "Zmień układ współrzędnych",
        "Podaj docelowy kod EPSG (np. EPSG:2180 lub 2180):",
        initialvalue="EPSG:2180"
    )
    if not new_epsg:
        return

    new_epsg = new_epsg.strip()
    if not new_epsg.upper().startswith("EPSG:"):
        new_epsg = f"EPSG:{new_epsg}"

    try:
        reprojected = layer.to_crs(new_epsg)
        set_layer(reprojected)
        messagebox.showinfo(
            "Sukces",
            f"Pomyślnie przetransformowano warstwę do układu {new_epsg}!"
        )
    except Exception as exc:
        messagebox.showwarning("Błąd transformacji", f"Nie udało się przetransformować: {exc}")
