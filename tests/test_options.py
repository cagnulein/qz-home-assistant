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


if __name__ == "__main__":
    unittest.main()
