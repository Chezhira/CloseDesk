import json
import shutil

import pytest

from engine import root, run


def test_demo_reference(tmp_path):
    for day, expected in [("21", (6000, 4000, 4000)), ("22", (8000, 6000, 5600))]:
        source = root / "inputs" / ("2026-11-" + day)
        folder = shutil.copytree(source, tmp_path / source.name)
        result = run(folder)
        assert (result["cm"], result["est"], result["gl"]) == expected
        assert result["residual"] == 0
        path = folder / "control.json"
        control = json.loads(path.read_text())
        control["manual"][0] += 1
        path.write_text(json.dumps(control))
        with pytest.raises(ValueError, match="Manual benchmark"):
            run(folder)
