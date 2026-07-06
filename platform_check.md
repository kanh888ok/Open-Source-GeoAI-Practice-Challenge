# Platform Check

This file records the Day 1 ModelScope Notebook and Studio capability check.

## Local Check on Development Machine

Run:

```bash
python scripts/check_platform.py
```

Current local status should be treated as a development reference only. The final submission must run the same script inside ModelScope Notebook.

Local result on 2026-07-06:

| Package | Local status |
|---|---|
| numpy | Available, version `2.5.0` |
| pillow | Available, version `12.3.0` |
| matplotlib | Available, version `3.11.0` |
| gradio | Available, version `6.19.0` |
| scikit-image | Not installed locally |
| rasterio | Not installed locally |
| gdal | Not installed locally |
| geopandas | Not installed locally |
| folium | Not installed locally |

Local file I/O:

- PNG write: passed
- JSON write: passed

Conclusion: the core `.npz` analysis path and local Studio dependencies work. Real GeoTIFF processing still needs a Notebook environment with Rasterio/GDAL or a Google Earth Engine export path.

## Required Notebook Packages

| Package | Purpose | Required for MVP | Fallback |
|---|---|---:|---|
| numpy | Array computation | Yes | None |
| pillow | PNG preview and output | Yes | None |
| matplotlib | Notebook visualization | Yes | Pillow-only previews |
| gradio | Studio app | Yes | Static screenshots only |
| scikit-image | Optional Otsu reference | No | Built-in Otsu implementation |
| rasterio | GeoTIFF/COG reading | No for Studio, yes for full real-data Notebook | Export `.npz` with GEE or local preprocessing |
| gdal | GeoTIFF backend | No for Studio, yes for full real-data Notebook | Same as Rasterio fallback |
| geopandas | Vector AOI handling | No | Bounding-box AOI |
| folium | Interactive notebook maps | No | Static images |

## Studio Checks To Run on ModelScope

- Gradio app starts from `app.py`
- Case dropdown loads `data/processed/zhengzhou_2021_flood_demo.npz`
- Images render correctly
- Method radio buttons update results
- Threshold slider works for manual threshold mode
- Download result package returns a zip
- Upload limits tested with 5MB, 20MB, and 50MB files if custom upload is enabled later

## Decision

The implemented MVP does not require GDAL/Rasterio in Studio. Studio can compute from `.npz` arrays. Full GeoTIFF/COG processing remains in the Notebook workflow and should be run where Rasterio/GDAL are available.

## Verification Commands

```bash
python scripts/generate_sample_data.py
python scripts/export_fallback_assets.py
python -m pytest tests -q
```

Local result:

- Core tests: `3 passed`
- Studio page: HTTP 200 at `http://127.0.0.1:7860`
- Copernicus catalog search: before/after Sentinel-2 L2A candidates found for Zhengzhou AOI
