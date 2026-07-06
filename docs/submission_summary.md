# Submission Summary

## Project Title

GeoFlood-AI: Open-source flood change detection and reporting for disaster response

## Short Description

GeoFlood-AI is an open-source GeoAI artifact that turns before/after Sentinel-2-compatible bands into flood-change maps, water-expansion statistics, method-comparison tables, and a concise analysis report. It provides both a reproducible Notebook workflow and an interactive Gradio / ModelScope Studio application.

## English Abstract

GeoFlood-AI supports practical flood-response remote sensing by combining a reproducible geospatial workflow with an interactive web demo. The project computes NDWI, MNDWI, and Otsu-threshold water masks from before/after Sentinel-2-compatible bands, detects newly observed water, estimates changed area, visualizes unchanged/new/receded water classes, compares threshold sensitivity, and generates a reviewer-friendly report. The implementation includes a GDAL-free `.npz` deployment format, PNG/JSON fallback assets, public Sentinel-2 STAC metadata, and conversion scripts for replacing the demo data with real Copernicus or Google Earth Engine exports.

## Key Contributions

- Reproducible Notebook workflow for inspection and extension.
- ModelScope Studio / Gradio app for interactive demonstration.
- GDAL-free `.npz` format for stable deployment.
- PNG + JSON fallback assets for zero-dependency review.
- Real-data search routes through Copernicus Data Space, Google Earth Engine, and Element84 Earth Search STAC.
- NDWI, MNDWI, and Otsu method comparison.
- Area statistics, sensitivity warning, severity classification, and automatic report.
- Release checklist, completion audit, tests, and submission package generation.

## Demo Case

- Event focus: 2021 Henan Zhengzhou extreme rainfall flood.
- Demo data: Sentinel-2-compatible synthetic arrays for immediate execution.
- Real data: public Sentinel-2 L2A Earth Search COG crop packaged as `data/processed/zhengzhou_2021_real_earth_search.npz`.
- Real reference: public Sentinel-2 L2A STAC thumbnail assets downloaded from Earth Search.
- Cloud handling: real case uses low-cloud before/after candidates and stores SCL masks; invalid cloud/shadow pixels are excluded from statistics.
- Real-data replacement: export bands from Copernicus or Google Earth Engine, then convert with `scripts/build_npz_from_arrays.py`.

## Links To Fill Before Submission

- ModelScope Notebook: <https://modelscope.cn/studios/jackwangchen/GeoFlood-AI/file/view/master/notebooks/GeoFlood_AI_Reproducible_Workflow.ipynb>
- ModelScope Studio: <https://modelscope.cn/studios/jackwangchen/GeoFlood-AI>
- Code repository: <https://modelscope.cn/studios/jackwangchen/GeoFlood-AI/files>
- Demo video: not required yet; script is available at `docs/demo_video_script.md`.

## Final Checklist

- Notebook runs end-to-end.
- Studio loads the built-in case.
- Studio accepts uploaded `.npz` cases.
- README and method documentation are complete.
- Data inventory and real-data routes are documented.
- License is included.
- Demo contact sheet and offline report are prepared.
- Demo video script and screenshot checklist are prepared.
- Submission package is generated.
- ModelScope links are tested after publishing.

## Current Local Verification

Run:

```bash
python scripts/submission_check.py
```

Verified locally:

- Required files exist.
- Notebook JSON is valid.
- Demo `.npz` generation works.
- Fallback PNG/JSON export works.
- Static demo contact sheet generation works.
- Earth Search STAC inventory generation works.
- Real STAC reference thumbnail download works.
- Submission zip package generation works.
- Tests pass.
- Studio is available at `http://127.0.0.1:7860`.
