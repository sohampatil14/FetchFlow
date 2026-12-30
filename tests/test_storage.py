import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from engine.storage import Storage


class StorageTests(unittest.TestCase):
    def test_saves_json_records(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            storage = Storage({"directory": temp_dir})
            storage.save(
                [{"name": "Example", "value": 42}],
                {"format": "json", "file": "records.json"},
            )

            output_files = list(Path(temp_dir).glob("records_*.json"))
            self.assertEqual(len(output_files), 1)
            actual = json.loads(output_files[0].read_text(encoding="utf-8"))
            self.assertEqual(actual, [{"name": "Example", "value": 42}])


if __name__ == "__main__":
    unittest.main()
