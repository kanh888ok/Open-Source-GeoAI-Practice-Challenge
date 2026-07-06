# Data Inventory

## Primary Case

- Event: 2021 Henan Zhengzhou extreme rainfall flood
- Center: Zhengzhou, China, approximately `34.75 N, 113.65 E`
- AOI for first search: bbox around `113.55,34.65,113.75,34.85`
- Target AOI for final export: about `20 km x 20 km`
- Sensor: Sentinel-2 L2A
- Bands: Green, NIR, SWIR, optional RGB and SCL
- Before window: `2021-07-01` to `2021-07-16`
- After window: `2021-07-24` to `2021-08-10`
- Cloud target: `<20%`; fallback `<40%` with limitation note

## Copernicus Data Space Candidate Products

Catalog query route:

<https://catalogue.dataspace.copernicus.eu/odata/v1/Products>

Search filter:

- Collection: `SENTINEL-2`
- Product contains: `MSIL2A`
- AOI intersects Zhengzhou bbox
- Dates in before/after windows

Initial product candidates found from the public catalog:

### Before Window

- `S2B_MSIL2A_20210701T030549_N0500_R075_T50SKD_20230131T131439.SAFE`
- `S2B_MSIL2A_20210701T030549_N0500_R075_T49SGU_20230131T131439.SAFE`
- `S2A_MSIL2A_20210706T030551_N0500_R075_T50SKD_20230204T081730.SAFE`
- `S2A_MSIL2A_20210706T030551_N0500_R075_T49SGU_20230204T081730.SAFE`
- `S2B_MSIL2A_20210711T030549_N0500_R075_T49SGU_20230203T122039.SAFE`
- `S2B_MSIL2A_20210711T030549_N0500_R075_T50SKD_20230203T122039.SAFE`

### After Window

- `S2A_MSIL2A_20210726T030551_N0500_R075_T49SGU_20230201T174906.SAFE`
- `S2A_MSIL2A_20210726T030551_N0500_R075_T50SKD_20230201T174906.SAFE`
- `S2B_MSIL2A_20210731T030549_N0500_R075_T49SGU_20230204T204445.SAFE`
- `S2B_MSIL2A_20210731T030549_N0500_R075_T50SKD_20230204T204445.SAFE`
- `S2A_MSIL2A_20210805T030551_N0500_R075_T49SGU_20230228T235337.SAFE`
- `S2A_MSIL2A_20210805T030551_N0500_R075_T50SKD_20230228T235337.SAFE`

## Google Earth Engine Fallback

Dataset:

<https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED>

Export plan:

- Filter AOI around Zhengzhou
- Filter date windows above
- Sort by `CLOUDY_PIXEL_PERCENTAGE`
- Select low-cloud before/after images
- Export Green, NIR, SWIR, RGB, and SCL bands
- Clip to 512x512 or 1024x1024 preview tile for Studio

## Current MVP Demo Data

Generated file:

```text
data/processed/zhengzhou_2021_flood_demo.npz
```

Preview files:

```text
data/processed/zhengzhou_2021_flood_demo_preview/before_rgb.png
data/processed/zhengzhou_2021_flood_demo_preview/after_rgb.png
data/processed/zhengzhou_2021_flood_demo_preview/metadata.json
```

Important note:

The demo `.npz` is a synthetic Sentinel-2-compatible case. It is included so the Studio and Notebook can run immediately. The current package also includes a real Sentinel-2 L2A Earth Search COG case for scientific grounding; future users can still replace or extend either case with Copernicus or GEE exports.

## Backup Cases

- 2023 Beijing/Hebei flood
- 2022 Pakistan flood
- NASA / Kaggle / IEEE GRSS public flood segmentation examples

Switch to a backup case if:

- Zhengzhou scenes are too cloudy
- Copernicus download is too slow
- AOI export cannot be completed within half a day

## Earth Search STAC Fallback

Public STAC endpoint:

<https://earth-search.aws.element84.com/v1>

Collection:

```text
sentinel-2-l2a
```

Refresh local inventory:

```bash
python scripts/search_earth_search_stac.py
```

Output:

```text
docs/earth_search_inventory.json
```

Download selected real Sentinel-2 reference thumbnails:

```bash
python scripts/download_stac_reference_assets.py
```

Output:

```text
data/real_reference/earth_search_zhengzhou
```

Initial Zhengzhou results after expanding the pre-event window:

- Before window: low-cloud candidates exist when using `2021-06-01` to `2021-07-16`.
- After window: candidates include low-cloud scenes around `2021-07-26` and `2021-07-31`.

Built real Studio case:

```text
data/processed/zhengzhou_2021_real_earth_search.npz
```

Selected products:

- Before: `S2B_49SGU_20210611_0_L2A`, cloud cover about `2.70%`.
- After: `S2B_49SGU_20210731_0_L2A`, cloud cover about `1.23%`.

Build command:

```bash
python scripts/build_npz_from_earth_search_cogs.py
```

## Actual Data Used In Current Package

Current package includes two runnable cases:

| Case file | Data type | Purpose |
|---|---|---|
| `data/processed/zhengzhou_2021_flood_demo.npz` | Controlled Sentinel-2-compatible synthetic arrays | Stable demo and baseline behavior |
| `data/processed/zhengzhou_2021_real_earth_search.npz` | Real Sentinel-2 L2A COG center-window crop | Scientific grounding and open-data reproducibility |

Real case details:

| Field | Value |
|---|---|
| Source | Element84 Earth Search STAC public Sentinel-2 L2A COG assets |
| Before product | `S2B_49SGU_20210611_0_L2A` |
| Before datetime | `2021-06-11T03:18:21.495000Z` |
| Before cloud cover | about `2.70%` |
| After product | `S2B_49SGU_20210731_0_L2A` |
| After datetime | `2021-07-31T03:18:22.087000Z` |
| After cloud cover | about `1.23%` |
| Bands used | Green, Red, NIR, SWIR16, SCL when available |
| Output case | `data/processed/zhengzhou_2021_real_earth_search.npz` |
| Fallback assets | `data/fallback/zhengzhou_2021_real_earth_search` |
| Demo contact sheet | `assets/demo/geoflood_demo_contact_sheet.png` |

Important limitation:

The real pre-flood scene is low-cloud after expanding the pre-event window, but it is farther from the flood event date. SCL cloud/shadow masks are included and invalid pixels are excluded from statistics. A closer-date low-cloud GEE/Copernicus export would still be ideal if available.

Use this route when metadata is enough for reviewer audit or when a COG-reading environment is available. If Rasterio/GDAL is unavailable, export bands through GEE or another GIS tool and convert arrays with `scripts/build_npz_from_arrays.py`.
