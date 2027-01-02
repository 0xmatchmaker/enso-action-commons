"""Exercise both offline pilots in isolation, including their local test suites."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


PILOTS = Path(__file__).resolve().parents[1] / "pilots"
EDITIONS = {
    "global-outlook": ("build.py", "Global-Outlook.html", "Checkpoints.csv"),
    "global-stress": (
        "build_stress.py",
        "Extreme-2027.html",
        "Stress-checks.csv",
        "December-water.csv",
        "History.csv",
    ),
}


class GlobalPilots(unittest.TestCase):
    def run_python(self, directory, *args):
        proc = subprocess.run(
            [sys.executable, *args],
            cwd=directory,
            capture_output=True,
            encoding="utf-8",
            timeout=30,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_offline_editions(self):
        # Use only sources and frozen inputs. Tests never rewrite the user's files.
        with tempfile.TemporaryDirectory() as tmp:
            for pilot, (script, *outputs) in EDITIONS.items():
                folder = Path(tmp) / pilot
                shutil.copytree(
                    PILOTS / pilot,
                    folder,
                    ignore=shutil.ignore_patterns(*outputs, "__pycache__", ".local"),
                )
                self.run_python(folder, script)
                self.run_python(folder, "-m", "unittest", "discover", "-v")
                for name in outputs:
                    with self.subTest(file=name):
                        self.assertEqual(
                            (PILOTS / pilot / name).read_bytes(),
                            (folder / name).read_bytes(),
                            f"Please rebuild {name} with {script}",
                        )
