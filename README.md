# GeoFlood-AI

GeoFlood-AI is an open-source GeoAI practice artifact for the AP-GARSS 2026 Open Source GeoAI Practice Challenge. It provides a reproducible flood-change Notebook and an interactive ModelScope Studio demo for disaster-response remote sensing.

The project detects water expansion from before/after Sentinel-2-compatible bands, estimates newly detected water area, visualizes flood-change overlays, compares threshold methods, and generates an analysis report.

## What It Delivers

- Reproducible Notebook workflow for data preparation, NDWI/MNDWI, change detection, area statistics, validation, and export.
- ModelScope Studio / Gradio app with built-in case selection, uploaded `.npz` case analysis, threshold control, maps, statistics, report, and download.
- GDAL-free `.npz` fallback format for Studio deployment.
- PNG + JSON fallback assets for zero-dependency review.
- Real-data conversion path for exported Sentinel-2 arrays.
- Submission readiness check.

## Quick Start

```bash
python scripts/generate_sample_data.py
python app.py
```

Open the local Gradio URL printed by `app.py`.

The generated demo case is stored at:

```text
data/processed/zhengzhou_2021_flood_demo.npz
```

## Project Structure

```text
app.py                                      # ModelScope Studio / Gradio app
requirements.txt                           # Lightweight Studio dependencies
requirements-notebook.txt                  # Optional real-data Notebook dependencies
scripts/check_platform.py                  # ModelScope dependency check
scripts/generate_sample_data.py            # Creates runnable demo data
scripts/search_copernicus_products.py      # Searches Sentinel-2 candidates
scripts/search_earth_search_stac.py        # Searches public Earth Search STAC COG candidates
scripts/download_stac_reference_assets.py  # Downloads real STAC thumbnail references
scripts/build_npz_from_earth_search_cogs.py # Builds real Sentinel-2 .npz from public COG assets
scripts/build_npz_from_arrays.py           # Converts exported arrays to Studio .npz
scripts/export_fallback_assets.py          # Exports PNG + JSON fallback assets
scripts/generate_demo_assets.py            # Creates submission screenshots/assets
scripts/generate_offline_report.py         # Creates standalone reviewer HTML report
scripts/create_submission_package.py       # Builds submission zip package
scripts/submission_check.py                # Submission readiness check
src/geoflood/core.py                       # NDWI/MNDWI/Otsu/change logic
src/geoflood/export.py                     # Export helpers
src/geoflood/sample_data.py                # Sentinel-2-compatible sample case
notebooks/GeoFlood_AI_Reproducible_Workflow.ipynb
docs/data_inventory.md
docs/earth_search_inventory.json
docs/gee_export_guide.md
docs/method.md
docs/modelscope_release_checklist.md
docs/completion_audit.md
docs/modelscope_listing.md
docs/demo_video_script.md
docs/screenshot_checklist.md
docs/submission_summary.md
platform_check.md
```

## Detection Methods

GeoFlood-AI implements:

- NDWI: `(Green - NIR) / (Green + NIR)`
- MNDWI: `(Green - SWIR) / (Green + SWIR)`
- Otsu automatic thresholding

Default method:

- `MNDWI + Otsu`

Comparison methods:

- `NDWI > 0`
- `MNDWI > 0`

## Data Plan

The repository includes both a bundled demo case and a real Sentinel-2 L2A Earth Search COG case. The demo case guarantees immediate execution; the real case improves scientific grounding and documents the open-data path.

Primary data route:

- Copernicus Data Space: <https://dataspace.copernicus.eu/>
- Google Earth Engine Sentinel-2 L2A fallback: <https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED>
- Earth Search STAC fallback: <https://earth-search.aws.element84.com/v1>

Primary event:

- 2021 Henan Zhengzhou extreme rainfall flood
- Center: approximately `34.75 N, 113.65 E`
- Before window: `2021-07-01` to `2021-07-16`
- After window: `2021-07-24` to `2021-08-10`

See `docs/data_inventory.md` for candidate product IDs and fallback cases.

To refresh public STAC metadata:

```bash
python scripts/search_earth_search_stac.py
python scripts/download_stac_reference_assets.py
python scripts/build_npz_from_earth_search_cogs.py
```

Generated real case:

```text
data/processed/zhengzhou_2021_real_earth_search.npz
```

To replace the demo data after exporting real bands:

```bash
python scripts/build_npz_from_arrays.py --input-dir exported_arrays --output data/processed/zhengzhou_real_s2.npz --case-name "Zhengzhou 2021 Sentinel-2 real case"
```

For the zero-dependency fallback package:

```bash
python scripts/export_fallback_assets.py --case data/processed/zhengzhou_real_s2.npz --output data/fallback/zhengzhou_real_s2
```

## Severity Rule

The app uses this fixed rule:

```python
def classify_flood_severity(new_water_area_km2, change_ratio):
    if change_ratio < 0.01:
        return "low", "localized shallow water expansion"
    elif change_ratio < 0.05:
        return "medium", "clear water expansion that deserves attention"
    else:
        return "high", "large-scale flooding; emergency response recommended"
```

The production report uses Chinese labels in the generated analysis text.

## Validation

Required validation outputs:

- Visual inspection of RGB and change overlay
- Method comparison between `NDWI > 0`, `MNDWI > 0`, and `MNDWI + Otsu`
- Sensitivity warning if method area difference exceeds 30%
- Limitation note covering cloud, shadow, urban reflections, turbid water, and threshold uncertainty

Optional external references:

- NASA NRT Global Flood Products: <https://www.earthdata.nasa.gov/data/instruments/viirs/near-real-time-data/nrt-global-flood-products>
- Copernicus Emergency Management Service, if event products are available
- Official/news disaster area reports as qualitative references

## ModelScope Deployment Notes

1. Upload this repository to ModelScope.
2. Use `app.py` as the Studio entrypoint.
3. Use `requirements.txt` for Studio.
4. Use `requirements-notebook.txt` only in a Notebook environment prepared for real GeoTIFF/COG processing.
5. Run `scripts/check_platform.py` in ModelScope Notebook and update `platform_check.md`.
6. If Rasterio/GDAL are unavailable, use `.npz` or PNG + JSON mode for Studio.
7. Keep the Notebook as the complete reproducible workflow and Studio as the interactive demo.

## Current MVP Status

Implemented:

- Runnable Sentinel-2-compatible Zhengzhou flood demo case
- `.npz` Studio data format
- Uploaded `.npz` case analysis
- Gradio app
- NDWI/MNDWI/Otsu methods
- Area statistics
- Severity classification
- Automatic Chinese report
- Downloadable result package
- PNG + JSON fallback assets
- Static demo contact sheet under `assets/demo`
- Offline reviewer report under `assets/report`
- Submission readiness check
- Zip package generation under `dist`

Current published status:

- ModelScope Studio is published and running.
- The repository includes a linked reproducible Notebook file.
- A real Sentinel-2 L2A Earth Search COG case is included alongside the synthetic demo case.

Optional future improvements:

- Run `scripts/check_platform.py` inside a ModelScope Notebook instance after cloud-account authorization.
- Add a hand-selected lower-cloud AOI export from Google Earth Engine or Copernicus.
- Capture a final demo video if the submission form requests one.

## Submission Readiness Check

```bash
python scripts/submission_check.py
```

The check verifies required files, Notebook JSON, demo data, fallback assets, sample generation, and tests.

To build the upload package directly:

```bash
python scripts/create_submission_package.py
```

## License

MIT License. See `LICENSE`.
