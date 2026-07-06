"""Build a real Sentinel-2 Studio .npz from Earth Search COG assets.

This script reads small windows from public Sentinel-2 L2A COGs listed in
docs/earth_search_inventory.json. It requires rasterio/GDAL but does not
require Copernicus or Google Earth Engine authentication.
"""

from __future__ import annotations

from pathlib import Path
import argparse
import json
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from geoflood.export import build_rgb_from_bands, write_studio_npz


def pick_candidates(inventory: dict, preferred_tile: str | None = None) -> tuple[dict, dict]:
    windows = {window["label"]: window for window in inventory["windows"]}
    before_candidates = windows["before"]["candidates"]
    after_candidates = windows["after"]["candidates"]

    if preferred_tile is None:
        before_tiles = {item.get("mgrs_tile") for item in before_candidates}
        after_tiles = {item.get("mgrs_tile") for item in after_candidates}
        common_tiles = [tile for tile in before_tiles & after_tiles if tile]
        preferred_tile = sorted(common_tiles)[0] if common_tiles else None

    def rank(item: dict) -> tuple[int, float]:
        tile_penalty = 0 if preferred_tile and item.get("mgrs_tile") == preferred_tile else 1
        cloud = item.get("cloud_cover")
        return tile_penalty, float(cloud if cloud is not None else 999)

    return sorted(before_candidates, key=rank)[0], sorted(after_candidates, key=rank)[0]


def read_center_window(url: str, width: int, height: int, target_size: int) -> tuple[np.ndarray, dict]:
    import rasterio
    from rasterio.windows import Window

    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR"):
        with rasterio.open(url) as dataset:
            col_off = max(0, int((dataset.width - width) / 2))
            row_off = max(0, int((dataset.height - height) / 2))
            window = Window(col_off, row_off, min(width, dataset.width), min(height, dataset.height))
            out_shape = (target_size, target_size)
            data = dataset.read(1, window=window, out_shape=out_shape, masked=True)
            arr = data.filled(0).astype(np.float32)
            transform = dataset.window_transform(window)
            pixel_width = abs(transform.a) * (window.width / target_size)
            pixel_height = abs(transform.e) * (window.height / target_size)
            meta = {
                "crs": str(dataset.crs),
                "source_width": dataset.width,
                "source_height": dataset.height,
                "window_col_off": float(window.col_off),
                "window_row_off": float(window.row_off),
                "window_width": float(window.width),
                "window_height": float(window.height),
                "pixel_width_m": float(pixel_width),
                "pixel_height_m": float(pixel_height),
            }
    return arr, meta


def read_candidate(candidate: dict, window_size: int, target_size: int) -> tuple[dict[str, np.ndarray], dict]:
    assets = candidate["assets"]
    bands = {}
    metadata = {}
    for band_name, asset_name in [
        ("green", "green"),
        ("red", "red"),
        ("nir", "nir"),
        ("swir", "swir16"),
        ("scl", "scl"),
    ]:
        if asset_name not in assets:
            continue
        arr, meta = read_center_window(assets[asset_name], window_size, window_size, target_size)
        bands[band_name] = arr
        metadata[f"{band_name}_read"] = meta
    return bands, metadata


def scl_valid_mask(scl: np.ndarray | None) -> np.ndarray | None:
    """Return valid-data mask from Sentinel-2 SCL, excluding cloud/shadow/snow."""

    if scl is None:
        return None
    # SCL classes: 0 no data, 1 saturated/defective, 2 dark area, 3 cloud
    # shadow, 8 medium cloud, 9 high cloud, 10 cirrus, 11 snow/ice.
    invalid = {0, 1, 3, 8, 9, 10, 11}
    mask = np.ones(scl.shape, dtype=bool)
    for value in invalid:
        mask &= scl.astype(np.int16) != value
    return mask


def scale_reflectance(arr: np.ndarray) -> np.ndarray:
    # Sentinel-2 L2A COG reflectance bands are scaled integers. Keep values in a
    # stable 0..1 range for index computation.
    if np.nanmax(arr) > 10:
        return np.clip(arr / 10000.0, 0, 1).astype(np.float32)
    return np.clip(arr, 0, 1).astype(np.float32)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--inventory", default=str(ROOT / "docs" / "earth_search_inventory.json"))
    parser.add_argument("--output", default=str(ROOT / "data" / "processed" / "zhengzhou_2021_real_earth_search.npz"))
    parser.add_argument("--preferred-tile", default=None)
    parser.add_argument("--window-size", type=int, default=768)
    parser.add_argument("--target-size", type=int, default=512)
    args = parser.parse_args()

    inventory = json.loads(Path(args.inventory).read_text(encoding="utf-8"))
    before, after = pick_candidates(inventory, args.preferred_tile)
    before_bands, before_read_meta = read_candidate(before, args.window_size, args.target_size)
    after_bands, after_read_meta = read_candidate(after, args.window_size, args.target_size)

    required = ["green", "red", "nir", "swir"]
    for label, bands in [("before", before_bands), ("after", after_bands)]:
        missing = [band for band in required if band not in bands]
        if missing:
            raise ValueError(f"{label} candidate missing required bands: {missing}")

    before_green = scale_reflectance(before_bands["green"])
    before_red = scale_reflectance(before_bands["red"])
    before_nir = scale_reflectance(before_bands["nir"])
    before_swir = scale_reflectance(before_bands["swir"])
    after_green = scale_reflectance(after_bands["green"])
    after_red = scale_reflectance(after_bands["red"])
    after_nir = scale_reflectance(after_bands["nir"])
    after_swir = scale_reflectance(after_bands["swir"])

    before_rgb = build_rgb_from_bands(before_red, before_green, before_nir)
    after_rgb = build_rgb_from_bands(after_red, after_green, after_nir)

    pixel_width = after_read_meta["green_read"]["pixel_width_m"]
    pixel_height = after_read_meta["green_read"]["pixel_height_m"]
    pixel_area_m2 = pixel_width * pixel_height
    metadata = {
        "case_name": "Zhengzhou 2021 real Sentinel-2 Earth Search COG",
        "event": "2021 Henan Zhengzhou extreme rainfall flood",
        "aoi": "Center-window crop from public Sentinel-2 L2A COG tiles intersecting Zhengzhou search bbox",
        "before_date": before["datetime"],
        "after_date": after["datetime"],
        "before_product": before["id"],
        "after_product": after["id"],
        "before_cloud_cover": before.get("cloud_cover"),
        "after_cloud_cover": after.get("cloud_cover"),
        "before_mgrs_tile": before.get("mgrs_tile"),
        "after_mgrs_tile": after.get("mgrs_tile"),
        "source": "Element84 Earth Search STAC public Sentinel-2 L2A COG assets",
        "pixel_size_m": round(float((pixel_width + pixel_height) / 2), 4),
        "pixel_area_m2": round(float(pixel_area_m2), 4),
        "aoi_area_km2": round(args.target_size * args.target_size * pixel_area_m2 / 1_000_000.0, 4),
        "read_metadata": {"before": before_read_meta, "after": after_read_meta},
        "has_scl_mask": "scl" in before_bands and "scl" in after_bands,
        "limitations": [
            "This real-data case uses a center-window crop from public COG tiles, not a hand-drawn flood AOI.",
            "The pre-flood scene is selected from an expanded pre-event window to reduce cloud cover; this improves data quality but increases the time gap before the flood event.",
            "SCL cloud/shadow masking is included where available; residual cloud, haze, shadows, and urban spectral confusion may remain.",
        ],
    }

    extra_arrays = {}
    if "scl" in before_bands:
        extra_arrays["before_scl"] = before_bands["scl"].astype(np.int16)
        mask = scl_valid_mask(before_bands["scl"])
        if mask is not None:
            extra_arrays["before_valid_mask"] = mask
    if "scl" in after_bands:
        extra_arrays["after_scl"] = after_bands["scl"].astype(np.int16)
        mask = scl_valid_mask(after_bands["scl"])
        if mask is not None:
            extra_arrays["after_valid_mask"] = mask

    output = write_studio_npz(
        args.output,
        before_green,
        before_nir,
        before_swir,
        after_green,
        after_nir,
        after_swir,
        before_rgb,
        after_rgb,
        metadata,
        extra_arrays=extra_arrays,
    )
    print(f"Real Earth Search case written to: {output}")
    print(f"Before: {before['id']} cloud={before.get('cloud_cover')}")
    print(f"After: {after['id']} cloud={after.get('cloud_cover')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
