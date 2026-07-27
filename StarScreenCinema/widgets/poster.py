"""Tkinter helper for loading movie poster images."""

from __future__ import annotations

import tkinter as tk

from poster_assets import _center_crop_to_poster, ensure_all_posters, poster_path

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
    image = Image.open(path)
    image = _center_crop_to_poster(image, size=(width, height))
    photo = ImageTk.PhotoImage(image)
    _CACHE[key] = photo
    return photo


def place_poster(parent, title: str, width: int, height: int, bg: str) -> tk.Label:
    label = tk.Label(parent, bg=bg)
    photo = load_poster_image(title, width=width, height=height)
    if photo is not None:
        label.configure(image=photo)
        label.image = photo  # prevent GC
    else:
        label.configure(text=title, fg="#F5F7FA", wraplength=max(width - 10, 40))
    return label
