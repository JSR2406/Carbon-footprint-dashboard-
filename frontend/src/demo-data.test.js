import test from 'node:test';
import assert from 'node:assert/strict';
import { demoStats, demoCarbonKg } from './demo-data.js';
test('shared synthetic factor and sample interval totals match backend fixture', () => {
    assert.equal(demoStats.energy_kwh, 336.5);
    assert.equal(demoStats.estimated_co2e_kg, 286.03);
    assert.equal(demoStats.factor.id, 'legacy-campus-demo-0.85-v1');
    assert.equal(demoStats.factor.status, 'synthetic_unverified');
    assert.equal(demoStats.factor.source_publication_date, null);
    assert.equal(demoCarbonKg(2), 1.7);
    assert.throws(() => demoCarbonKg(-1));
    assert.throws(() => demoCarbonKg(Infinity));
    assert.throws(() => demoCarbonKg(NaN));
});
