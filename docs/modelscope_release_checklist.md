# ModelScope Release Checklist

Use this checklist before final submission.

## Notebook

- Upload `notebooks/GeoFlood_AI_Reproducible_Workflow.ipynb`.
- Run all cells from top to bottom.
- Confirm it produces before RGB, after RGB, change map, statistics, method comparison, and report.
- Run `scripts/check_platform.py` and paste ModelScope results into `platform_check.md`.

## Studio

- Use `app.py` as the entrypoint.
- Use `requirements.txt` for the Studio environment.
- Confirm the built-in case appears in the dropdown.
- Confirm an uploaded `.npz` case can be analyzed.
- Confirm the result package can be downloaded.

## Data

- Keep the demo `.npz` so reviewers can run immediately.
- Add real Sentinel-2 `.npz` after GEE/Copernicus export.
- Keep PNG+JSON fallback assets under `data/fallback`.
- Make sure `docs/data_inventory.md` records product IDs, dates, AOI, and limitations.
- Review `docs/completion_audit.md` before submission to confirm which external account actions remain.
- Use `docs/modelscope_listing.md` for copy-paste listing text.
- Use `assets/report/geoflood_offline_report.html` as a standalone reviewer report.
- Use `docs/demo_video_script.md` and `docs/screenshot_checklist.md` to prepare visual submission material.

## Submission Page

Fill these fields:

- Project title: `GeoFlood-AI: Open-source flood change detection and reporting`
- Short description: use `docs/submission_summary.md`.
- Notebook link: <https://modelscope.cn/studios/jackwangchen/GeoFlood-AI/file/view/master/notebooks/GeoFlood_AI_Reproducible_Workflow.ipynb>
- Studio link: <https://modelscope.cn/studios/jackwangchen/GeoFlood-AI>
- Code repository link: <https://modelscope.cn/studios/jackwangchen/GeoFlood-AI/files>
- License: MIT
- Keywords: GeoAI, remote sensing, flood detection, Sentinel-2, open source

## Final Command

Run:

```bash
python scripts/submission_check.py
```

Submit only after it prints:

```text
Submission check passed.
```

The check also creates:

```text
dist/geoflood_ai_submission_package.zip
```
