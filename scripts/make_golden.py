"""Пересоздать эталонные .out из текущей реализации (запускать ТОЛЬКО на v1)."""

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GOLDEN = ROOT / "tests" / "golden"

for scenario in sorted(GOLDEN.glob("*.in")):
    with tempfile.TemporaryDirectory() as tmp:
        out = subprocess.run(
            [sys.executable, str(ROOT / "legacy_delivery.py")],
            input=scenario.read_text(encoding="utf-8"),
            capture_output=True, text=True, encoding="utf-8", cwd=tmp, check=False,
        ).stdout
    scenario.with_suffix(".out").write_text(out, encoding="utf-8")
    print("generated", scenario.with_suffix(".out").name)
