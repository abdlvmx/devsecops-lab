import runpy
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[1]
module = runpy.run_path(str(REPO_ROOT / "service-info.py"))
is_valid_port = module["is_valid_port"]
validate_service = module["validate_service"]
main = module["main"]
parse_args = module["parse_args"]

class IsValidPortTests(unittest.TestCase):
    def test_valid_ports(self):
        for port in (1, 443, 65535):
            with self.subTest(port=port):
                self.assertTrue(is_valid_port(port))

    def test_ports_outside_range(self):
        for port in (0, 70000, -1):
            with self.subTest(port=port):
                self.assertFalse(is_valid_port(port))

    def test_boolean_is_not_a_port(self):
        self.assertFalse(is_valid_port(True))


class ValidateServiceTests(unittest.TestCase):
    def test_valid_service(self):
        service = {"name": "https", "port": 443, "encrypted": True}
        self.assertIsNone(validate_service(service, 1))

    def test_non_object_is_rejected(self):
        self.assertEqual(
            validate_service("not an object", 1),
            "ERROR: service #1 must be a JSON object",
        )

    def test_missing_key_is_reported(self):
        service = {"name": "https", "port": 443}
        self.assertEqual(
            validate_service(service, 1),
            "ERROR: service #1 is missing keys: encrypted",
        )

    def test_wrong_field_type_is_reported(self):
        service = {"name": "https", "port": "443", "encrypted": True}
        self.assertEqual(
            validate_service(service, 1),
            "ERROR: service #1 field 'port' must be of type int",
        )

    def test_out_of_range_port_is_reported(self):
        service = {"name": "https", "port": 70000, "encrypted": True}
        self.assertEqual(
            validate_service(service, 1),
            "ERROR: service #1 port must be between 1 and 65535",
        )

    def test_blank_name_is_rejected(self):
        service = {"name": "   ", "port": 443, "encrypted": True}
        self.assertEqual(
            validate_service(service, 1),
            "ERROR: service #1 name must not be empty",
        )

class MainFileErrorTests(unittest.TestCase):
    def test_missing_file_prints_error_and_exits_with_one(self):
        with TemporaryDirectory() as temp_dir:
            missing_path = Path(temp_dir) / "missing.json"
            output = StringIO()

            with redirect_stdout(output):
                with self.assertRaises(SystemExit) as error:
                    main(str(missing_path))

            self.assertEqual(error.exception.code, 1)
            self.assertEqual(output.getvalue().strip(), f"ERROR: {missing_path} was not found",)

    def test_invalid_json_prints_error_and_exits_with_one(self):
        with TemporaryDirectory() as temp_dir:
            invalid_path = Path(temp_dir) / "invalid.json"
            invalid_path.write_text("[\n", encoding="utf-8")
            output = StringIO()

            with redirect_stdout(output):
                with self.assertRaises(SystemExit) as error:
                    main(str(invalid_path))

            self.assertEqual(error.exception.code, 1)
            self.assertEqual(output.getvalue().strip(), "ERROR: Invalid JSON on line 2")

    def test_json_object_is_rejected_when_list_is_expected(self):
        with TemporaryDirectory() as temp_dir:
            object_path = Path(temp_dir) / "object.json"
            object_path.write_text('{"name":"https"}', encoding="utf-8")
            output = StringIO()

            with redirect_stdout(output):
                with self.assertRaises(SystemExit) as error:
                    main(str(object_path))

            self.assertEqual(error.exception.code, 1)
            self.assertEqual(output.getvalue().strip(), "ERROR: expected a JSON list of services")

    def test_valid_json_prints_service_results_and_summary(self):
        with TemporaryDirectory() as temp_dir:
            valid_path = Path(temp_dir) / "services.json"
            valid_path.write_text(

                '[{"name":"https","port":443,"encrypted":true},'
                '{"name":"http","port":80,"encrypted":false}]\n',
                encoding="utf-8",
            )
            output = StringIO()

            with redirect_stdout(output):
                main(str(valid_path))

            self.assertEqual(
                output.getvalue().strip(),
                "OK: https on port 443 is encrypted\n"
                "REVIEW: http on port 80 is unencrypted\n"
                "Unencrypted services found: 1",
            )

class ParseArgsTests(unittest.TestCase):
    def test_default_services_file(self):
        with patch("sys.argv", ["service-info.py"]):
            args = parse_args()

        self.assertEqual(args.services_file, "services.json")

    def test_explicit_services_file(self):
        with patch("sys.argv", ["service-info.py", "custom_services.json"]):
            args = parse_args()
        self.assertEqual(args.services_file, "custom_services.json")

if __name__ == "__main__":
    unittest.main()
