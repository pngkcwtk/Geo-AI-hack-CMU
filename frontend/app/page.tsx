"use client";

import MapboxDraw from "@mapbox/mapbox-gl-draw";
import { Activity, Binary, Bot, CircleDot, CloudSun, Database, Leaf, Play, Search, Trees } from "lucide-react";
import maplibregl, { Map } from "maplibre-gl";
import { useEffect, useMemo, useRef, useState } from "react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { AnalysisResponse, DatasetInfo, ScenarioResult, analyzeGeometry, fetchDatasets, runSimulations } from "../lib/api";

const defaultGeometry: GeoJSON.Polygon = {
  type: "Polygon",
  coordinates: [
    [
      [98.955, 18.775],
      [98.997, 18.775],
      [98.997, 18.81],
      [98.955, 18.81],
      [98.955, 18.775],
    ],
  ],
};

const baseStyle = {
  version: 8,
  sources: {
    osm: {
      type: "raster",
      tiles: ["https://tile.openstreetmap.org/{z}/{x}/{y}.png"],
      tileSize: 256,
      attribution: "OpenStreetMap",
    },
  },
  layers: [{ id: "osm", type: "raster", source: "osm" }],
} as maplibregl.StyleSpecification;

const drawStyles: Array<Record<string, unknown>> = [
  {
    id: "gl-draw-polygon-fill-inactive",
    type: "fill",
    filter: ["all", ["==", "active", "false"], ["==", "$type", "Polygon"]],
    paint: {
      "fill-color": "#34d399",
      "fill-opacity": 0.18,
    },
  },
  {
    id: "gl-draw-polygon-fill-active",
    type: "fill",
    filter: ["all", ["==", "active", "true"], ["==", "$type", "Polygon"]],
    paint: {
      "fill-color": "#34d399",
      "fill-opacity": 0.26,
    },
  },
  {
    id: "gl-draw-polygon-stroke-inactive",
    type: "line",
    filter: ["all", ["==", "active", "false"], ["==", "$type", "Polygon"]],
    layout: {
      "line-cap": "round",
      "line-join": "round",
    },
    paint: {
      "line-color": "#34d399",
      "line-width": 2,
    },
  },
  {
    id: "gl-draw-polygon-stroke-active",
    type: "line",
    filter: ["all", ["==", "active", "true"], ["==", "$type", "Polygon"]],
    layout: {
      "line-cap": "round",
      "line-join": "round",
    },
    paint: {
      "line-color": "#f8fafc",
      "line-width": 3,
    },
  },
  {
    id: "gl-draw-line-inactive",
    type: "line",
    filter: ["all", ["==", "active", "false"], ["==", "$type", "LineString"]],
    layout: {
      "line-cap": "round",
      "line-join": "round",
    },
    paint: {
      "line-color": "#34d399",
      "line-width": 2,
    },
  },
  {
    id: "gl-draw-line-active",
    type: "line",
    filter: ["all", ["==", "active", "true"], ["==", "$type", "LineString"]],
    layout: {
      "line-cap": "round",
      "line-join": "round",
    },
    paint: {
      "line-color": "#f8fafc",
      "line-width": 3,
    },
  },
  {
    id: "gl-draw-point-point-stroke-inactive",
    type: "circle",
    filter: ["all", ["==", "$type", "Point"], ["==", "meta", "vertex"]],
    paint: {
      "circle-radius": 6,
      "circle-color": "#020617",
      "circle-stroke-color": "#34d399",
      "circle-stroke-width": 2,
    },
  },
  {
    id: "gl-draw-point-active",
    type: "circle",
    filter: ["all", ["==", "$type", "Point"], ["==", "meta", "feature"]],
    paint: {
      "circle-radius": 5,
      "circle-color": "#34d399",
      "circle-stroke-color": "#f8fafc",
      "circle-stroke-width": 2,
    },
  },
];

function StatCard({ icon: Icon, label, value, accent }: { icon: typeof Leaf; label: string; value: string; accent: string }) {
  return (
    <div className="rounded-lg border border-white/10 bg-white/[0.04] p-4">
      <div className="flex items-center gap-2 text-sm text-slate-400">
        <Icon className="h-4 w-4" style={{ color: accent }} />
        {label}
      </div>
      <div className="mt-3 text-2xl font-semibold text-white">{value}</div>
    </div>
  );
}

export default function Home() {
  const mapRef = useRef<Map | null>(null);
  const drawRef = useRef<MapboxDraw | null>(null);
  const mapNodeRef = useRef<HTMLDivElement | null>(null);
  const [datasets, setDatasets] = useState<DatasetInfo[]>([]);
  const [geometry, setGeometry] = useState<GeoJSON.Geometry>(defaultGeometry);
  const [analysis, setAnalysis] = useState<AnalysisResponse | null>(null);
  const [scenarios, setScenarios] = useState<ScenarioResult[]>([]);
  const [activeLayers, setActiveLayers] = useState({ green: true, heat: true });
  const [query, setQuery] = useState("Chiang Mai");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("Draw or use the sample polygon, then run analysis.");

  useEffect(() => {
    fetchDatasets()
      .then(setDatasets)
      .catch(() => setMessage("Backend is offline. Start Docker Compose or FastAPI to load local datasets."));
  }, []);

  useEffect(() => {
    if (!mapNodeRef.current || mapRef.current) return;

    const map = new maplibregl.Map({
      container: mapNodeRef.current,
      style: baseStyle,
      center: [98.9817, 18.7883],
      zoom: 12,
    });
    const draw = new MapboxDraw({
      displayControlsDefault: false,
      controls: { polygon: true, trash: true },
      defaultMode: "simple_select",
      styles: drawStyles,
    });

    map.addControl(new maplibregl.NavigationControl({ visualizePitch: true }), "top-right");
    map.addControl(draw as unknown as maplibregl.IControl, "top-left");
    map.on("load", () => {
      draw.add({ type: "Feature", properties: {}, geometry: defaultGeometry });
      map.addSource("green-coverage", {
        type: "geojson",
        data: { type: "Feature", properties: {}, geometry: defaultGeometry },
      });
      map.addLayer({
        id: "green-coverage-fill",
        type: "fill",
        source: "green-coverage",
        paint: { "fill-color": "#22c55e", "fill-opacity": 0.18 },
      });
      map.addLayer({
        id: "green-coverage-outline",
        type: "line",
        source: "green-coverage",
        paint: { "line-color": "#34d399", "line-width": 2 },
      });
      map.addSource("heat-hotspots", {
        type: "geojson",
        data: {
          type: "FeatureCollection",
          features: [
            { type: "Feature", properties: { intensity: 0.9 }, geometry: { type: "Point", coordinates: [98.975, 18.79] } },
            { type: "Feature", properties: { intensity: 0.6 }, geometry: { type: "Point", coordinates: [98.99, 18.8] } },
          ],
        },
      });
      map.addLayer({
        id: "heat-hotspots-layer",
        type: "circle",
        source: "heat-hotspots",
        paint: {
          "circle-radius": ["interpolate", ["linear"], ["zoom"], 10, 18, 14, 44],
          "circle-color": "#f97316",
          "circle-opacity": 0.35,
          "circle-blur": 0.8,
        },
      });
    });

    const syncDraw = () => {
      const feature = draw.getAll().features.at(-1);
      if (feature?.geometry) setGeometry(feature.geometry);
    };
    map.on("draw.create", syncDraw);
    map.on("draw.update", syncDraw);
    map.on("draw.delete", () => setGeometry(defaultGeometry));

    mapRef.current = map;
    drawRef.current = draw;
    return () => map.remove();
  }, []);

  useEffect(() => {
    const map = mapRef.current;
    if (!map?.getLayer("green-coverage-fill")) return;
    map.setLayoutProperty("green-coverage-fill", "visibility", activeLayers.green ? "visible" : "none");
    map.setLayoutProperty("green-coverage-outline", "visibility", activeLayers.green ? "visible" : "none");
    map.setLayoutProperty("heat-hotspots-layer", "visibility", activeLayers.heat ? "visible" : "none");
  }, [activeLayers]);

  const chartData = useMemo(
    () =>
      scenarios.map((scenario) => ({
        name: scenario.tree_count === 0 ? "0" : `${scenario.tree_count / 1000}k`,
        carbon: Math.round(scenario.carbon_absorption_kg_co2_per_year / 1000),
        cooling: scenario.urban_heat_reduction_score,
      })),
    [scenarios],
  );

  async function handleAnalyze() {
    setLoading(true);
    setMessage("Analyzing vegetation, heat exposure, and carbon potential...");
    try {
      const [analysisResult, simulationResult] = await Promise.all([analyzeGeometry(geometry), runSimulations(geometry, 1000)]);
      setAnalysis(analysisResult);
      setScenarios(simulationResult);
      setMessage(analysisResult.summary);
    } catch {
      setMessage("Analysis service is unavailable. Start the backend or Docker Compose and try again.");
    } finally {
      setLoading(false);
    }
  }

  function focusLocation() {
    const target = query.toLowerCase().includes("bangkok") ? [100.5018, 13.7563] : [98.9817, 18.7883];
    mapRef.current?.flyTo({ center: target as [number, number], zoom: 12.5, duration: 900 });
  }

  return (
    <main className="min-h-screen bg-ink text-slate-100">
      <div className="mx-auto flex max-w-[1800px] flex-col gap-4 p-4 lg:h-screen lg:flex-row">
        <section className="relative min-h-[620px] flex-1 overflow-hidden rounded-lg border border-white/10 bg-panel shadow-glow">
          <div ref={mapNodeRef} className="absolute inset-0" />
          <div className="absolute left-4 right-4 top-4 z-10 flex flex-wrap items-center gap-3">
            <div className="flex h-11 min-w-[260px] items-center gap-2 rounded-lg border border-white/10 bg-black/70 px-3 backdrop-blur">
              <Search className="h-4 w-4 text-slate-400" />
              <input
                value={query}
                onChange={(event) => setQuery(event.target.value)}
                className="w-full bg-transparent text-sm outline-none placeholder:text-slate-500"
                placeholder="Search city or district"
              />
              <button onClick={focusLocation} className="rounded-md bg-white px-3 py-1.5 text-xs font-medium text-slate-950">
                Go
              </button>
            </div>
            <button
              onClick={() => setActiveLayers((value) => ({ ...value, green: !value.green }))}
              className="flex h-11 items-center gap-2 rounded-lg border border-white/10 bg-black/70 px-3 text-sm backdrop-blur"
            >
              <Leaf className="h-4 w-4 text-mint" />
              Green
            </button>
            <button
              onClick={() => setActiveLayers((value) => ({ ...value, heat: !value.heat }))}
              className="flex h-11 items-center gap-2 rounded-lg border border-white/10 bg-black/70 px-3 text-sm backdrop-blur"
            >
              <CloudSun className="h-4 w-4 text-ember" />
              Heat
            </button>
          </div>
          <div className="absolute bottom-4 left-4 right-4 z-10 rounded-lg border border-white/10 bg-black/75 p-4 backdrop-blur md:right-auto md:w-[520px]">
            <div className="flex items-start gap-3">
              <CircleDot className="mt-1 h-4 w-4 text-mint" />
              <div>
                <div className="text-sm font-medium text-white">Urban Green Planning AI</div>
                <p className="mt-1 text-sm leading-6 text-slate-300">{message}</p>
              </div>
            </div>
          </div>
        </section>

        <aside className="w-full space-y-4 lg:w-[470px] lg:overflow-y-auto">
          <div className="rounded-lg border border-white/10 bg-panel p-5">
            <div className="flex items-center justify-between gap-3">
              <div>
                <h1 className="text-xl font-semibold tracking-normal text-white">Climate Resilience Dashboard</h1>
                <p className="mt-1 text-sm text-slate-400">{datasets.length} local GIS datasets detected</p>
              </div>
              <button
                onClick={handleAnalyze}
                disabled={loading}
                className="flex h-11 items-center gap-2 rounded-lg bg-mint px-4 text-sm font-semibold text-slate-950 disabled:cursor-not-allowed disabled:opacity-60"
              >
                <Play className="h-4 w-4" />
                {loading ? "Running" : "Analyze"}
              </button>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <StatCard icon={Leaf} label="Green Score" value={analysis ? `${analysis.green_coverage_score}/100` : "--"} accent="#34d399" />
            <StatCard icon={CloudSun} label="Heat Score" value={analysis ? `${analysis.urban_heat_score}/100` : "--"} accent="#f97316" />
            <StatCard icon={Trees} label="Green Cover" value={analysis ? `${analysis.green_coverage_percent}%` : "--"} accent="#84cc16" />
            <StatCard icon={Activity} label="Carbon Potential" value={analysis ? `${Math.round(analysis.carbon_potential_kg_co2_per_year / 1000)} t` : "--"} accent="#38bdf8" />
          </div>

          <div className="rounded-lg border border-white/10 bg-panel p-5">
            <div className="mb-4 flex items-center gap-2 text-sm font-medium text-white">
              <Bot className="h-4 w-4 text-mint" />
              Recommended Trees
            </div>
            <div className="space-y-3">
              {(analysis?.recommended_trees ?? []).slice(0, 4).map((tree) => (
                <div key={tree.species} className="rounded-lg border border-white/10 bg-white/[0.03] p-3">
                  <div className="flex items-center justify-between gap-3">
                    <div className="font-medium text-white">{tree.thai_name}</div>
                    <div className="text-xs text-mint">{tree.suitability}% suitable</div>
                  </div>
                  <p className="mt-2 text-xs leading-5 text-slate-400">{tree.reasoning}</p>
                </div>
              ))}
              {!analysis && <p className="text-sm text-slate-400">Run analysis to receive species recommendations.</p>}
            </div>
          </div>

          {analysis && (
            <div className="rounded-lg border border-white/10 bg-panel p-5">
              <div className="mb-3 flex items-center gap-2 text-sm font-medium text-white">
                <Database className="h-4 w-4 text-mint" />
                Analysis Source
              </div>
              <div className="rounded-md bg-white/[0.04] px-3 py-2 text-sm text-slate-300">
                Quality: <span className="font-medium text-mint">{analysis.data_quality}</span>
              </div>
              <p className="mt-3 text-xs leading-5 text-slate-400">{analysis.analysis_method}</p>
              {analysis.used_datasets.length > 0 && (
                <div className="mt-3 space-y-2">
                  {analysis.used_datasets.slice(0, 3).map((path) => (
                    <div key={path} className="truncate rounded-md bg-white/[0.03] px-3 py-2 text-xs text-slate-500">
                      {path}
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          <div className="rounded-lg border border-white/10 bg-panel p-5">
            <div className="mb-4 flex items-center gap-2 text-sm font-medium text-white">
              <Binary className="h-4 w-4 text-sky-400" />
              Urban Green Simulator
            </div>
            <div className="h-56">
              {chartData.length ? (
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.16)" />
                    <XAxis dataKey="name" stroke="#94a3b8" />
                    <YAxis stroke="#94a3b8" />
                    <Tooltip contentStyle={{ background: "#0f172a", border: "1px solid rgba(255,255,255,.12)", borderRadius: 8 }} />
                    <Bar dataKey="carbon" fill="#34d399" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="cooling" fill="#f97316" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              ) : (
                <div className="flex h-full items-center justify-center rounded-lg border border-dashed border-white/15 text-sm text-slate-500">
                  Scenario chart appears after analysis
                </div>
              )}
            </div>
          </div>

          <div className="rounded-lg border border-white/10 bg-panel p-5">
            <div className="mb-3 flex items-center gap-2 text-sm font-medium text-white">
              <Database className="h-4 w-4 text-slate-300" />
              Local Data Inventory
            </div>
            <div className="max-h-48 space-y-2 overflow-y-auto pr-1">
              {datasets.slice(0, 8).map((dataset) => (
                <div key={dataset.id} className="flex items-center justify-between gap-3 rounded-md bg-white/[0.03] px-3 py-2 text-xs">
                  <span className="truncate text-slate-300">{dataset.name}</span>
                  <span className="shrink-0 text-slate-500">{dataset.format}</span>
                </div>
              ))}
              {!datasets.length && <div className="text-sm text-slate-500">No backend data loaded yet.</div>}
            </div>
          </div>
        </aside>
      </div>
    </main>
  );
}
