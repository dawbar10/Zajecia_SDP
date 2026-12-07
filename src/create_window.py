import os
import tkinter as tk

def create_window():
    # Utworzenie głównego okna + canvas:
    window = tk.Tk()
    window.title("VectorTools")
    window.resizable(False, False)

    canvas = tk.Canvas(
        window,
        width=650,
        height=550,
        highlightthickness=0,
        bg="#1e1e2f"
    )
    canvas.pack()

    # Grafika tła (jeśli istnieje):
    bg_path = os.path.join("src", "img", "ekran.png")
    if os.path.exists(bg_path):
        window.background_screen = tk.PhotoImage(file=bg_path)
        canvas.create_image(
            0,
            0,
            image=window.background_screen,
            anchor="nw"
        )

    # Tytuł programu:
    canvas.create_text(
        200,
        50,
        text="VectorTools",
        font=("Arial", 30, "bold"),
        fill="white"
    )

    # Menu:
    canvas.create_text(
        180,
        320,
        text="Wybierz operację:",
        font=("Arial", 16, "bold"),
        fill="white",
        tags="menu_header"
    )

    return (window, canvas)
