import contextlib
import io
from pathlib import Path
import tempfile
import unittest
from fieldcheck import validate, main


class FieldCheckTests(unittest.TestCase):
    def run_csv(self, text, **kwargs):
        return validate(io.StringIO(text, newline=""), **kwargs)

    def test_quoted_multiline_and_comma(self):
        report = self.run_csv('id,note\n1,"hello, world\nsecond line"\n2,bye\n', required=["note"], unique=["id"])
        self.assertEqual(report, {"rows": 2, "error_count": 0, "errors": []})

    def test_header_problems(self):
        report = self.run_csv("id, id, \n1,2,3\n", required=["email"])
        self.assertEqual([e["code"] for e in report["errors"]], ["duplicate_header", "blank_header", "missing_column"])

    def test_required_unique_and_width(self):
        report = self.run_csv("id,name\n1,\n1,Bob\n2\n,Carol\n", required=["name"], unique=["id"])
        self.assertEqual([e["code"] for e in report["errors"]], ["empty_required_cell", "duplicate_value", "wrong_field_count", "empty_unique_cell"])

    def test_privacy_and_limit(self):
        report = self.run_csv("id\nsecret123\nsecret123\nsecret123\n", unique=["id"], limit=1)
        self.assertEqual(report["error_count"], 2)
        self.assertEqual(len(report["errors"]), 1)
        self.assertNotIn("secret123", repr(report))

    def test_semicolon(self):
        self.assertEqual(self.run_csv("id;name\n1;Alice\n", delimiter=";", required=["name"])["error_count"], 0)

    def test_bad_quotes(self):
        report = self.run_csv('id,note\n1,"unfinished')
        self.assertEqual(report["errors"][0]["code"], "invalid_csv")

    def test_empty_file(self):
        self.assertEqual(self.run_csv("")["errors"][0]["code"], "missing_header")

    def test_cli_bom_and_error(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "input.csv"
            path.write_text("id\n1\n", encoding="utf-8-sig")
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main([str(path), "--required", "id", "--json"]), 0)
                self.assertEqual(main([str(path), "--required", "name"]), 1)
                path.write_bytes(b"\xff")
                self.assertEqual(main([str(path)]), 2)


if __name__ == "__main__":
    unittest.main()
