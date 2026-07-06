"""Export helpers for Studio-ready GeoFlood-AI artifacts."""

from __future__ import annotations

from pathlib import Path
from typing import Any
import json

import numpy as np
from PIL import Image

from .core import analyze_case, load_case


def stretch_to_uint8(array: np.ndarray, lower: float = 2.0, upper: float = 98.0) -> np.ndarray:
    """Percentile stretch a single band to uint8."""

    data = array.astype(np.float32)
    finite = data[np.isfinite(data)]
    if finite.size == 0:
        return np.zeros(data.shape, dtype=np.uint8)
    lo, hi = np.percentile(finite, [lower, upper])
    if hi <= lo:
        hi = lo + 1e-6
    stretched = (data - lo) / (hi - lo)
    return np.clip(stretched * 255, 0, 255).astype(np.uint8)


def build_rgb_from_bands(red: np.ndarray, green: np.ndarray, blue: np.ndarray) -> np.ndarray:
    """Create a preview RGB image from float or reflectance-like bands."""

    return np.stack(
        [
            stretch_to_uint8(red),
            stretch_to_uint8(green),
            stretch_to_uint8(blue),
        ],
        axis=-1,
    )


def write_studio_npz(
    output_path: str | Path,
    before_green: np.ndarray,
    before_nir: np.ndarray,
    before_swir: np.ndarray,
    after_green: np.ndarray,
    after_nir: np.ndarray,
    after_swir: np.ndarray,
    before_rgb: np.ndarray,
    after_rgb: np.ndarray,
    metadata: dict[str, Any],
    extra_arrays: dict[str, np.ndarray] | None = None,
) -> Path:
    """Write the canonical GeoFlood-AI Studio ``.npz`` schema."""

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    arrays = {
        "before_green": before_green.astype(np.float32),
        "before_nir": before_nir.astype(np.float32),
        "before_swir": before_swir.astype(np.float32),
        "after_green": after_green.astype(np.float32),
        "after_nir": after_nir.astype(np.float32),
        "after_swir": after_swir.astype(np.float32),
        "before_rgb": before_rgb.astype(np.uint8),
        "after_rgb": after_rgb.astype(np.uint8),
        "metadata_json": json.dumps(metadata, ensure_ascii=False),
    }
    if extra_arrays:
        arrays.update(extra_arrays)
    np.savez_compressed(output, **arrays)
    return output


def export_png_json_fallback(case_path: str | Path, output_dir: str | Path) -> Path:
    """Export PNG + JSON fallback assets from a Studio ``.npz`` case."""

    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    case = load_case(case_path)
    result = analyze_case(case_path)

    Image.fromarray(case["before_rgb"].astype(np.uint8)).save(output / "before_rgb.png")
    Image.fromarray(case["after_rgb"].astype(np.uint8)).save(output / "after_rgb.png")
    Image.fromarray(result.change_map.astype(np.uint8)).save(output / "change_map.png")
    (output / "metadata.json").write_text(
        json.dumps(case["metadata"], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (output / "stats.json").write_text(
        json.dumps(result.stats, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (output / "report.txt").write_text(result.report, encoding="utf-8")
    return output
