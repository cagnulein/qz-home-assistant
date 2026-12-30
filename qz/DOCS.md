# QZ Fitness
Experimental: Bluetooth on Home Assistant OS has not yet been validated.

Add https://github.com/cagnulein/qz-home-assistant#feat/initial-addon to the Home Assistant add-on repositories, then install QZ Fitness. The first installation builds QZ locally and can take considerable time. Supported architectures: ARM64 and AMD64.

Configure your MQTT broker host, port, credentials and a unique device ID. Enable the MQTT integration in Home Assistant. For Mosquitto on Home Assistant the default hostname is core-mosquitto. Set device_name to the Bluetooth name of your equipment to select it explicitly.

QZ uses the host BlueZ service through D-Bus. Keep the host Bluetooth adapter within range of the equipment. ESPHome Bluetooth proxies are not supported by this package. Close other apps connected to the equipment during testing.

Advanced QZ settings can be edited in the add-on's public configuration folder, using a Home Assistant file editor or Samba. After the first start, open `app_configs/<repository-id>_qz/qz-settings.conf` (called `addon_configs` on older installations; the repository ID is assigned by Home Assistant). Stop the add-on before editing and restart it after saving. Add QZ setting keys using Qt INI syntax under `[General]`, for example `domyos_treadmill_sync_start=true`. Only use settings you understand; behavior depends on your equipment. The file is preserved across add-on restarts and updates and is included in app backups.

MQTT options are managed in the add-on Configuration tab and must not be added to `qz-settings.conf`. At startup, the add-on combines those options with the user file in a private runtime configuration; it does not change the user file or put the MQTT password in it. Changes QZ writes to its private runtime configuration are not copied back to the user file. Advanced settings can themselves contain private data, so restrict access to the file. Logs are available on the add-on Logs tab; treat them as private since upstream QZ may log settings.

QZ includes MQTT control commands, including treadmill movement. Use broker ACLs to restrict command publishing to trusted clients. This initial package does not add a read-only control mode.

The source is pinned to revision f5786562d2d3b47c4288434513b7c1432cf7829e from QZ PR #6392, including the late-equipment MQTT discovery correction. The PR remains unmerged; hardware validation is pending.

## Hardware acceptance tests
- Start with equipment powered off, then turn it on.
- Confirm connection and live speed, distance and heart rate where available.
- Verify equipment-specific entities, including inclination for treadmills.
- Turn equipment off/on and restart the add-on.
- Restart Home Assistant and the broker; verify recovery.
- Verify other Home Assistant Bluetooth integrations continue to operate.
