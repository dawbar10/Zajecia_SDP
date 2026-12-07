from src.create_window import create_window
from src.update_menu import update_menu

if __name__ == "__main__":
    window, canvas = create_window()
    update_menu(window, canvas)
    window.mainloop()
