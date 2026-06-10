function getApiBase(): string {
  if (process.env.NEXT_PUBLIC_API_BASE_URL) {
    return process.env.NEXT_PUBLIC_API_BASE_URL;
  }

  if (typeof window !== "undefined") {
    return `http://${window.location.hostname}:8000`;
  }

  return "http://localhost:8000";
}

export type DatasetInfo = {
  id: string;
  name: string;
  path: string;
  format: string;
  size_mb: number;
  role: string;
  data_quality: DataQuality;
};

export type DataQuality = "local-real" | "local" | "local-derived" | "derived" | "demo";

export type TreeRecommendation = {
  species: string;
  thai_name: string;
  suitability: number;
  reasoning: string;
  co2_absorption_kg_per_year: number;
  heat_resilience: string;
};

export type AnalysisResponse = {
  green_coverage_percent: number;
  green_coverage_score: number;
  urban_heat_score: number;
  carbon_potential_kg_co2_per_year: number;
  priority_areas: Array<{ id: string; label: string; priority: string; reason: string }>;
  recommended_trees: TreeRecommendation[];
  data_quality: DataQuality;
  analysis_method: string;
  used_datasets: string[];
  summary: string;
};

export type ScenarioResult = {
  scenario: string;
  tree_count: number;
  green_coverage_increase_percent: number;
  carbon_absorption_kg_co2_per_year: number;
  urban_heat_reduction_score: number;
  recommendation: string;
};

export async function fetchDatasets(): Promise<DatasetInfo[]> {
  const response = await fetch(`${getApiBase()}/api/datasets`, { cache: "no-store" });
  if (!response.ok) throw new Error("Unable to load datasets");
  const body = await response.json();
  return body.datasets;
}

export async function analyzeGeometry(geometry: GeoJSON.Geometry): Promise<AnalysisResponse> {
  const response = await fetch(`${getApiBase()}/api/analysis`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ geometry }),
  });
  if (!response.ok) throw new Error("Analysis failed");
  return response.json();
}

export async function runSimulations(geometry: GeoJSON.Geometry, treeCount = 1000): Promise<ScenarioResult[]> {
  const response = await fetch(`${getApiBase()}/api/simulations`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ geometry, tree_count: treeCount }),
  });
  if (!response.ok) throw new Error("Simulation failed");
  const body = await response.json();
  return body.scenarios;
}
