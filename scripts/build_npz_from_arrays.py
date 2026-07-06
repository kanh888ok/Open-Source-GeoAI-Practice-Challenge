"""Build a Studio-ready .npz from exported Sentinel-2 band arrays.

Expected input directory:

before_green.npy
before_nir.npy
before_swir.npy
before_red.npy        optional, for RGB preview
before_blue.npy       optional, for RGB preview
after_green.npy
after_nir.npy
after_swir.npy
after_red.npy         optional, for RGB preview
after_blue.npy        optional, for RGB preview
metadata.json         optional

This script is intentionally array-based so it can run without GDAL/Rasterio
after bands have been exported from Google Earth Engine or another GIS tool.
"""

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


def load_required(root: Path, name: str) -> np.ndarray:
    path = root / f"{name}.npy"
    if not path.exists():
        raise FileNotFoundError(f"Missing required array: {path}")
    return np.load(path)


def load_rgb(root: Path, prefix: str, green: np.ndarray, nir: np.ndarray, swir: np.ndarray) -> np.ndarray:
    red_path = root / f"{prefix}_red.npy"
    blue_path = root / f"{prefix}_blue.npy"
    red = np.load(red_path) if red_path.exists() else nir
    blue = np.load(blue_path) if blue_path.exists() else green
    return build_rgb_from_bands(red, green, blue)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", required=True, help="Directory with .npy band arrays")
    parser.add_argument("--output", required=True, help="Output .npz path")
    parser.add_argument("--case-name", default="Real Sentinel-2 flood case")
    parser.add_argument("--pixel-size-m", type=float, default=10.0)
    args = parser.parse_args()

    root = Path(args.input_dir)
    before_green = load_required(root, "before_green")
    before_nir = load_required(root, "before_nir")
    before_swir = load_required(root, "before_swir")
    after_green = load_required(root, "after_green")
    after_nir = load_required(root, "after_nir")
    after_swir = load_required(root, "after_swir")

    metadata_path = root / "metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8")) if metadata_path.exists() else {}
    metadata.setdefault("case_name", args.case_name)
    metadata.setdefault("pixel_size_m", args.pixel_size_m)
    metadata.setdefault("pixel_area_m2", args.pixel_size_m * args.pixel_size_m)
    metadata.setdefault("aoi_area_km2", before_green.size * args.pixel_size_m * args.pixel_size_m / 1_000_000.0)
    metadata.setdefault("source", "User-provided Sentinel-2-compatible exported arrays")
    metadata.setdefault("limitations", ["请确认灾前灾后影像已经配准、裁剪到相同范围，并完成必要云处理"])

    before_rgb = load_rgb(root, "before", before_green, before_nir, before_swir)
    after_rgb = load_rgb(root, "after", after_green, after_nir, after_swir)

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
    )
    print(f"Studio .npz written to: {output}")


if __name__ == "__main__":
    main()
