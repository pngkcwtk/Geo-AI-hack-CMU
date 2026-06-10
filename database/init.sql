CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS study_areas (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name TEXT NOT NULL DEFAULT 'Untitled study area',
  geometry GEOMETRY(MultiPolygon, 4326),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS tree_species (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  species TEXT NOT NULL,
  thai_name TEXT NOT NULL,
  suitability INTEGER NOT NULL CHECK (suitability BETWEEN 0 AND 100),
  co2_absorption_kg_per_year NUMERIC(10, 2) NOT NULL,
  heat_resilience TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS analysis_results (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  study_area_id UUID REFERENCES study_areas(id) ON DELETE CASCADE,
  green_coverage_percent NUMERIC(6, 2) NOT NULL,
  green_coverage_score INTEGER NOT NULL CHECK (green_coverage_score BETWEEN 0 AND 100),
  urban_heat_score INTEGER NOT NULL CHECK (urban_heat_score BETWEEN 0 AND 100),
  carbon_potential_kg_co2_per_year NUMERIC(12, 2) NOT NULL,
  data_quality TEXT NOT NULL CHECK (data_quality IN ('local', 'derived', 'demo')),
  result_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS simulation_runs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  study_area_id UUID REFERENCES study_areas(id) ON DELETE CASCADE,
  tree_count INTEGER NOT NULL CHECK (tree_count >= 0),
  green_coverage_increase_percent NUMERIC(6, 2) NOT NULL,
  carbon_absorption_kg_co2_per_year NUMERIC(12, 2) NOT NULL,
  urban_heat_reduction_score NUMERIC(6, 2) NOT NULL,
  data_quality TEXT NOT NULL CHECK (data_quality IN ('local', 'derived', 'demo')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS study_areas_geometry_idx ON study_areas USING GIST (geometry);
CREATE INDEX IF NOT EXISTS analysis_results_study_area_idx ON analysis_results (study_area_id);
CREATE INDEX IF NOT EXISTS simulation_runs_study_area_idx ON simulation_runs (study_area_id);

INSERT INTO tree_species (species, thai_name, suitability, co2_absorption_kg_per_year, heat_resilience)
VALUES
  ('Dipterocarpus alatus', 'Yang Na', 92, 24.00, 'High'),
  ('Pterocarpus macrocarpus', 'Pradu', 88, 21.50, 'High'),
  ('Afzelia xylocarpa', 'Makha', 82, 19.20, 'Medium'),
  ('Lagerstroemia speciosa', 'Inthanin', 78, 16.80, 'Medium')
ON CONFLICT DO NOTHING;
