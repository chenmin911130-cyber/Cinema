"""Tkinter helper for loading movie poster images."""

from __future__ import annotations

from pathlib import Path

import tkinter as tk

from poster_assets import POSTER_DIR, ensure_all_posters, poster_path

try:
    from PIL import Image, ImageTk
except ImportError:  # pragma: no cover
    Image = None
    ImageTk = None


_CACHE: dict[tuple[str, int, int], tk.PhotoImage] = {}


def load_poster_image(title: str, width: int = 160, height: int = 240):
    if Image is None or ImageTk is None:
        return None
    path = poster_path(title)
    if not path.exists():
        ensure_all_posters()
    if not path.exists():
        return None
    key = (str(path), width, height)
    if key in _CACHE:
        return _CACHE[key]
    image = Image.open(path).convert("RGB").resize((width, height))
    photo = ImageTk.PhotoImage(image)
    _CACHE[key] = photo
    return photo


def place_poster(parent, title: str, width: int, height: int, bg: str) -> tk.Label:
    frame_bg = bg
    label = tk.Label(parent, bg=frame_bg)
    photo = load_poster_image(title, width=width, height=height)
    if photo is not None:
        label.configure(image=photo)
        label.image = photo  # prevent GC
    else:
        label.configure(text=title, fg="#F5F7FA", wraplength=width - 10)
    return label
