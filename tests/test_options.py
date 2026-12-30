import importlib.util
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("qz_run", Path(__file__).parents[1] / "qz/run.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class OptionsTest(unittest.TestCase):
    def test_persistent_configuration_and_argument_boundaries(self):
        with tempfile.TemporaryDirectory() as root:
            args = runner.configure(dict(mqtt_host="broker", mqtt_password="secret",
                                         device_name="Domyos T540B"), root)
            self.assertEqual(args[-2:], ["-name", "Domyos T540B"])
            self.assertNotIn("secret", args)
            config = Path(root) / "Roberto Viola/qDomyos-Zwift.conf"
            self.assertIn('mqtt_password="secret"', config.read_text())
            self.assertEqual(config.stat().st_mode & 0o777, 0o600)
            runner.configure(dict(mqtt_host="other"), root)
            self.assertIn('mqtt_password=""', config.read_text())

    def test_invalid_broker_or_topic(self):
        for options in (dict(mqtt_host=""), dict(mqtt_host="broker", mqtt_port=70000),
                        dict(mqtt_host="broker", mqtt_deviceid="a/#")):
            with tempfile.TemporaryDirectory() as root:
                with self.assertRaises(ValueError):
                    runner.configure(options, root)

    def test_ini_escaping(self):
        self.assertEqual(runner.ini_value('a"b\\c\nd'),
                         '"a\\"b\\\\c\\nd"')
        self.assertEqual(runner.ini_value("@String(test)"), '"@@String(test)"')

    def test_custom_settings_survive_restarts_and_mqtt_updates(self):
        with tempfile.TemporaryDirectory() as root, tempfile.TemporaryDirectory() as public:
            custom = Path(public) / "qz-settings.conf"
            custom.write_text('[General]\ndomyos_treadmill_sync_start=true\n[Group]\ntext="a,b"\n')
            for host in ("first", "second"):
                runner.configure(dict(mqtt_host=host, mqtt_password="secret"), root, public)
                generated = (Path(root) / "Roberto Viola/qDomyos-Zwift.conf").read_text()
                self.assertIn('domyos_treadmill_sync_start=true', generated)
                self.assertIn('[Group]\ntext="a,b"', generated)
                self.assertIn('mqtt_host="' + host + '"', generated)
                self.assertNotIn("secret", custom.read_text())
            self.assertEqual(custom.read_text(), '[General]\ndomyos_treadmill_sync_start=true\n[Group]\ntext="a,b"\n')

    def test_first_start_creates_editable_template(self):
        with tempfile.TemporaryDirectory() as root, tempfile.TemporaryDirectory() as public:
            runner.configure(dict(mqtt_host="broker"), root, public)
            self.assertEqual((Path(public) / "qz-settings.conf").read_text(), "[General]\n")

    def test_no_general_and_conflicting_mqtt(self):
        self.assertIn('[General]\nmqtt_host="broker"',
                      runner.build_settings(dict(mqtt_host="broker"), '[Other]\nx=1\n'))
        for custom in ('[General]\nmqtt_password=secret\n', '[General]\n[General]\n'):
            with self.assertRaises(ValueError):
                runner.build_settings(dict(mqtt_host="broker"), custom)


if __name__ == "__main__":
    unittest.main()
