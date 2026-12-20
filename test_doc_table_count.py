import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).with_name("doc_table_count.py")
BASE = """Overview: 2 app endpoints.

## Endpoints

| Name | Description |
| --- | --- |
| app_first | One |
| app_second | Two with a \\| delimiter |
| other | Not counted |

## Another section
| Name | Description |
| --- | --- |
| app_third | Not counted |
"""


def run(text):
    with tempfile.TemporaryDirectory(dir=CLI.parent) as tmp:
        path = Path(tmp)/"README.md"
        path.write_text(text, encoding="utf8")
        return subprocess.run(
            [sys.executable, "-B", str(CLI), str(path), "--heading", "Endpoints",
             "--column", "Name", "--prefix", "app_", "--claim", "app endpoints"],
            capture_output=True, text=True, timeout=8,
        )


class TestTableCount(unittest.TestCase):
    def test_agrees(self):
        r = run(BASE)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "Claimed 2; found 2 matching table rows."))

    def test_count_differs(self):
        r = run(BASE.replace("2 app endpoints", "1 app endpoints"))
        self.assertEqual((r.returncode, r.stdout.strip()), (1, "Claimed 1; found 2 matching table rows."))

    def test_duplicate_matching_key_is_invalid(self):
        self.assertEqual(run(BASE.replace("app_second", "app_first")).returncode, 2)

    def test_rejects_missing_heading_or_duplicate_claim(self):
        self.assertEqual(run(BASE.replace("## Endpoints", "## Other")).returncode, 2)
        self.assertEqual(run("Overview: 3 app endpoints.\n\n"+BASE).returncode, 2)

    def test_fenced_text_is_ignored(self):
        self.assertEqual(run("~~~txt\n7 app endpoints.\n## Endpoints\n~~~\n\n"+BASE).returncode, 0)

    def test_rejects_malformed_rows(self):
        self.assertEqual(run(BASE.replace("| app_first | One |", "| app_first |")).returncode, 2)
