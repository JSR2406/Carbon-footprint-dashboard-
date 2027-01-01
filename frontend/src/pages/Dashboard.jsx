import React from 'react';
import { demoBuildings, demoStats } from '../demo-data';
import {
    ResponsiveContainer, AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip,
    PieChart, Pie, Cell
} from 'recharts';
import { Zap, Leaf, Activity, AlertTriangle } from 'lucide-react';
import { MapContainer, TileLayer, Marker, Popup, Circle } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';

const data = [
    { name: '08:00', co2: 120, power: 45 },
    { name: '10:00', co2: 210, power: 82 },
    { name: '12:00', co2: 340, power: 125 },
    { name: '14:00', co2: 290, power: 110 },
    { name: '16:00', co2: 250, power: 95 },
    { name: '18:00', co2: 180, power: 70 },
    { name: '20:00', co2: 110, power: 40 },
];

const sampleColors = ['#10b981', '#3b82f6', '#f59e0b', '#ec4899'];
const deptEmissions = demoBuildings.map((building, i) => ({
    name: building.name,
    value: building.energy_kwh,
    share: building.energy_kwh / demoStats.energy_kwh * 100,
    color: sampleColors[i],
}));

const StatCard = ({ title, value, unit, icon: Icon, trend, colorClass }) => (
    <div className="glass-card" style={{ padding: '1.5rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1rem' }}>
            <div className={`p-2 rounded-lg`} style={{ color: `var(--${colorClass})`, background: `rgba(255,255,255,0.03)` }}>
                <Icon size={24} />
            </div>
            {trend && (
                <span style={{ fontSize: '0.875rem', fontWeight: 600, color: trend.startsWith('+') ? '#ef4444' : '#10b981' }}>
                    {trend}
                </span>
            )}
        </div>
        <div style={{ fontSize: '0.875rem', color: 'var(--text-muted)', marginBottom: '0.25rem' }}>{title}</div>
        <div style={{ fontSize: '2rem', fontWeight: 700 }}>
            {value}<span style={{ fontSize: '1rem', color: 'var(--text-muted)', marginLeft: '0.25rem' }}>{unit}</span>
        </div>
    </div>
);

const Dashboard = ({ showMap }) => {
    if (showMap) {
        return (
            <div className="glass-card" style={{ height: '75vh', overflow: 'hidden' }}>
                <p role="note" style={{ padding: '1rem' }}>Illustrative location marker, not a live sensor or emissions map.</p>
                <MapContainer center={[18.6544, 73.7731]} zoom={17} style={{ height: '100%', width: '100%' }}>
                    <TileLayer
                        url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
                        attribution='&copy; CARTO'
                    />
                    <Marker position={[18.6544, 73.7731]}>
                        <Popup>
                            <div style={{ padding: '4px' }}>
                                <b style={{ color: '#10b981' }}>Computer Engineering Lab</b><br />
                                Sample load: 12.4 kW<br />
                                No measured CO₂e rate
                            </div>
                        </Popup>
                    </Marker>
                    <Circle center={[18.6544, 73.7731]} radius={60} pathOptions={{ color: '#10b981', fillOpacity: 0.1 }} />
                </MapContainer>
            </div>
        );
    }

    return (
        <>
            <section role="note" className="glass-card" style={{ marginBottom: '1.5rem', padding: '1.25rem' }}>
                <strong>Measured campus emissions: unavailable.</strong>
                <p>Showing only the fixed synthetic fixture for {demoStats.period_start.slice(0,10)} (IST), not live readings or today's total.
                    Electricity-only demonstration: interval kWh × {demoStats.factor.kg_co2e_per_kwh} {demoStats.factor.unit}.
                    Factor {demoStats.factor.id} is unverified and not an official grid factor; no inventory or savings claim.</p>
            </section>
            <div className="stat-grid" style={{ marginBottom: '2rem' }}>
                <StatCard title="Live measured load" value="Unavailable" unit="" icon={Zap} colorClass="accent-secondary" />
                <StatCard title="Demo interval energy" value={demoStats.energy_kwh.toFixed(1)} unit="kWh" icon={Activity} colorClass="accent-secondary" />
                <StatCard title="Demo estimated CO₂e" value={demoStats.estimated_co2e_kg.toFixed(2)} unit="kg CO₂e" icon={Leaf} colorClass="accent-primary" />
                <StatCard title="Demo sample meters" value={demoStats.sample_meter_count} unit="fixtures" icon={AlertTriangle} colorClass="accent-warm" />
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '2rem' }}>
                <div className="glass-card" style={{ padding: '1.5rem', height: '450px' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '2rem' }}>
                        <h3 style={{ fontSize: '1.25rem', fontWeight: 600 }}>Sample load profile (kW)</h3>
                        <div style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>Separate illustrative profile; not part of interval estimate</div>
                    </div>
                    <ResponsiveContainer width="100%" height="80%">
                        <AreaChart data={data}>
                            <defs>
                                <linearGradient id="colorPower" x1="0" y1="0" x2="0" y2="1">
                                    <stop offset="5%" stopColor="#10b981" stopOpacity={0.3} />
                                    <stop offset="95%" stopColor="#10b981" stopOpacity={0} />
                                </linearGradient>
                            </defs>
                            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="rgba(255,255,255,0.05)" />
                            <XAxis dataKey="name" stroke="#64748b" fontSize={12} axisLine={false} tickLine={false} />
                            <YAxis stroke="#64748b" fontSize={12} axisLine={false} tickLine={false} />
                            <Tooltip
                                contentStyle={{ background: '#171b22', border: '1px solid var(--border-color)', borderRadius: '12px' }}
                                itemStyle={{ color: '#fff' }}
                            />
                            <Area type="monotone" dataKey="power" stroke="#10b981" fillOpacity={1} fill="url(#colorPower)" strokeWidth={3} />
                        </AreaChart>
                    </ResponsiveContainer>
                </div>

                <div className="glass-card" style={{ padding: '1.5rem', height: '450px' }}>
                    <h3 style={{ fontSize: '1.25rem', fontWeight: 600, marginBottom: '2rem' }}>Demo interval energy distribution (kWh)</h3>
                    <ResponsiveContainer width="100%" height="60%">
                        <PieChart>
                            <Pie
                                data={deptEmissions}
                                innerRadius={70}
                                outerRadius={95}
                                paddingAngle={8}
                                dataKey="value"
                            >
                                {deptEmissions.map((entry, index) => (
                                    <Cell key={`cell-${index}`} fill={entry.color} stroke="none" />
                                ))}
                            </Pie>
                            <Tooltip />
                        </PieChart>
                    </ResponsiveContainer>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', marginTop: '1.5rem' }}>
                        {deptEmissions.map(d => (
                            <div key={d.name} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                                    <div style={{ width: '10px', height: '10px', borderRadius: '3px', background: d.color }}></div>
                                    <span style={{ fontSize: '0.875rem', color: 'var(--text-muted)' }}>{d.name}</span>
                                </div>
                                <span style={{ fontWeight: 600 }}>{d.share.toFixed(1)}%</span>
                            </div>
                        ))}
                    </div>
                </div>
            </div>
        </>
    );
};

export default Dashboard;
