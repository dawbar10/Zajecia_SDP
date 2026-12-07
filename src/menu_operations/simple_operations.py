import tkinter as tk
from tkinter import filedialog, messagebox
from src.data_service import get_layer

def simple_operations():
    layer = get_layer()
    if layer is None:
        messagebox.showinfo("Brak danych", "Najpierw wczytaj warstwę wektorową!")
        return

    window = tk.Toplevel()
    window.title("Proste operacje")
    window.geometry("420x340")
    window.resizable(False, False)

    operation = tk.StringVar(value="buffer")
    threshold = tk.StringVar(value="10")

    tk.Label(window, text="Wybierz operację:", font=("Arial", 10, "bold")).pack(pady=(10, 2))

    lbl_threshold = tk.Label(window, text="Wartość parametru (Threshold / Dystans / Tolerancja):")
    entry_threshold = tk.Entry(window, textvariable=threshold)

    def on_operation_change(*args):
        op = operation.get()
        if op in ("centroid", "convex hull"):
            lbl_threshold.pack_forget()
            entry_threshold.pack_forget()
        else:
            lbl_threshold.pack(pady=(8, 2))
            entry_threshold.pack(pady=(0, 8))

    operation.trace_add("write", on_operation_change)

    opt_menu = tk.OptionMenu(
        window,
        operation,
        "buffer",
        "convex hull",
        "simplify",
        "centroid"
    )
    opt_menu.pack(pady=5)

    lbl_threshold.pack(pady=(8, 2))
    entry_threshold.pack(pady=(0, 8))

    def execute():
        op = operation.get()
        result = layer.copy()

        try:
            if op == "buffer":
                val = float(threshold.get())
                result["geometry"] = layer.geometry.buffer(val)
            elif op == "convex hull":
                result["geometry"] = layer.geometry.convex_hull
            elif op == "simplify":
                val = float(threshold.get())
                result["geometry"] = layer.geometry.simplify(val)
            elif op == "centroid":
                result["geometry"] = layer.geometry.centroid

            save_path = filedialog.asksaveasfilename(
                title="Zapisz wynik operacji",
                defaultextension=".geojson",
                filetypes=[("GeoJSON", "*.geojson"), ("GeoPackage", "*.gpkg"), ("Shapefile", "*.shp")]
            )
            if save_path:
                result.to_file(save_path)
                messagebox.showinfo("Sukces", f"Operacja '{op}' wykonana i zapisana!")
                window.destroy()
        except Exception as exc:
            messagebox.showwarning("Błąd wykonania", f"Wystąpił błąd: {exc}")

    tk.Button(
        window,
        text="Wykonaj i zapisz",
        bg="#4CAF50",
        fg="white",
        font=("Arial", 10, "bold"),
        command=execute
    ).pack(pady=15)
