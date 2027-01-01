# DY Patil Carbon Dashboard

Prototype campus electricity/carbon dashboard for DY Patil College of Engineering, Akurdi. Current data is synthetic; measured campus emissions are unavailable.

## 🚀 Features
- **Demonstration**: Fixed interval-energy fixture with a versioned, unverified demonstration coefficient. MQTT payload ingestion is unverified and not used for emissions.
- **Sample map**: Illustrative marker only, not measured campus location or emissions.
- **Prototype rules**: Threshold alerts, not validated AI insights.
- **Microservices Architecture**: Dockerized components including EMQX (MQTT), TimescaleDB, and FastAPI.

## 🚀 Deployment & Infrastructure
- **Frontend**: [Vercel Deployment](https://dy-patil-carbon-dashboard-rho.vercel.app)
- **Database**: Supabase Protected Postgres
- **Backend**: FastAPI (Ready for Railway/Vercel)

## 🛠️ Supabase Configuration
The backend supports an explicitly configured database, but current connectivity and measured data are not verified. Leave DATABASE_URL unset for offline demo/API tests. For an authorized private instance only, configure:
```env
DATABASE_URL=postgresql://user:password@your-authorized-host:5432/database?sslmode=require
```

## 🏗️ Architecture
- **Sensors/Simulator**: Publishes data to EMQX broker on `campus/sensors/+/data`.
- **Backend**: Listens to MQTT, persists to TimescaleDB, and broadcasts to Frontend via WebSockets.
- **Frontend**: Shared fixed demo factor and interval fixture; no live telemetry connection or synthetic fallback presented as live.

## 🛠️ Setup Instructions

### Prerequisites
- **Node.js**: v18 or higher
- **Python**: 3.10 or higher
- **Docker & Docker Compose**: (Optional, for full stack orchestration)

### 1. Local Development Setup

#### Backend
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```
Copy `.env.example` to `.env` (or create one) and configure:
```env
DATABASE_URL=your_supabase_url
JWT_SECRET=your_secret
MQTT_BROKER=localhost
```
Run the server:
```bash
uvicorn backend.main:app --reload
```

#### Frontend
```bash
cd frontend
npm install
```
Configure `.env`:
```env
VITE_API_BASE_URL=http://localhost:8000
VITE_WS_BASE_URL=ws://localhost:8000
```
Run the development server:
```bash
npm run dev
```

### 2. Docker Setup (Recommended)
You can spin up the entire infrastructure (MQTT Broker, TimescaleDB, Redis, and Backend) using Docker:
```bash
docker-compose up --build
```
The services will be available at:
- Frontend: `http://localhost:5173`
- Backend API: `http://localhost:8000`
- EMQX Dashboard: `http://localhost:18083`

### 3. Data Simulation
For isolated local MQTT ingestion testing only, run the simulator. Its inputs are labelled synthetic and their energy semantics unknown; they never feed measured carbon totals. Do not point it at a real or public broker:
```bash
python tools/sensor-simulator.py
```

## 📄 License
MIT License - DY Patil College of Engineering Lab Project.


## Data provenance and calculation

The **fixed synthetic fixture** is 24 Feb 2026 IST (midnight-to-midnight): four illustrative one-day interval-energy values sum to 336.5 kWh. The original repository's **0.85 kg CO₂e/kWh** is versioned as `legacy-campus-demo-0.85-v1` in `backend/demo_factor.json`, explicitly unverified with no publication date or official source. Multiplying 336.5 kWh × 0.85 yields **286.03 kg CO₂e** after decimal half-up rounding. This is an electricity-only demonstration, not a campus GHG inventory, actual emissions or claimed savings. The Web UI and `/stats/demo` share the factor and fixture. Other sample load (kW), weekly and device charts are separate illustrative examples.

`/stats/live` returns **503 with null metrics** because existing records do not establish interval energy, source provenance, coverage or applicable verified emission factors. Instantaneous kW is never summed and presented as kWh. Cumulative or unknown-semantic energy cannot be summed without a verified metering contract. `backend/migrations/002_unverified_provenance.sql` is a draft migration that marks historical records unknown and makes the older hourly view unavailable (NULL); it has not been applied to a real database. New raw MQTT inputs are bounded, have timezone-aware timestamps and are tagged unknown or synthetic. No verified/source identity can be self-asserted by a payload.

## Offline checks

```bash
pip install -r requirements.txt -r requirements-dev.txt
python -m pytest tests -q
cd frontend
npm ci
node --test src/demo-data.test.js
npm run build
```

Before any measured accounting, require a reviewed interval/cumulative meter contract, missing-data and period coverage policy, an official region/date/version-specific factor and inventory boundary, real authenticated account/device access and private transport, corrected demo authentication/alert/WebSocket authorization, migration review, actual data checks, security/load/recovery and verified deployment.
