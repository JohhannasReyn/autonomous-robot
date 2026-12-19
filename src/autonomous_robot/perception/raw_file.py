"""Load a RAW photo (DNG, NEF, CR2, ...) for the Session 3 pipeline. Needs `pip install rawpy`."""

import numpy as np

from .rgb_isp import RawImage


def load_raw(path: str) -> RawImage:
    import rawpy  # optional, so it is only imported when a RAW photo is opened

    with rawpy.imread(path) as file:
        if file.raw_type != rawpy.RawType.Flat or file.raw_image_visible.ndim != 2:
            raise ValueError("This file is already demosaiced. Turn off ProRAW or similar modes.")
        mosaic = file.raw_image_visible.copy()
        colors = file.raw_colors_visible[:2, :2].copy()
        black = round(float(np.mean(file.black_level_per_channel)))
        white = int(file.white_level)
        red, green, blue = file.camera_whitebalance[:3]

    # The filter pattern may start on another color. Skip a row or column to begin on red.
    row, column = (int(i) for i in np.argwhere(colors == 0)[0])
    if colors[1 - row, 1 - column] != 2:
        raise ValueError("This sensor does not use a Bayer pattern.")
    return RawImage(mosaic[row:, column:], black, white, (red / green, 1.0, blue / green))
