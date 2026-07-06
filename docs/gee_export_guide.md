# Google Earth Engine Export Guide

This guide describes the fallback path for replacing the bundled demo data with real Sentinel-2 L2A arrays.

## Dataset

Use:

```text
COPERNICUS/S2_SR_HARMONIZED
```

Reference:

<https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED>

The catalog documents that `B3` is Green, `B8` is NIR, `B11` is SWIR 1, and `SCL` is the scene classification layer. It also documents the surface-reflectance scale factor.

## Zhengzhou AOI

Initial point:

```text
lat: 34.75
lon: 113.65
```

Initial bounding box:

```text
[113.55, 34.65, 113.75, 34.85]
```

## Search Windows

Before flood:

```text
2021-07-01 to 2021-07-16
```

After flood:

```text
2021-07-24 to 2021-08-10
```

Sort by:

```text
CLOUDY_PIXEL_PERCENTAGE
```

## Bands

Export these bands:

| Output name | Sentinel-2 band |
|---|---|
| green | B3 |
| red | B4 |
| nir | B8 |
| swir | B11 |
| scl | SCL, optional |

## Earth Engine JavaScript Sketch

```javascript
var aoi = ee.Geometry.Rectangle([113.55, 34.65, 113.75, 34.85]);
var collection = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
  .filterBounds(aoi)
  .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 40));

var before = collection
  .filterDate('2021-07-01', '2021-07-16')
  .sort('CLOUDY_PIXEL_PERCENTAGE')
  .first();

var after = collection
  .filterDate('2021-07-24', '2021-08-10')
  .sort('CLOUDY_PIXEL_PERCENTAGE')
  .first();

var bands = ['B3', 'B4', 'B8', 'B11', 'SCL'];

Export.image.toDrive({
  image: before.select(bands).clip(aoi),
  description: 'geoflood_zhengzhou_before_s2_l2a',
  region: aoi,
  scale: 10,
  maxPixels: 1e9
});

Export.image.toDrive({
  image: after.select(bands).clip(aoi),
  description: 'geoflood_zhengzhou_after_s2_l2a',
  region: aoi,
  scale: 10,
  maxPixels: 1e9
});
```

## Convert To Studio `.npz`

After export, convert bands to `.npy` arrays named:

```text
before_green.npy
before_red.npy
before_nir.npy
before_swir.npy
before_blue.npy    optional
after_green.npy
after_red.npy
after_nir.npy
after_swir.npy
after_blue.npy     optional
metadata.json
```

Then run:

```bash
python scripts/build_npz_from_arrays.py --input-dir exported_arrays --output data/processed/zhengzhou_real_s2.npz --case-name "Zhengzhou 2021 Sentinel-2 real case"
```

Finally run:

```bash
python app.py
```

The Studio case dropdown will include the new `.npz`.
