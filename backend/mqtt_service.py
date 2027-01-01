import asyncio
import json
import os
from paho.mqtt import client as mqtt_client
from backend.database import SessionLocal
from backend.models import SensorReading

broker = os.getenv("MQTT_BROKER", "localhost")
port = 1883
topic = "campus/sensors/+/data"

def ingest_reading(payload_bytes, session_factory):
    """Persist bounded, unverified input; never treat a sender's claim as measured provenance."""
    if len(payload_bytes) > 16 * 1024:
        raise ValueError("Sensor payload exceeds limit")
    reading = SensorReading.model_validate_json(payload_bytes)
    if session_factory is None:
        raise RuntimeError("Database is not configured")
    from sqlalchemy import text
    db = session_factory()
    try:
        db.execute(
            text("""INSERT INTO sensor_readings
                (device_id, power_kw, energy_kwh, voltage_v, current_a, building,
                 room, lat, lng, timestamp, data_origin, energy_kind)
                VALUES (:device_id, :power_kw, :energy_kwh, :voltage_v, :current_a, :building,
                 :room, :lat, :lng, :timestamp, :data_origin, :energy_kind)"""),
            reading.model_dump()
        )
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def connect_mqtt():
    if SessionLocal is None:
        raise RuntimeError("DATABASE_URL not configured; MQTT ingestion disabled")

    def on_connect(client, userdata, flags, rc):
        if rc == 0:
            print("Connected to MQTT Broker!")
            client.subscribe(topic)
        else:
            print(f"Failed to connect, return code {rc}")

    def on_message(client, userdata, msg):
        try:
            ingest_reading(msg.payload, SessionLocal)
            print("Stored unverified sensor reading (not used for carbon accounting)")
        except Exception:
            # Do not leak raw payload, coordinates, DB host or credentials in logs.
            print("Sensor reading rejected or storage unavailable")

    client = mqtt_client.Client()
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(broker, port)
    return client

if __name__ == '__main__':
    client = connect_mqtt()
    client.loop_forever()
