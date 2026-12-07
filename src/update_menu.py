import tkinter as tk
from src.data_service import get_layer, get_raster
from src.create_menu_option import create_menu_option
from src.menu_operations.close_program import close_program
from src.menu_operations.load_data import load_data_and_remember_outcome
from src.menu_operations.show_layer import show_layer
from src.menu_operations.show_layer_info import show_layer_info
from src.menu_operations.save_data import save_data
from src.menu_operations.reproject_layer import reproject_layer
from src.menu_operations.simple_operations import simple_operations
from src.menu_operations.clip_layer import clip_layer
from src.menu_operations.raster_operations import (
    load_raster,
    show_raster,
    show_raster_info,
    save_raster,
    reproject_raster,
)

def update_menu(window, canvas):
    canvas.delete("menu_item")
    canvas.delete("layer_status")

    has_layer = get_layer() is not None
    has_raster = get_raster() is not None

    status_lines = []
    if has_layer:
        status_lines.append("WARSTWA WEKTOROWA ZAŁADOWANA")
    if has_raster:
        status_lines.append("RASTER ZAŁADOWANY")

    if status_lines:
        canvas.create_text(
            180,
            240,
            text="\n".join(status_lines),
            fill="#52b788",
            font=("Arial", 9, "bold"),
            tags="layer_status"
        )

    # Dynamiczne budowanie pozycji menu:
    start_y = 270
    step_y = 26
    current_y = start_y

    def add_option(text, *actions):
        nonlocal current_y
        create_menu_option(canvas, current_y, text, *actions)
        current_y += step_y

    # Operacje wektorowe
    add_option("Wczytaj warstwę wektorową", load_data_and_remember_outcome, lambda: update_menu(window, canvas))

    if has_layer:
        add_option("Wyświetl warstwę", show_layer)
        add_option("Informacje o warstwie", show_layer_info)
        add_option("Zmień układ współrzędnych (wektor)", reproject_layer)
        add_option("Proste operacje (bufor, uproszczenie)", simple_operations)
        add_option("Przytnij warstwę (clip)", clip_layer)
        add_option("Zapisz warstwę wektorową", save_data)

    # Operacje rastrowe
    add_option("Wczytaj raster", load_raster, lambda: update_menu(window, canvas))

    if has_raster:
        add_option("Wyświetl raster", show_raster)
        add_option("Informacje o rastrze", show_raster_info)
        add_option("Reprojekcja rastra (EPSG)", reproject_raster)
        add_option("Zapisz raster", save_raster)

    add_option("Zamknij program", lambda: close_program(window))
