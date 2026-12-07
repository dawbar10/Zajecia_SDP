import matplotlib.pyplot as plt
from tkinter import messagebox
from src.data_service import get_layer

def show_layer():
    layer = get_layer()
    if layer is None:
        messagebox.showinfo("Brak danych", "Najpierw wczytaj warstwę wektorową!")
        return
    fig, ax = plt.subplots(figsize=(8, 6))
    layer.plot(ax=ax)
    ax.set_title("Podgląd warstwy")
    plt.tight_layout()
    plt.show()
