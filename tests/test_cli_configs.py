import os
import subprocess
import sys
import time
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG_DIR = PROJECT_ROOT / "assets" / "configs"
SINGLE_CONFIG = CONFIG_DIR / "2_indices_master.yaml"
FOLDER_OUTPUTS = (
    PROJECT_ROOT / "assets" / "output",
    PROJECT_ROOT / "assets" / "output" / "indices",
)


class CliOutputTests(unittest.TestCase):
    def _run_cli(self, *args):
        environment = os.environ.copy()
        source_path = str(PROJECT_ROOT / "src")
        environment["PYTHONPATH"] = source_path + os.pathsep + environment.get("PYTHONPATH", "")
        result = subprocess.run(
            [sys.executable, str(PROJECT_ROOT / "src" / "main.py"), *args],
            cwd=PROJECT_ROOT,
            env=environment,
            capture_output=True,
            text=True,
            timeout=180,
        )
        self.assertEqual(
            result.returncode, 0, msg=f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
        )

    def _assert_new_files_over_1kb(self, output_dirs, started_ns, expected_count):
        new_files = [
            path
            for directory in output_dirs
            for path in directory.iterdir()
            if path.is_file() and path.stat().st_mtime_ns >= started_ns
        ]
        self.assertEqual(len(new_files), expected_count, f"New output files: {new_files}")
        for output_file in new_files:
            self.assertGreater(output_file.stat().st_size, 1024, str(output_file))

    @unittest.skipIf(
        os.environ.get("FETCHFLOW_SKIP_LIVE_TESTS") == "1", "live website integration test"
    )
    def test_config_file_creates_output_over_1kb(self):
        started_ns = time.time_ns()
        self._run_cli("--config", str(SINGLE_CONFIG))
        self._assert_new_files_over_1kb((PROJECT_ROOT / "assets" / "output",), started_ns, 1)

    @unittest.skipIf(
        os.environ.get("FETCHFLOW_SKIP_LIVE_TESTS") == "1", "live website integration test"
    )
    def test_config_folder_creates_outputs_over_1kb(self):
        started_ns = time.time_ns()
        self._run_cli("--folder", str(CONFIG_DIR))
        self._assert_new_files_over_1kb(FOLDER_OUTPUTS, started_ns, 3)


if __name__ == "__main__":
    unittest.main()
