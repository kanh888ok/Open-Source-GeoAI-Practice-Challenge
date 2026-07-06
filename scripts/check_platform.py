"""Local/platform dependency check for GeoFlood-AI.

Run this in ModelScope Notebook and paste the output into platform_check.md.
"""

from __future__ import annotations

import importlib
import json
import tempfile
from pathlib import Path


PACKAGES = [
    ("numpy", "numpy"),
    ("PIL", "Pillow"),
    ("matplotlib", "matplotlib"),
    ("gradio", "gradio"),
    ("skimage", "scikit-image"),
    ("rasterio", "rasterio"),
    ("osgeo.gdal", "gdal"),
    ("geopandas", "geopandas"),
    ("folium", "folium"),
]


def check_import(module_name: str, package_name: str) -> dict[str, str | bool]:
    try:
        module = importlib.import_module(module_name)
        version = getattr(module, "__version__", "available")
        return {"package": package_name, "module": module_name, "available": True, "version": str(version)}
    except Exception as exc:
        return {
            "package": package_name,
            "module": module_name,
            "available": False,
            "error": f"{type(exc).__name__}: {exc}",
        }


def check_file_io() -> dict[str, bool | str]:
    temp = Path(tempfile.mkdtemp(prefix="geoflood_platform_"))
    image_ok = False
    json_ok = False
    try:
        import numpy as np
        from PIL import Image

        Image.fromarray(np.zeros((16, 16, 3), dtype=np.uint8)).save(temp / "test.png")
        image_ok = (temp / "test.png").exists()
        (temp / "test.json").write_text(json.dumps({"ok": True}), encoding="utf-8")
        json_ok = (temp / "test.json").exists()
    except Exception as exc:
        return {"image_write": image_ok, "json_write": json_ok, "error": f"{type(exc).__name__}: {exc}"}
    return {"image_write": image_ok, "json_write": json_ok, "temp_dir": str(temp)}


def main() -> None:
    results = {
        "imports": [check_import(module, package) for module, package in PACKAGES],
        "file_io": check_file_io(),
    }
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
