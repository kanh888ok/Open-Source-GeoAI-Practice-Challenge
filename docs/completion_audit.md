# Completion Audit

This file records the evidence for the planned GeoFlood-AI deliverables.

## Competition Requirements

Source: local `要求.txt`.

Required competition direction:

- Runnable GeoAI artifact
- Inspectable, reusable, extendable open-source contribution
- ModelScope Notebook and/or ModelScope Studio
- Documentation for reviewers

Implemented local evidence:

- Notebook: `notebooks/GeoFlood_AI_Reproducible_Workflow.ipynb`
- Studio app: `app.py`
- Open-source package: `src/geoflood`
- Documentation: `README.md`, `docs/*.md`, `platform_check.md`
- License: `LICENSE`
- Submission package: `dist/geoflood_ai_submission_package.zip`

## Plan Requirement Audit

| Requirement | Evidence | Status |
|---|---|---|
| Notebook workflow | `notebooks/GeoFlood_AI_Reproducible_Workflow.ipynb` | Complete locally |
| Studio app | `app.py`, verified HTTP 200 at local `127.0.0.1:7860` | Complete locally |
| Built-in demo case | `data/processed/zhengzhou_2021_flood_demo.npz` | Complete |
| Uploaded `.npz` case support | `app.py`, `tests/test_core.py` | Complete |
| NDWI / MNDWI / Otsu | `src/geoflood/core.py` | Complete |
| Area statistics | `src/geoflood/core.py`, generated reports | Complete |
| Severity rule | `classify_flood_severity` in `src/geoflood/core.py` | Complete |
| Automatic report | `build_report` in `src/geoflood/core.py` | Complete |
| PNG + JSON fallback | `scripts/export_fallback_assets.py`, `data/fallback/*` | Complete |
| Static demo assets | `scripts/generate_demo_assets.py`, `assets/demo/*` | Complete |
| Copernicus candidate search | `scripts/search_copernicus_products.py`, `docs/data_inventory.md` | Complete |
| Earth Search STAC inventory | `scripts/search_earth_search_stac.py`, `docs/earth_search_inventory.json` | Complete |
| Real STAC reference thumbnails | `scripts/download_stac_reference_assets.py`, `data/real_reference/*` | Complete |
| Real Sentinel-2 COG `.npz` case | `scripts/build_npz_from_earth_search_cogs.py`, `data/processed/zhengzhou_2021_real_earth_search.npz` | Complete |
| GEE export guide | `docs/gee_export_guide.md` | Complete |
| Submission package | `scripts/create_submission_package.py`, `dist/geoflood_ai_submission_package.zip` | Complete |
| Submission readiness check | `scripts/submission_check.py` | Complete |
| Automated tests | `tests/test_core.py`, `python -m pytest tests -q` | Complete |
| Demo video script | `docs/demo_video_script.md` | Complete |
| Screenshot checklist | `docs/screenshot_checklist.md` | Complete |

## Real Data Status

The project includes three real-data routes:

1. Copernicus Data Space metadata search.
2. Google Earth Engine export guide.
3. Element84 Earth Search STAC metadata search.

Current public STAC finding for Zhengzhou:

- Before window has low-cloud Sentinel-2 L2A candidates after expanding the pre-event window to start on `2021-06-01`.
- After window has low-cloud candidates on `2021-07-26` and `2021-07-31`.

The project now contains two runnable cases:

- `data/processed/zhengzhou_2021_flood_demo.npz`: controlled Sentinel-2-compatible demo case for immediate execution.
- `data/processed/zhengzhou_2021_real_earth_search.npz`: real Sentinel-2 L2A COG crop from Element84 Earth Search public assets.

The real case improves scientific grounding and now uses low-cloud before/after candidates from the same MGRS tile. The tradeoff is temporal distance: the pre-event low-cloud image is `2021-06-11`, farther from the `2021-07-17` to `2021-07-23` rainfall window than the cloudy July alternatives.

## External Actions Not Fully Automatable Here

These actions require the user's authenticated accounts or web UI publishing rights:

- A runnable Studio has been published on ModelScope: <https://modelscope.cn/studios/jackwangchen/GeoFlood-AI>.
- The reproducible Notebook file is available in the published repository: <https://modelscope.cn/studios/jackwangchen/GeoFlood-AI/file/view/master/notebooks/GeoFlood_AI_Reproducible_Workflow.ipynb>.
- Creating a separate cloud-hosted ModelScope Notebook runtime still requires the user's cloud-account authorization.
- Run platform checks inside the user's ModelScope Notebook workspace.
- Export final Sentinel-2 arrays from Google Earth Engine if using GEE.
- Download authenticated Copernicus products if using Copernicus Data Space.

Local mitigation already provided:

- STAC and Copernicus metadata scripts.
- Real Sentinel-2 STAC thumbnail reference download.
- GEE export instructions.
- `.npy` to `.npz` conversion script.
- Demo `.npz` that lets reviewers run the app immediately.
- PNG + JSON fallback assets.
- Release checklist.

## Final Local Verification Command

```bash
python scripts/submission_check.py
```

Expected result:

```text
Submission check passed.
```
