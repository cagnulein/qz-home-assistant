"""Translate Supervisor options into persistent QZ settings and start QZ."""
import json
import os
import re
from pathlib import Path


def ini_value(value):
    # Qt INI quoted strings: protect separators, newlines and backslashes.
    value = str(value).replace("\\", "\\\\").replace('"', '\\"')
    value = value.replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")
    if value.startswith("@"):
        value = "@" + value
    return '"' + value + '"'


MANAGED_KEYS = frozenset(("mqtt_host", "mqtt_port", "mqtt_username", "mqtt_password", "mqtt_deviceid"))


def build_settings(options, custom):
    """Overlay Supervisor-owned settings on a Qt INI file without re-encoding it."""
    values = {key: options.get(key, "") for key in
              ("mqtt_host", "mqtt_username", "mqtt_password")}
    values.update(mqtt_port=int(options.get("mqtt_port", 1883)),
                  mqtt_deviceid=options.get("mqtt_deviceid", "qz"))
    injected = "".join(key + "=" + ini_value(value) + "\n" for key, value in values.items())
    lines = custom.splitlines(keepends=True)
    general = False
    found = False
    result = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            general = stripped == "[General]"
            if general:
                if found:
                    raise ValueError("Duplicate [General] section in qz-settings.conf")
                found = True
                result.append(line if line.endswith("\n") else line + "\n")
                result.append(injected)
                continue
        if general and not stripped.startswith(("#", ";")):
            key = re.split(r"\s*=", stripped, maxsplit=1)[0]
            if key in MANAGED_KEYS:
                raise ValueError("Configure MQTT via Home Assistant, not qz-settings.conf")
        result.append(line)
    if not found:
        result.insert(0, "[General]\n" + injected + "\n")
    return "".join(result)


def configure(options, root, public_root=None):
    host = options["mqtt_host"]
    port = int(options.get("mqtt_port", 1883))
    if not host or not 1 <= port <= 65535:
        raise ValueError("A broker host and valid MQTT port are required")
    deviceid = options.get("mqtt_deviceid", "qz")
    if not deviceid or any(c in deviceid for c in "/+#"):
        raise ValueError("MQTT device ID must be a nonempty topic segment")
    settings = Path(root) / "Roberto Viola" / "qDomyos-Zwift.conf"
    settings.parent.mkdir(parents=True, exist_ok=True)
    custom = ""
    if public_root is not None:
        Path(public_root).mkdir(parents=True, exist_ok=True)
        custom_path = Path(public_root) / "qz-settings.conf"
        if not custom_path.exists():
            custom_path.write_text("[General]\n", encoding="utf-8")
        custom = custom_path.read_text(encoding="utf-8")
    content = build_settings(options, custom)
    fd = os.open(settings, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as target:
        target.write(content)
    settings.chmod(0o600)
    args = ["qdomyos-zwift", "-no-gui", "-no-console",
            "-no-virtual-device-bluetooth"]
    if options.get("device_name"):
        args += ["-name", options["device_name"]]
    return args


if __name__ == "__main__":
    with open("/data/options.json") as source:
        options = json.load(source)
    args = configure(options, os.environ.get("XDG_CONFIG_HOME", "/data/config"), "/config")
    os.execvp(args[0], args)
