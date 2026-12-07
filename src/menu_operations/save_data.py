import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
from src.data_service import get_layer

def save_data():
    layer = get_layer()
    if layer is None:
        messagebox.showinfo("Brak danych", "Najpierw wczytaj warstwę wektorową!")
        return

    path = filedialog.asksaveasfilename(
        title="Zapisz warstwę",
        defaultextension=".geojson",
        filetypes=[
            ("GeoJSON", "*.geojson"),
            ("GeoPackage", "*.gpkg"),
            ("Shapefile", "*.shp"),
            ("CSV", "*.csv")
        ]
    )
    if not path:
        return

    try:
        if path.endswith(".csv"):
            sep_choice = simpledialog.askstring(
                "Separator CSV",
                "Podaj separator dla pliku CSV (domyślnie: ,):",
                initialvalue=","
            ) or ","
            encoding_choice = simpledialog.askstring(
                "Kodowanie CSV",
                "Podaj kodowanie znaków (domyślnie: utf-8):",
                initialvalue="utf-8"
            ) or "utf-8"

            layer.to_csv(path, index=False, sep=sep_choice, encoding=encoding_choice)
        else:
            layer.to_file(path)

        messagebox.showinfo("Zapisano plik", f"Warstwa została zapisana pomyślnie:\n{path}")
    except Exception as exc:
        messagebox.showwarning("Błąd zapisu", f"Nie udało się zapisać warstwy.\nSzczegóły: {exc}")
