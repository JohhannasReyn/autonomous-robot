"""Clean up raw thermal sensor data. Session 4 is built here.

Raw thermal pixels are 14-bit counts, not temperatures. Every pixel has its own gain and
offset, so even a perfectly uniform wall comes out striped and grainy.
"""

import numpy as np


def nuc_coefficients(cold: np.ndarray, hot: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Return the (gain, offset) of each pixel that make a uniform surface look uniform.

    `cold` and `hot` are averaged images of two surfaces, each at one even temperature.
    Afterwards `gain * cold + offset` equals the median of `cold` everywhere, and the same for
    `hot`. A pixel that did not respond (`hot <= cold`) cannot be corrected: its gain is NaN.
    """
    raise NotImplementedError("Session 4, step 1: nuc_coefficients")


def apply_nuc(raw: np.ndarray, gain: np.ndarray, offset: np.ndarray) -> np.ndarray:
    """Return the corrected counts as float32."""
    raise NotImplementedError("Session 4, step 2: apply_nuc")


def find_bad_pixels(gain: np.ndarray, tolerance: float = 0.3) -> np.ndarray:
    """Return a mask that is True where the gain is NaN or further than `tolerance` from 1."""
    raise NotImplementedError("Session 4, step 3: find_bad_pixels")


def repair_bad_pixels(image: np.ndarray, bad: np.ndarray) -> np.ndarray:
    """Return a copy where each bad pixel is the median of the good pixels touching it."""
    raise NotImplementedError("Session 4, step 4: repair_bad_pixels")


def normalize(image: np.ndarray, low_pct: float = 1.0, high_pct: float = 99.5) -> np.ndarray:
    """Stretch the image to uint8 0..255 between two percentiles, for display only."""
    raise NotImplementedError("Session 4, step 5: normalize")


def counts_to_celsius(
    corrected: np.ndarray, cold: np.ndarray, hot: np.ndarray, cold_c: float, hot_c: float
) -> np.ndarray:
    """Convert corrected counts to temperatures, using the two surfaces of known temperature."""
    low, high = np.median(cold), np.median(hot)
    return (cold_c + (corrected - low) / (high - low) * (hot_c - cold_c)).astype(np.float32)
