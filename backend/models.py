from pydantic import BaseModel, ConfigDict, Field, field_validator
from datetime import datetime
from typing import Literal, Optional


class SensorReading(BaseModel):
    """Unverified raw sensor payload; kWh semantics are not assumed."""
    model_config = ConfigDict(extra="forbid")
    device_id: str = Field(min_length=1, max_length=80)
    power_kw: float = Field(ge=0, le=1_000_000, allow_inf_nan=False, strict=True)
    energy_kwh: float = Field(ge=0, le=1_000_000_000, allow_inf_nan=False, strict=True)
    voltage_v: float = Field(ge=0, le=10_000, allow_inf_nan=False, strict=True)
    current_a: float = Field(ge=0, le=100_000, allow_inf_nan=False, strict=True)
    building: str = Field(min_length=1, max_length=120)
    room: str = Field(min_length=1, max_length=120)
    lat: float = Field(ge=-90, le=90, allow_inf_nan=False, strict=True)
    lng: float = Field(ge=-180, le=180, allow_inf_nan=False, strict=True)
    timestamp: datetime
    data_origin: Literal["unknown", "synthetic_simulator"] = "unknown"
    energy_kind: Literal["unknown"] = "unknown"

    @field_validator("timestamp")
    @classmethod
    def aware(cls, value):
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Sensor timestamp must include timezone")
        return value


class CarbonMetric(BaseModel):
    device_id: str
    co2e_kg_hour: Optional[float] = None
    total_co2e_kg: Optional[float] = None
    ef: Optional[float] = None
    factor_id: Optional[str] = None
    status: Literal["unavailable", "synthetic_demo"] = "unavailable"
