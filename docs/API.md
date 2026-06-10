# API Documentation

Base URL: `http://localhost:8000`

## `GET /api/datasets`

Scans configured local data roots for GeoTIFF, Shapefile, GeoJSON, and CSV files.

## `POST /api/analysis`

Analyzes a Polygon or MultiPolygon GeoJSON geometry.

```json
{
  "geometry": {
    "type": "Polygon",
    "coordinates": [[[98.955, 18.775], [98.997, 18.775], [98.997, 18.81], [98.955, 18.81], [98.955, 18.775]]]
  }
}
```

Returns green coverage, heat score, carbon potential, priority areas, tree recommendations, and `data_quality`.

`analysis_method` explains whether the backend used NDVI from overlapping GeoTIFF pixels, a visible-green proxy, or the MVP derived fallback. `used_datasets` lists the local raster paths used in the calculation.

## `GET /api/recommendations/trees`

Returns the MVP tree catalog: Yang Na, Pradu, Makha, and Inthanin.

## `POST /api/simulations`

Runs fixed scenarios for 0, 500, 1000, and 5000 trees.

## `GET /api/tiles/{layer}/{z}/{x}/{y}`

Returns a lightweight SVG placeholder tile for demo overlays.
