import factor from '../../backend/demo_factor.json' with { type: 'json' };
import fixture from '../../backend/demo_fixture.json' with { type: 'json' };

// The shared sample fixture is defined to one decimal kWh. Integer arithmetic
// gives the same half-up centi-kg rounding as Python Decimal for these values.
function energyTenths(kwh) {
    if (!Number.isFinite(kwh) || kwh < 0 || kwh > 1_000_000) throw new RangeError('Invalid sample kWh');
    const value = Math.round(kwh * 10);
    if (Math.abs(value / 10 - kwh) > 1e-8) throw new RangeError('Sample energy must be in tenths of kWh');
    return value;
}
export function demoCarbonKg(kwh) {
    if (factor.status !== 'synthetic_unverified' || factor.unit !== 'kg CO2e/kWh') throw new Error('Demo factor provenance missing');
    return Math.round(energyTenths(kwh) * Math.round(factor.kg_co2e_per_kwh * 100) / 10) / 100;
}
export const demoBuildings = fixture.buildings.map(row => ({
    ...row, co2e: demoCarbonKg(row.energy_kwh)
}));
const totalKwh = demoBuildings.reduce((sum, row) => sum + energyTenths(row.energy_kwh), 0) / 10;
export const demoStats = {
    energy_kwh: totalKwh,
    estimated_co2e_kg: demoCarbonKg(totalKwh),
    sample_meter_count: demoBuildings.length,
    factor,
    period_start: fixture.period_start,
    period_end: fixture.period_end,
    source: fixture.source,
};
