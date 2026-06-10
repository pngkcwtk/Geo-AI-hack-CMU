# 🌳 Urban Green Planning AI

**AI-Powered Urban Tree Planning and Climate Resilience Platform**

Urban Green Planning AI is a GeoAI prototype for urban planners. It helps users select a study area, analyze green coverage from local GIS data, estimate heat risk and carbon potential, recommend tree species, and simulate tree planting scenarios through an interactive dashboard.

🔗 **Repository:** https://github.com/pngkcwtk/Geo-AI-hack-CMU

---

## ✨ Key Features

- 🗺️ Interactive MapLibre map with polygon study area selection
- 🌿 Local GIS dataset discovery for GeoTIFF, Shapefile, GeoJSON, and CSV
- 🛰️ Real GeoTIFF raster analysis for green coverage when local raster data is available
- 🔥 Derived urban heat risk score
- 🌱 Tree recommendation engine: Yang Na, Pradu, Makha, Inthanin
- 🧮 Carbon potential estimation
- 📊 Scenario simulator: Do Nothing, Plant 500, 1000, or 5000 trees
- 🧭 Analysis Source panel showing `local-real`, `local-derived`, `derived`, or `demo`

---

## 🧩 Tech Stack

| Layer | Tools |
|---|---|
| Frontend | Next.js, TypeScript, TailwindCSS, MapLibre GL, Mapbox GL Draw, Recharts |
| Backend | FastAPI, Pydantic, Uvicorn |
| GIS | Rasterio, NumPy, Shapely |
| Database Schema | PostgreSQL + PostGIS |
| Deployment | Docker Compose, Dockerfiles |

---

## 🔄 Workflow

```text
Local GIS datasets
  -> Dataset discovery
  -> User selects a polygon on the map
  -> Backend checks raster CRS/bounds coverage
  -> Backend clips overlapping GeoTIFF pixels
  -> Green coverage is calculated from NDVI or vegetation proxy
  -> Heat, carbon, trees, and scenarios are estimated
  -> Dashboard displays planning recommendations
```

### NDVI Formula

```text
NDVI = (NIR - Red) / (NIR + Red)
```

Current vegetation threshold:

```text
NDVI > 0.30
```

---

## 📁 Project Structure

```text
frontend/                     Next.js dashboard
backend/                      FastAPI backend
backend/app/services/         Dataset, raster, analysis, tree, simulation logic
database/init.sql             PostGIS schema
data/sample-study-area.geojson Lightweight sample study area
docs/                         API and deployment notes
submission.ipynb              Single-file hackathon submission summary
requirements.txt              Top-level Python requirements pointer
```

---

## 🚀 Run Locally

### 1. Clone

```bash
git clone https://github.com/pngkcwtk/Geo-AI-hack-CMU.git
cd Geo-AI-hack-CMU
```

### 2. Start Backend

Windows PowerShell:

```powershell
python -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

macOS/Linux:

```bash
python3 -m venv backend/.venv
backend/.venv/bin/python -m pip install -r backend/requirements.txt
cd backend
.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### 3. Start Frontend

Open another terminal from the repository root:

```bash
cd frontend
npm install
npm run dev
```

### 4. Open App

```text
http://127.0.0.1:3000
```

Useful URLs:

- 🖥️ Frontend: `http://localhost:3000` or `http://127.0.0.1:3000`
- ✅ Backend health: `http://127.0.0.1:8000/health`
- 📚 API docs: `http://127.0.0.1:8000/docs`
- 🗂️ Dataset inventory: `http://127.0.0.1:8000/api/datasets`

---

## 🐳 Run with Docker

```bash
docker compose up --build
```

Then open:

```text
http://localhost:3000
```

---

## 🛰️ Dataset Note

Large local GeoTIFF/Shapefile datasets are **not included** in this GitHub repository.

The app can still run without them, but results will fall back to `demo` or `derived` mode. To get `local-real` raster analysis, place compatible datasets in one of these folders:

```text
data/
Agriculture/
Burned_Area_Sentinel-2/
Rubber Tree/
```

Data quality values:

- `local-real`: green coverage calculated from real overlapping GeoTIFF pixels
- `local-derived`: local pixels used with a proxy because Red/NIR bands were not confirmed
- `derived`: metadata or MVP assumptions used
- `demo`: no usable local raster data found

---

## 🧪 Validation

Latest local checks:

```text
backend tests: 8 passed
frontend typecheck: passed
```

Run manually:

```bash
# backend
backend/.venv/bin/python -m pytest backend/tests -q

# frontend
cd frontend
npm run typecheck
```

On Windows, use `backend\.venv\Scripts\python.exe` instead of `backend/.venv/bin/python`.

---

## ⚠️ Prototype Limitations

- 🔥 Heat Score is currently a derived heat-risk estimate, not measured land surface temperature.
- 🧮 Carbon Potential is an estimation model, not verified carbon accounting.
- 🌱 Tree recommendations are rule-based, not trained from site-specific soil or maintenance data.
- 🗄️ PostGIS schema is prepared, but local analysis results are mostly stateless in this MVP.

---

## 📦 Hackathon Submission

For forms that accept only one source-code file, upload:

```text
submission.ipynb
```

The notebook summarizes the project, links to this repository, explains the pipeline, and includes run instructions.

---

## 📄 License

Code is released under the repository license. Large external datasets are not included and remain subject to their original data licenses.
