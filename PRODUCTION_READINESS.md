# Production Readiness Checklist: DY Patil Carbon Dashboard

This prototype is **not ready for production accounting**. The earlier checklist describes intended capabilities; successful builds and mock tests do not verify a campus feed, access controls, or carbon inventory.

## 🔒 Security & Authentication
- [x] **JWT Implementation**: Standard bearer token system integrated into FastAPI.
- [ ] **Database Isolation**: Authorized live database, SSL and access controls not verified; no default remote connection.
- [ ] **CORS Configuration**: Current wildcard configuration is development-only; restrict and test production origins.
- [ ] **Environment Secrecy**: Verify that `JWT_SECRET` in Vercel settings is a long, random high-entropy string.

## ⚡ Performance & Scalability
- [x] **Time-Series Optimization**: Table `sensor_readings` utilizes indexing on `timestamp` and `device_id`.
- [x] **Client-Side Rendering**: Optimized Recharts implementation with data thinning.
- [x] **Monorepo Build**: Vercel configuration handles frontend as static assets and backend as serverless functions.

## 📊 Monitoring & Alerts
- [x] **Live Health Check**: `/` root endpoint returns system status.
- [x] **Anomaly Detection**: Rule-based system for power spikes and device timeouts is active.
- [x] **CI/CD Pipeline**: GitHub Actions set up for automated build and dependency verification.

## 🏗️ Infrastructure & Deployment
- [x] **GitHub Hosting**: [Source Code](https://github.com/JSR2406/Carbon-footprint-dashboard-)
- [x] **Frontend Hosting**: [Vercel App](https://dy-patil-carbon-dashboard-rho.vercel.app)
- [x] **Database Hosting**: Supabase Cloud
- [ ] **Data Retention Policy**: Implementation of an 18-month data archival script (Pending).

## 📡 Sensor Integration
- [ ] **MQTT Broker Connectivity**: Use only authorized private devices and authenticated transport; not tested live.
- [x] **Synthetic input**: Simulator records explicitly synthetic with unknown energy semantics; not included in live carbon totals.

---
**Status**: Synthetic prototype; measured-carbon endpoint unavailable (not production ready).
**Date**: Feb 24, 2026
**Lead AI Architect**: Antigravity

## Carbon accounting acceptance gates

- [x] Synthetic unit/reference calculation using versioned illustrative factor; no official claim.
- [x] No-measured-data behavior: explicit 503/null instead of fictitious live totals.
- [ ] Verified interval-meter contract/coverage; validated device identity, dates, regional factor source and scope; migration applied in authorized staging.
- [ ] Real authenticated accounts, secrets, alert/WS access, TLS, load/monitoring and recovery. No external service was accessed for this validation.
