# Deployment Guide

## Local Demo

```bash
docker compose up --build
```

Open:

- Frontend: `http://localhost:3000`
- Backend API: `http://localhost:8000/docs`
- PostGIS: `localhost:5432`

## Data

The backend scans these mounted roots:

- `./data`
- `./Agriculture`
- `./Burned_Area_Sentinel-2`
- `./Rubber Tree`

Add GeoTIFF, Shapefile, GeoJSON, or CSV files to any configured root. Filenames are discovered dynamically.

## Production Notes

- Replace default database credentials before public deployment.
- Put tile serving behind a proper tile server for large rasters.
- Add Google Earth Engine credentials only after the local-data MVP is stable.
