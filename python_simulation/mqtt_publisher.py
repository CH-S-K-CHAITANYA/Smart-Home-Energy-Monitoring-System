"""
python_simulation/mqtt_publisher.py
-------------------------------------
Simulates the ESP32 publishing energy readings to an MQTT broker.

If paho-mqtt is installed and a broker is reachable, it publishes
real MQTT messages.  If not, it prints what would be published so
the simulation still runs without a network dependency.

Usage (standalone):
    python -m python_simulation.mqtt_publisher

Or from main.py with MQTTPublisher injected into EnergySimulator.

Public MQTT brokers you can test with (no signup):
    broker.hivemq.com      port 1883
    test.mosquitto.org     port 1883
    mqtt.eclipseprojects.io port 1883
"""

import json
import time
import threading
from datetime import datetime


MQTT_BROKER  = "broker.hivemq.com"
MQTT_PORT    = 1883
MQTT_TOPIC   = "iot/home/energy"
MQTT_TIMEOUT = 5   # seconds connect timeout


class MQTTPublisher:
    """
    Wraps paho-mqtt with graceful fallback to dry-run mode.
    Thread-safe: uses a background thread for the network loop.
    """

    def __init__(self, broker: str = MQTT_BROKER, port: int = MQTT_PORT,
                 topic: str = MQTT_TOPIC):
        self.broker   = broker
        self.port     = port
        self.topic    = topic
        self._client  = None
        self._dry_run = False
        self._connect()

    # ── Private ──────────────────────────────────────────────────────────────

    def _connect(self):
        try:
            import paho.mqtt.client as mqtt

            def on_connect(client, userdata, flags, rc):
                if rc == 0:
                    print(f"[MQTT] Connected to {self.broker}:{self.port}")
                else:
                    print(f"[MQTT] Connect failed (rc={rc}) – switching to dry-run")
                    self._dry_run = True

            def on_publish(client, userdata, mid):
                pass   # silent – don't flood terminal

            client_id = f"py_energy_monitor_{int(time.time())}"
            self._client = mqtt.Client(client_id=client_id)
            self._client.on_connect = on_connect
            self._client.on_publish  = on_publish
            self._client.connect_async(self.broker, self.port, keepalive=60)
            self._client.loop_start()    # background thread
            time.sleep(1.5)              # allow on_connect to fire

        except ImportError:
            print("[MQTT] paho-mqtt not installed – running in dry-run mode.")
            print("       Install: pip install paho-mqtt --break-system-packages")
            self._dry_run = True
        except Exception as e:
            print(f"[MQTT] Connection error: {e} – dry-run mode")
            self._dry_run = True

    # ── Public ───────────────────────────────────────────────────────────────

    def publish(self, payload: dict) -> bool:
        """
        Publish a sensor reading as a JSON MQTT message.

        Parameters
        ----------
        payload : dict
            Sensor reading dictionary (from SensorReading.to_dict()).

        Returns
        -------
        bool
            True if published (or dry-run), False on error.
        """
        payload["published_at"] = datetime.now().isoformat()
        message = json.dumps(payload)

        if self._dry_run:
            print(f"[MQTT DRY-RUN] → {self.topic}")
            print(f"  {message}")
            return True

        try:
            result = self._client.publish(self.topic, message, qos=0, retain=False)
            return result.rc == 0
        except Exception as e:
            print(f"[MQTT] Publish error: {e}")
            return False

    def disconnect(self):
        if self._client and not self._dry_run:
            self._client.loop_stop()
            self._client.disconnect()
            print("[MQTT] Disconnected.")


# ── Standalone test ───────────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
    from python_simulation.sensor import EnergySensor

    print("MQTT Publisher – standalone test (30 messages)")
    sensor = EnergySensor(mode="normal")
    pub    = MQTTPublisher()

    for i in range(30):
        r = sensor.read(1.0)
        ok = pub.publish(r.to_dict())
        print(f"[{i+1:02d}] P={r.power_w:.1f}W  E={r.energy_kwh:.6f}kWh  "
              f"alert={r.alert}  published={ok}")
        time.sleep(1)

    pub.disconnect()
    print("Done.")