"""Synthetic interval-energy calculator; never estimates measured campus emissions."""

from datetime import datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from typing import Literal

FACTOR = json.loads(Path(__file__).with_name("demo_factor.json").read_text())
FIXTURE = json.loads(Path(__file__).with_name("demo_fixture.json").read_text())
PERIOD_START = datetime.fromisoformat(FIXTURE["period_start"])
PERIOD_END = datetime.fromisoformat(FIXTURE["period_end"])


class EnergyInterval(BaseModel):
    model_config = ConfigDict(extra="forbid")
    meter_id: str = Field(min_length=1, max_length=80)
    energy_kwh: Decimal = Field(ge=0, le=1_000_000, allow_inf_nan=False)
    interval_start: datetime
    interval_end: datetime
    origin: Literal["synthetic_fixture"] = "synthetic_fixture"
    energy_kind: Literal["interval_kwh"] = "interval_kwh"

    @field_validator("interval_start", "interval_end")
    @classmethod
    def aware(cls, value):
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Timezone-aware interval timestamps required")
        return value

    @model_validator(mode="after")
    def valid_interval(self):
        if not timedelta(0) < self.interval_end - self.interval_start <= timedelta(days=1):
            raise ValueError("Interval must be positive and at most 24 hours")
        return self


def calculate_demo(records: list[EnergyInterval], start: datetime, end: datetime):
    """Sum explicit interval kWh, not instantaneous kW or cumulative meter counters."""
    if not 1 <= len(records) <= 1000:
        raise ValueError("One to 1000 demonstration intervals required")
    if start.tzinfo is None or end.tzinfo is None or end - start != timedelta(days=1):
        raise ValueError("A timezone-aware 24-hour accounting period is required")
    by_meter = {}
    for item in records:
        if item.interval_start < start or item.interval_end > end:
            raise ValueError("Interval must be wholly within the stated period")
        by_meter.setdefault(item.meter_id, []).append(item)
    for items in by_meter.values():
        items.sort(key=lambda item: item.interval_start)
        if any(left.interval_end > right.interval_start for left, right in zip(items, items[1:])):
            raise ValueError("Duplicate/overlapping intervals would double count energy")
    energy = sum((record.energy_kwh for record in records), Decimal(0))
    # Versioned, explicitly synthetic factor from the original demo. Not a verified grid factor.
    co2e = (energy * Decimal(str(FACTOR["kg_co2e_per_kwh"]))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return {
        "status": "synthetic_demo",
        "data_source": "fixed synthetic interval fixture, not campus sensors",
        "period_start": start.isoformat(),
        "period_end": end.isoformat(),
        "energy_kwh": float(energy),
        "estimated_co2e_kg": float(co2e),
        "interval_count": len(records),
        "sample_meter_count": len(by_meter),
        "factor": FACTOR,
    }


def demo_stats():
    # Preserve the four illustrative building energy figures already in the UI,
    # but explicitly define their meaning as one day's synthetic interval kWh.
    samples = [
        EnergyInterval(meter_id=row["meter_id"], energy_kwh=Decimal(str(row["energy_kwh"])), interval_start=PERIOD_START, interval_end=PERIOD_END)
        for row in FIXTURE["buildings"]
    ]
    return {**calculate_demo(samples, PERIOD_START, PERIOD_END), "data_source": FIXTURE["source"]}


def live_unavailable():
    return {
        "status": "unavailable",
        "data_source": "unverified",
        "reason": "No verified interval energy provenance or applicable published emission factor is configured. Campus emissions cannot be calculated; historical instantaneous kW and unqualified meter values are not interval kWh.",
        "total_co2e_today": None,
        "energy_kwh_today": None,
        "active_devices": None,
        "efficiency_index": None,
        "anomalies": None,
        "factor": None,
    }
