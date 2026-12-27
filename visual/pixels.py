"""Shared pixel comparison for real pages and synthetic fixtures."""

import numpy as np
from PIL import Image
from skimage.metrics import structural_similarity


def read(path):
    with Image.open(path) as im:
        rgba = im.convert("RGBA")
        return Image.alpha_composite(Image.new("RGBA", im.size, "white"), rgba).convert(
            "RGB"
        )


def scores(x, y):
    changed = np.any(
        abs(np.asarray(x, dtype=np.int16) - np.asarray(y, dtype=np.int16)) > 8,
        axis=2,
    )
    s = structural_similarity(
        np.asarray(x.convert("L"), dtype=np.float32),
        np.asarray(y.convert("L"), dtype=np.float32),
        data_range=255,
    )
    return round(float(s), 6), round(float(changed.mean() * 100), 4)
