"""Offline API and electricity-unit tests. No configured campus or cloud account."""
from datetime import datetime, timedelta
from decimal import Decimal
from unittest.mock import Mock
import json

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from backend.carbon import EnergyInterval, PERIOD_START, PERIOD_END, calculate_demo
from backend.main import app
from backend.models import SensorReading
from backend.mqtt_service import ingest_reading

client = TestClient(app)


def interval(**overrides):
    data = dict(meter_id="synthetic-meter", energy_kwh=Decimal("5.0"),
                interval_start=PERIOD_START, interval_end=PERIOD_START + timedelta(hours=1))
    return EnergyInterval(**{**data, **overrides})


def test_health():
    assert client.get("/").status_code == 200


def test_demo_auth_local_only():
    response = client.post("/token", data={"username": "admin", "password": "admin123"})
    assert response.status_code == 200
    headers = {"Authorization": "Bearer " + response.json()["access_token"]}
    assert client.get("/users/me", headers=headers).json()["role"] == "administrator"
    assert client.get("/users/me", headers={"Authorization": "Bearer not-a-valid-token"}).status_code == 401


def test_live_unavailable_does_not_invent_values_or_query_db(monkeypatch):
    from backend import database
    monkeypatch.setattr(database, "SessionLocal", Mock(side_effect=AssertionError("No database access permitted")))
    response = client.get("/stats/live")
    assert response.status_code == 503
    body = response.json()
    assert body["status"] == "unavailable"
    assert body["factor"] is None
    for key in ("total_co2e_today", "energy_kwh_today", "active_devices", "efficiency_index", "anomalies"):
        assert body[key] is None
    assert "instantaneous kW" in body["reason"]
    assert not database.SessionLocal.called


def test_demo_reference_calculation_and_version():
    response = client.get("/stats/demo")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "synthetic_demo"
    assert body["period_start"] == "2026-02-24T00:00:00+05:30"
    assert body["period_end"] == "2026-02-25T00:00:00+05:30"
    assert body["energy_kwh"] == 336.5
    assert body["estimated_co2e_kg"] == 286.03
    assert body["sample_meter_count"] == 4
    assert body["factor"]["id"] == "legacy-campus-demo-0.85-v1"
    assert body["factor"]["unit"] == "kg CO2e/kWh"
    assert body["factor"]["status"] == "synthetic_unverified"
    assert body["factor"]["source_publication_date"] is None
    assert "not an official" in body["factor"]["source"]


def test_interval_energy_not_instantaneous_power():
    result = calculate_demo([interval(energy_kwh=Decimal("2.0"))], PERIOD_START, PERIOD_END)
    assert result["energy_kwh"] == 2.0
    assert result["estimated_co2e_kg"] == 1.7


@pytest.mark.parametrize("bad", [-1, float("inf"), float("nan"), 1_000_001])
def test_invalid_energy_rejected(bad):
    with pytest.raises(ValidationError):
        interval(energy_kwh=bad)


@pytest.mark.parametrize("bad", [
    {"origin": "measured"}, {"energy_kind": "cumulative_kwh"},
    {"interval_start": datetime(2026, 2, 24)}, {"interval_end": PERIOD_START},
    {"power_kw": 4},
])
def test_unverified_or_malformed_energy_rejected(bad):
    with pytest.raises(ValidationError):
        interval(**bad)


def test_duplicate_overlap_period_and_size_rejected():
    item = interval()
    with pytest.raises(ValueError, match="overlapping"):
        calculate_demo([item, item], PERIOD_START, PERIOD_END)
    with pytest.raises(ValueError, match="wholly"):
        calculate_demo([interval(interval_start=PERIOD_START - timedelta(hours=1))], PERIOD_START, PERIOD_END)
    with pytest.raises(ValueError, match="1000"):
        calculate_demo([item] * 1001, PERIOD_START, PERIOD_END)
    second = interval(meter_id="synthetic-meter-2")
    assert calculate_demo([item, second], PERIOD_START, PERIOD_END)["energy_kwh"] == 10.0


def sensor_payload(**overrides):
    return {
        "device_id": "fixture-meter", "power_kw": 2, "energy_kwh": 99, "voltage_v": 230,
        "current_a": 9, "building": "fixture-site", "room": "fixture-room", "lat": 0, "lng": 0,
        "timestamp": "2026-02-24T00:00:00+00:00", "data_origin": "synthetic_simulator",
        **overrides,
    }


def test_sensor_ingest_persists_all_required_fields_as_unverified():
    db = Mock()
    ingest_reading(json.dumps(sensor_payload()).encode(), lambda: db)
    args = db.execute.call_args.args
    assert ":energy_kwh" in str(args[0])
    assert args[1]["energy_kwh"] == 99
    assert args[1]["data_origin"] == "synthetic_simulator"
    assert args[1]["energy_kind"] == "unknown"
    assert args[1]["voltage_v"] == 230
    db.commit.assert_called_once()
    db.close.assert_called_once()


@pytest.mark.parametrize("bad", [
    {"data_origin": "verified_campus"}, {"energy_kind": "interval_kwh"},
    {"power_kw": -1}, {"power_kw": True}, {"lat": 91}, {"energy_kwh": float("nan")},
    {"timestamp": "2026-02-24T00:00:00"}
])
def test_bad_sensor_records_never_reach_database(bad):
    session_factory = Mock(side_effect=AssertionError("Invalid reading reached persistence"))
    with pytest.raises(ValidationError):
        ingest_reading(json.dumps(sensor_payload(**bad)).encode(), session_factory)
    session_factory.assert_not_called()


def test_oversized_or_unavailable_storage_fails():
    with pytest.raises(ValueError, match="exceeds limit"):
        ingest_reading(b"X" * (16 * 1024 + 1), None)
    with pytest.raises(RuntimeError, match="not configured"):
        ingest_reading(json.dumps(sensor_payload()).encode(), None)
