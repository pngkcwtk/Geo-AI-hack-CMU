# Urban Green Planning AI

AI-powered urban tree planning and climate resilience MVP for university demos, Smart City showcases, and research prototypes.

## Features

- Interactive MapLibre dashboard with satellite-style base map, green overlay, and heat hotspots
- Polygon-based study area analysis
- Local GIS dataset discovery for GeoTIFF, Shapefile, GeoJSON, and CSV files
- Green coverage score, urban heat score, carbon potential, and priority areas
- Tree recommendation engine for Yang Na, Pradu, Makha, and Inthanin
- Scenario simulator for Do Nothing, 500, 1000, and 5000 trees
- FastAPI backend, Next.js frontend, and PostGIS schema

## Prototype Workflow

```text
Local GIS datasets
  -> Dataset discovery
  -> User selects a study area on the map
  -> Backend checks raster coverage and CRS/bounds
  -> Backend clips overlapping GeoTIFF pixels
  -> Green coverage is calculated from NDVI or a vegetation proxy
  -> Heat, carbon, tree recommendations, and scenarios are estimated
  -> Results are shown in the dashboard
```

This prototype is designed as a decision-support demonstration. It already connects to local geospatial files and can calculate green coverage from real GeoTIFF pixels when an overlapping raster is available. Some outputs, such as heat score and scenario impacts, are still derived estimation models rather than final scientific measurements.

Important data note: the GitHub repository intentionally excludes large local GeoTIFF/Shapefile datasets. A fresh clone can still run immediately with the sample GeoJSON and demo/derived fallback logic, but `local-real` raster results will only appear after users place compatible GeoTIFF/Shapefile datasets into the scanned data folders.

## System Components

### Frontend / Web Dashboard

Uses:

- `Next.js`
- `TypeScript`
- `TailwindCSS`
- `MapLibre GL`
- `Mapbox GL Draw`
- `Recharts`
- `Lucide Icons`

Responsibilities:

- Render the main climate resilience dashboard.
- Display the interactive map and OpenStreetMap base tiles.
- Let users search, zoom, pan, and draw/select a polygon study area.
- Toggle green and heat layers.
- Call backend APIs for datasets, analysis, tree recommendations, and simulations.
- Display KPI cards, recommended trees, scenario charts, analysis method, and used datasets.

### Interactive Map

Uses:

- `MapLibre GL` for map rendering.
- `OpenStreetMap` raster tiles as the base map.
- `Mapbox GL Draw` for polygon drawing.

Responsibilities:

- Shows the selected study area as a polygon.
- Sends the selected polygon to the backend as GeoJSON.
- Displays demo green and heat overlays for presentation.

### Backend API

Uses:

- `FastAPI`
- `Pydantic`
- `Uvicorn`

Main endpoints:

- `GET /api/datasets`
- `POST /api/analysis`
- `GET /api/recommendations/trees`
- `POST /api/simulations`
- `GET /api/tiles/{layer}/{z}/{x}/{y}`

Responsibilities:

- Receive study area geometry from the frontend.
- Scan local GIS datasets.
- Run green coverage analysis.
- Estimate heat risk, carbon potential, tree recommendations, and scenarios.
- Return structured JSON responses to the dashboard.

### Local Dataset Discovery

Uses:

- Python `pathlib`
- Python `hashlib`
- Custom dataset scanner service

Scanned roots:

- `data/`
- `Agriculture/`
- `Burned_Area_Sentinel-2/`
- `Rubber Tree/`

Supported formats:

- GeoTIFF: `.tif`, `.tiff`
- Shapefile: `.shp`
- GeoJSON: `.geojson`, `.json`
- CSV: `.csv`

Responsibilities:

- Discover GIS files recursively without hardcoding filenames.
- Assign a dataset role such as `vegetation-analysis`, `heat-risk`, or `canopy-reference`.
- Report local dataset inventory to the frontend.

### Real Raster Green Coverage Analysis

Uses:

- `Rasterio`
- `NumPy`
- `Shapely`
- `rasterio.mask`
- `rasterio.warp`

Responsibilities:

- Open local GeoTIFF files.
- Read raster CRS and bounds.
- Check whether the selected polygon intersects the raster extent.
- Transform geometry when the raster CRS differs from `EPSG:4326`.
- Clip the raster to the selected polygon.
- Read real raster pixel values.
- Calculate green coverage from NDVI when Red/NIR bands are available.
- Fall back to a visible-green pixel proxy when only RGB-like bands are available.

Current NDVI formula:

```text
NDVI = (NIR - Red) / (NIR + Red)
```

Current vegetation threshold:

```text
NDVI > 0.30
```

Current band heuristic:

- 2-band raster: band 1 = Red, band 2 = NIR
- 4-or-more-band raster: band 3 = Red, band 4 = NIR

### Urban Heat Analysis

Uses:

- Derived scoring model

Responsibilities:

- Estimate urban heat risk from green coverage.
- Lower green coverage increases heat risk.
- Higher green coverage reduces heat risk.

Current limitation:

- The prototype does not yet calculate land surface temperature from a real thermal/LST raster.
- Heat score should be presented as a derived climate-risk estimate, not a measured surface temperature.

### Carbon Estimation

Uses:

- Rule-based carbon estimation model.
- Tree species catalog.

Responsibilities:

- Estimate yearly CO2 absorption from the number of trees and average tree absorption rates.

Current formula:

```text
carbon = tree_count * average_CO2_absorption_per_tree_per_year
```

Current limitation:

- Carbon potential is an estimate for planning communication, not a verified carbon accounting model.

### Tree Recommendation Engine

Uses:

- Static rule-based tree catalog.

Current species:

- Yang Na
- Pradu
- Makha
- Inthanin

Each species includes:

- Scientific name
- Thai/common name
- Suitability score
- Reasoning
- CO2 absorption estimate
- Heat resilience label

Current limitation:

- Recommendations are rule-based and presentation-ready, but not yet trained from site-specific soil, hydrology, or maintenance datasets.

### Urban Green Simulator

Uses:

- Python scenario calculation model.

Scenarios:

- Do Nothing
- Plant 500 Trees
- Plant 1000 Trees
- Plant 5000 Trees

Outputs:

- Green coverage increase
- Carbon absorption increase
- Urban heat reduction score
- Planning recommendation

Current limitation:

- Scenario outputs are estimated impacts for prototype planning, not calibrated future climate simulations.

### Database Layer

Prepared stack:

- `PostgreSQL`
- `PostGIS`

Schema file:

- `database/init.sql`

Prepared tables:

- `study_areas`
- `analysis_results`
- `tree_species`
- `simulation_runs`

Current status:

- The schema is ready for Docker/PostGIS deployment.
- The local development API currently runs mostly stateless and does not yet persist every analysis result to the database.

### Deployment

Prepared files:

- `docker-compose.yml`
- `backend/Dockerfile`
- `frontend/Dockerfile`
- `docs/API.md`
- `docs/DEPLOYMENT.md`

Recommended deployment split:

- Frontend: Netlify or Vercel
- Backend: Render, Railway, Fly.io, or a Docker server
- Database: Supabase PostGIS, Railway Postgres/PostGIS, or a managed PostGIS database

## How to Run

There are two ways to run the prototype:

1. Local development mode, recommended while working on the project.
2. Docker Compose mode, recommended for a clean full-stack demo when Docker is available.

### Option A: Local Development Mode

Use this mode when running the frontend and backend directly from a cloned GitHub repository.

Prerequisites:

- Node.js 22 or newer
- Python 3.12 or newer
- Optional local GIS datasets in one or more of these folders:
  - `data/`
  - `Agriculture/`
  - `Burned_Area_Sentinel-2/`
  - `Rubber Tree/`

The app can run without the large local datasets. In that case, `/api/datasets` may only show sample/lightweight data, and `/api/analysis` will fall back to `demo` or `derived` results instead of `local-real` GeoTIFF pixel analysis.

Clone and enter the project:

```bash
git clone https://github.com/<username>/urban-green-planning-ai.git
cd urban-green-planning-ai
```

Create and install the backend Python environment:

Windows PowerShell:

```powershell
python -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

macOS/Linux:

```bash
python3 -m venv backend/.venv
backend/.venv/bin/python -m pip install -r backend/requirements.txt
```

Start the backend in one terminal:

Windows PowerShell:

```powershell
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

macOS/Linux:

```bash
cd backend
.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Start the frontend in another terminal from the repository root:

```powershell
cd frontend
npm install
npm run dev
```

Open the app:

```text
http://127.0.0.1:3000
```

Useful local URLs:

- Frontend dashboard: `http://127.0.0.1:3000`
- Backend health check: `http://127.0.0.1:8000/health`
- Backend API docs: `http://127.0.0.1:8000/docs`
- Local dataset inventory: `http://127.0.0.1:8000/api/datasets`

Basic usage flow:

1. Open the frontend dashboard.
2. Select or draw a polygon study area on the map.
3. Click `Analyze`.
4. Review Green Score, Heat Score, Green Cover, Carbon Potential, Recommended Trees, and Scenario Simulation.
5. Check the `Analysis Source` panel to see whether the result is `local-real`, `local-derived`, `derived`, or `demo`.

### Option B: Docker Compose Mode

Use this mode when Docker is installed and you want to run frontend, backend, and PostGIS together.

```bash
docker compose up --build
```

Then open:

```text
http://localhost:3000
```

Docker services:

- Frontend: `http://localhost:3000`
- Backend: `http://localhost:8000`
- API docs: `http://localhost:8000/docs`
- PostGIS: `localhost:5432`

### Troubleshooting

If the frontend shows `0 local GIS datasets detected`:

- Make sure the backend is running on port `8000`.
- Open `http://127.0.0.1:8000/api/datasets` and confirm datasets appear.
- Refresh the frontend with `Ctrl + F5`.
- Use either `http://127.0.0.1:3000` or `http://localhost:3000` consistently.

If the map loads but KPI values are blank:

- Click `Analyze`.
- Make sure a polygon exists on the map.
- Check the backend terminal for errors.

If `data_quality` is `demo`:

- No readable raster overlaps the selected polygon.
- Move the polygon to an area covered by a local GeoTIFF.
- Confirm local files exist in the scanned dataset folders.

If you cloned the repository from GitHub and did not download the large GIS datasets, this behavior is expected. The GitHub version is runnable, but real raster values require local GeoTIFF/Shapefile data to be added separately.

### Requirements Files

Backend Python dependencies are listed in:

```text
backend/requirements.txt
```

Frontend JavaScript dependencies are listed in:

```text
frontend/package.json
frontend/package-lock.json
```

The repository also includes a root `requirements.txt` that points to the backend requirements for submission systems that expect a top-level Python requirements file.

## API

Swagger docs are available at `http://localhost:8000/docs`.

See `docs/API.md` for endpoint examples and `docs/DEPLOYMENT.md` for deployment notes.

## Data Quality

Every analysis response includes `data_quality`:

- `local-real`: green coverage was calculated from overlapping GeoTIFF pixels
- `local`: local raster/vector files were discovered
- `local-derived`: local pixels were used with a proxy because NIR/Red bands were not confirmed
- `derived`: calculations are derived from available metadata or MVP assumptions
- `demo`: no usable local data was found, so demo defaults were used

The first real raster mode clips overlapping GeoTIFFs to the selected polygon and calculates green coverage from NDVI when Red/NIR bands are available. If a raster appears to be RGB only, the backend can fall back to a visible-green pixel proxy and labels the result as `local-derived`.
