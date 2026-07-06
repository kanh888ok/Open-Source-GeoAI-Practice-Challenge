"""Synthetic-but-structured demo data for GeoFlood-AI.

The generated case follows the same schema as the real Sentinel-2 export path.
It lets reviewers run the application immediately, while the data inventory
documents how to replace it with a true Copernicus/GEE export.
"""

from __future__ import annotations

from pathlib import Path
import json

import numpy as np
from PIL import Image


def _gaussian_blob(x: np.ndarray, y: np.ndarray, cx: float, cy: float, sx: float, sy: float) -> np.ndarray:
    return np.exp(-(((x - cx) / sx) ** 2 + ((y - cy) / sy) ** 2))


def _make_rgb(green: np.ndarray, nir: np.ndarray, swir: np.ndarray, water: np.ndarray) -> np.ndarray:
    red = 0.42 * nir + 0.24 * swir + 0.10
    blue = 0.55 * green + 0.08
    rgb = np.stack([red, green, blue], axis=-1)
    rgb[water, 2] = np.maximum(rgb[water, 2], 0.68)
    rgb[water, 0] *= 0.55
    return np.clip(rgb * 255, 0, 255).astype(np.uint8)


def build_demo_case(output_dir: str | Path = "data/processed", size: int = 512) -> Path:
    """Create a runnable Zhengzhou flood demo case in ``.npz`` format."""

    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    yy, xx = np.mgrid[0:size, 0:size]
    x = xx / (size - 1)
    y = yy / (size - 1)

    rng = np.random.default_rng(20210720)
    terrain = 0.50 + 0.10 * np.sin(7 * x) + 0.08 * np.cos(6 * y) + rng.normal(0, 0.015, (size, size))
    urban = (_gaussian_blob(x, y, 0.55, 0.48, 0.23, 0.17) > 0.33)
    river = np.abs(y - (0.58 + 0.07 * np.sin(9 * x))) < 0.028
    lakes = _gaussian_blob(x, y, 0.25, 0.72, 0.06, 0.035) > 0.35
    before_water = river | lakes

    flood_plain = _gaussian_blob(x, y, 0.58, 0.55, 0.22, 0.12) > 0.33
    lowland_pool = _gaussian_blob(x, y, 0.73, 0.39, 0.12, 0.08) > 0.42
    after_water = before_water | (flood_plain & (terrain < 0.60)) | lowland_pool

    def bands(water: np.ndarray, post_event: bool) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        green = 0.34 + 0.18 * terrain + rng.normal(0, 0.015, (size, size))
        nir = 0.46 + 0.22 * terrain + rng.normal(0, 0.015, (size, size))
        swir = 0.38 + 0.18 * terrain + rng.normal(0, 0.015, (size, size))
        green[urban] += 0.04
        swir[urban] += 0.06
        if post_event:
            green += 0.015
        green[water] = 0.47 + rng.normal(0, 0.012, int(water.sum()))
        nir[water] = 0.11 + rng.normal(0, 0.010, int(water.sum()))
        swir[water] = 0.08 + rng.normal(0, 0.010, int(water.sum()))
        return tuple(np.clip(arr, 0.01, 0.98).astype(np.float32) for arr in (green, nir, swir))

    before_green, before_nir, before_swir = bands(before_water, post_event=False)
    after_green, after_nir, after_swir = bands(after_water, post_event=True)
    before_rgb = _make_rgb(before_green, before_nir, before_swir, before_water)
    after_rgb = _make_rgb(after_green, after_nir, after_swir, after_water)

    pixel_area_m2 = 100.0
    metadata = {
        "case_name": "Zhengzhou 2021 flood demo tile",
        "event": "2021 Henan Zhengzhou extreme rainfall flood",
        "aoi": "Synthetic 5.12 km x 5.12 km tile centered near Zhengzhou, China",
        "center_lat": 34.75,
        "center_lon": 113.65,
        "before_date": "2021-07-13",
        "after_date": "2021-07-28",
        "source": "Demo arrays matching Sentinel-2 L2A band semantics; replace with Copernicus/GEE export for final submission",
        "sensor": "Sentinel-2 L2A compatible schema",
        "pixel_size_m": 10,
        "pixel_area_m2": pixel_area_m2,
        "aoi_area_km2": round(size * size * pixel_area_m2 / 1_000_000.0, 4),
        "cloud_policy": "Low-cloud scene selection required for real data; SCL cloud/shadow masking recommended",
        "limitations": [
            "当前样例是可运行演示数据，不替代最终真实 Sentinel-2 下载结果",
            "阈值法可能受云、阴影、建筑物高反射和泥沙水体影响",
            "最终提交应替换为 Copernicus Data Space 或 Google Earth Engine 导出的真实影像",
        ],
    }

    npz_path = output / "zhengzhou_2021_flood_demo.npz"
    np.savez_compressed(
        npz_path,
        before_green=before_green,
        before_nir=before_nir,
        before_swir=before_swir,
        after_green=after_green,
        after_nir=after_nir,
        after_swir=after_swir,
        before_rgb=before_rgb,
        after_rgb=after_rgb,
        metadata_json=json.dumps(metadata, ensure_ascii=False),
    )

    preview_dir = output / "zhengzhou_2021_flood_demo_preview"
    preview_dir.mkdir(exist_ok=True)
    Image.fromarray(before_rgb).save(preview_dir / "before_rgb.png")
    Image.fromarray(after_rgb).save(preview_dir / "after_rgb.png")
    (preview_dir / "metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    return npz_path
