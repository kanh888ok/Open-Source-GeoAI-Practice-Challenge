# ModelScope Listing Copy

Use this text when creating the ModelScope project pages.

## Title

GeoFlood-AI: Open-source flood change detection and reporting

## Short Summary

GeoFlood-AI is a reproducible Notebook and interactive Studio demo for flood-change detection from before/after Sentinel-2-compatible bands. It outputs change maps, water-area statistics, method comparison, and an automatic report.

## Full Description

GeoFlood-AI is built for the Open Source GeoAI Practice Challenge. It demonstrates how papers, satellite products, and remote-sensing workflows can be turned into reusable open-source artifacts.

The project includes:

- A reproducible Notebook workflow.
- A Gradio / ModelScope Studio application.
- NDWI, MNDWI, and Otsu water detection.
- Before/after water-change mapping.
- New-water area estimation.
- Threshold-sensitivity comparison.
- Severity classification and automatic reporting.
- A lightweight `.npz` format for deployment without GDAL.
- PNG/JSON fallback assets for review.
- Public Sentinel-2 metadata from Copernicus and Earth Search STAC.
- Google Earth Engine export instructions for replacing demo data with real Sentinel-2 bands.

The bundled case runs immediately and is designed to be replaced or supplemented with real Sentinel-2 L2A exports.

## Tags

GeoAI, remote sensing, Sentinel-2, flood detection, disaster response, NDWI, MNDWI, open source, ModelScope Studio, reproducible notebook

## Suggested Cover Image

Use:

```text
assets/demo/geoflood_demo_contact_sheet.png
```

## Required Links

- Notebook: <https://modelscope.cn/studios/jackwangchen/GeoFlood-AI/file/view/master/notebooks/GeoFlood_AI_Reproducible_Workflow.ipynb>
- Studio: <https://modelscope.cn/studios/jackwangchen/GeoFlood-AI>
- Repository: <https://modelscope.cn/studios/jackwangchen/GeoFlood-AI/files>
- Documentation: <https://modelscope.cn/studios/jackwangchen/GeoFlood-AI/file/view/master/README.md>

## Run Command

```bash
python app.py
```

## Environment

Use `requirements.txt` for Studio. Use `requirements-notebook.txt` only for Notebook environments that need real GeoTIFF/COG processing.
