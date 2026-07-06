# Method

GeoFlood-AI detects flood-related water expansion from before/after remote-sensing bands.

## Inputs

The Studio MVP uses `.npz` files with:

- `before_green`, `before_nir`, `before_swir`
- `after_green`, `after_nir`, `after_swir`
- `before_rgb`, `after_rgb`
- `metadata_json`

The Notebook can create the same schema from Sentinel-2 L2A GeoTIFF/COG or Google Earth Engine exports.

The current package also includes a real public COG-derived case:

```text
data/processed/zhengzhou_2021_real_earth_search.npz
```

It is built with:

```bash
python scripts/build_npz_from_earth_search_cogs.py
```

This path uses Rasterio to crop Green, Red, NIR, SWIR16, and SCL assets from Element84 Earth Search Sentinel-2 L2A COGs.

When `before_valid_mask` and `after_valid_mask` are present, GeoFlood-AI excludes invalid pixels from thresholding, water masks, area statistics, and change-ratio denominators.

If bands are already exported as `.npy`, build a Studio case with:

```bash
python scripts/build_npz_from_arrays.py --input-dir exported_arrays --output data/processed/zhengzhou_real_s2.npz --case-name "Zhengzhou 2021 Sentinel-2 real case"
```

If ModelScope Studio cannot process arrays, export review assets with:

```bash
python scripts/export_fallback_assets.py --case data/processed/zhengzhou_real_s2.npz --output data/fallback/zhengzhou_real_s2
```

## Indices

NDWI:

```text
(Green - NIR) / (Green + NIR)
```

MNDWI:

```text
(Green - SWIR) / (Green + SWIR)
```

## Thresholds

Implemented methods:

- `MNDWI + Otsu`
- `MNDWI > manual threshold`
- `NDWI > 0`
- `MNDWI > 0`

Otsu is implemented directly in `src/geoflood/core.py`, so the app does not depend on `scikit-image`.

## Change Classes

- Unchanged water: water before and after
- New water: non-water before, water after
- Receded water: water before, non-water after

Change-map colors:

- Blue: unchanged water
- Red: new water
- Yellow: receded water

## Area Calculation

For `.npz` demo cases:

```text
area_km2 = water_pixels * pixel_area_m2 / 1,000,000
```

For real projected GeoTIFF/COG workflows, pixel area must be derived from the projected transform. If CRS or resolution differ, the Notebook should reproject and resample before comparison.

## Severity Rule

```python
def classify_flood_severity(new_water_area_km2, change_ratio):
    if change_ratio < 0.01:
        return "low", "localized shallow water expansion"
    elif change_ratio < 0.05:
        return "medium", "clear water expansion that deserves attention"
    else:
        return "high", "large-scale flooding; emergency response recommended"
```

The Studio report displays localized labels and explanation text for reviewers.

## Validation

Required:

- RGB visual inspection
- NDWI/MNDWI/Otsu comparison
- Sensitivity warning if max/min new-water areas differ by more than 30%

Optional:

- Compare with NASA NRT Global Flood Products
- Compare with Copernicus EMS flood products
- Qualitatively compare with official/news reports

## Limitations

- Cloud and cloud shadow may cause missed or false detections.
- Urban materials and building shadows can be confused with water.
- Turbid flood water can reduce spectral separability.
- Fixed thresholds are scene-dependent.
- The bundled synthetic demo is for stable execution; the package also includes a real Sentinel-2 L2A Earth Search COG case.
