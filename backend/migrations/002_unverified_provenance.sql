-- Draft migration; existing sensor records have unknown provenance/energy semantics.
-- Never reclassify historical, unqualified meter values as interval consumption.
ALTER TABLE sensor_readings
    ADD COLUMN IF NOT EXISTS data_origin TEXT NOT NULL DEFAULT 'unknown',
    ADD COLUMN IF NOT EXISTS energy_kind TEXT NOT NULL DEFAULT 'unknown';

-- Keep the legacy view shape but make unavailable metrics NULL instead of combining
-- all-time kW or unspecified meter counters with an undocumented emission factor.
CREATE OR REPLACE VIEW hourly_carbon_metrics AS
SELECT
    device_id,
    date_trunc('hour', timestamp) AS hour,
    NULL::DOUBLE PRECISION AS co2e_kg_hour,
    NULL::DOUBLE PRECISION AS total_energy
FROM sensor_readings
GROUP BY device_id, hour;
