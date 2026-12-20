"""Check that the configured add-on stays alive without a display/adapter.

QZ can defer SIGTERM while no adapter is available. Termination here is cleanup,
not the assertion: an early exit (including a crash) always fails the test.
"""
import json
from pathlib import Path
import subprocess
import tempfile

Path("/data/options.json").write_text(json.dumps({
    "mqtt_host": "127.0.0.1", "mqtt_port": 1883, "mqtt_deviceid": "ci"
}))
with tempfile.TemporaryFile(mode="w+") as output:
    process = subprocess.Popen(
        ["python3", "/usr/local/lib/qz/run.py"],
        stdout=output, stderr=subprocess.STDOUT)
    try:
        try:
            status = process.wait(timeout=15)
        except subprocess.TimeoutExpired:
            pass
        else:
            raise AssertionError(f"Add-on exited early: {status}")
        output.seek(0)
        log = output.read()
        print(log)
        assert "mqtt_deviceid" in log and "ci" in log, "Options not loaded"
        assert "MQTT Client" in log, "MQTT initialization not reached"
        print("HEADLESS_STARTUP_OK: add-on remained alive for 15 seconds")
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
