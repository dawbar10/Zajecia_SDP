import tkinter as tk
from collections.abc import Callable

def create_menu_option(
    canvas: tk.Canvas,
    height: int,
    text: str,
    *operations: Callable,
    tag: str = "menu_item"
):
    text_id = canvas.create_text(
        180,
        height,
        text=text,
        font=("Arial", 11, "bold"),
        fill="white",
        tags=(tag, "clickable_menu")
    )

    canvas.tag_bind(
        text_id,
        "<Button-1>",
        lambda event: [op() for op in operations if callable(op)]
    )

    canvas.tag_bind(
        text_id,
        "<Enter>",
        lambda event: canvas.itemconfig(
            text_id,
            fill="#90E0EF"
        )
    )

    canvas.tag_bind(
        text_id,
        "<Leave>",
        lambda event: canvas.itemconfig(
            text_id,
            fill="white"
        )
    )

    return text_id
