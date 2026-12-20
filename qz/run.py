"""Translate Supervisor options into persistent QZ settings and start QZ."""
import json
import os
from pathlib import Path


def ini_value(value):
    # Qt INI quoted strings: protect separators, newlines and backslashes.
    value = str(value).replace("\\", "\\\\").replace('"', '\\"')
    value = value.replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")
    if value.startswith("@"):
        value = "@" + value
    return '"' + value + '"'


def configure(options, root):
    host = options["mqtt_host"]
    port = int(options.get("mqtt_port", 1883))
    if not host or not 1 <= port <= 65535:
        raise ValueError("A broker host and valid MQTT port are required")
    deviceid = options.get("mqtt_deviceid", "qz")
    if not deviceid or any(c in deviceid for c in "/+#"):
        raise ValueError("MQTT device ID must be a nonempty topic segment")
    settings = Path(root) / "Roberto Viola" / "qDomyos-Zwift.conf"
    settings.parent.mkdir(parents=True, exist_ok=True)
    values = {key: options.get(key, "") for key in
              ("mqtt_host", "mqtt_username", "mqtt_password")}
    values.update(mqtt_port=port, mqtt_deviceid=deviceid)
    settings.write_text("[General]\n" + "".join(
        key + "=" + ini_value(value) + "\n" for key, value in values.items()))
    settings.chmod(0o600)
    args = ["qdomyos-zwift", "-no-gui", "-no-console",
            "-no-virtual-device-bluetooth"]
    if options.get("device_name"):
        args += ["-name", options["device_name"]]
    return args


if __name__ == "__main__":
    with open("/data/options.json") as source:
        options = json.load(source)
    args = configure(options, os.environ.get("XDG_CONFIG_HOME", "/data/config"))
    os.execvp(args[0], args)
