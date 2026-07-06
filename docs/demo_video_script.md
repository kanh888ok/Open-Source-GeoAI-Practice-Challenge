# Demo Video Script

Target length: 3 to 5 minutes.

## 0:00-0:20 Opening

Show `assets/demo/geoflood_demo_contact_sheet.png`.

Narration:

GeoFlood-AI is an open-source GeoAI artifact for flood-change detection and reporting. It provides both a reproducible Notebook and an interactive ModelScope Studio application.

## 0:20-1:10 Problem And Data

Show `docs/data_inventory.md` and `docs/earth_search_inventory.json`.

Narration:

The example focuses on the 2021 Zhengzhou extreme rainfall event. The project includes a runnable demo case and a real Sentinel-2 L2A Earth Search COG case. The real case uses low-cloud before/after candidates and SCL masks, while documenting the temporal tradeoff in the pre-event image.

## 1:10-2:10 Notebook Workflow

Show `notebooks/GeoFlood_AI_Reproducible_Workflow.ipynb`.

Narration:

The Notebook reads Studio-ready arrays, computes NDWI and MNDWI, applies Otsu and fixed thresholds, detects new water, estimates area, compares methods, and exports assets for the Studio demo.

## 2:10-3:20 Studio Demo

Open local or ModelScope Studio.

Steps:

1. Select `Zhengzhou 2021 real Sentinel-2 Earth Search COG`.
2. Run `MNDWI + Otsu`.
3. Show before image, after image, and change map.
4. Show method sensitivity table.
5. Show automatic report.
6. Download result package.

Narration:

The Studio app supports built-in cases and uploaded `.npz` cases, so reviewers can inspect the bundled example and users can test their own exported Sentinel-2 arrays.

## 3:20-4:20 Open-source Reuse

Show `README.md`, `docs/gee_export_guide.md`, and `scripts/build_npz_from_arrays.py`.

Narration:

The repository documents Copernicus, Google Earth Engine, and Earth Search data routes. It includes conversion scripts, fallback assets, tests, and a submission-readiness check.

## 4:20-5:00 Closing

Show `python scripts/submission_check.py`.

Narration:

GeoFlood-AI emphasizes reproducibility, deployability, and practical reuse. The current version includes a real open-data Sentinel-2 path, while also documenting cloud limitations and recommended next steps for lower-cloud AOI-specific exports.
