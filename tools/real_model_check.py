"""Check the three-day pipeline with the distributed files and official models."""

import argparse
import json
import os
from pathlib import Path
import sys
import tempfile
from zipfile import ZipFile

import numpy as np


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path("outputs/real_check"))
    out = parser.parse_args().out
    out.mkdir(exist_ok=True, parents=True)
    os.environ.setdefault("MUJOCO_GL", "osmesa")
    root = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory() as tmp:
        with ZipFile(root / "downloads/course.zip") as archive:
            archive.extractall(tmp)
        sys.path.insert(0, tmp)
        from sonic_lab import start, course, lesson

        lab = start()
        group = course.select(lab, "Group1_P34_original")
        assert group.local24.shape[1:] == (24, 3)
        np.testing.assert_allclose(np.diff(group.times), 0.02)
        summary, trajectory = course.run(lab, group, 200)
        assert trajectory["token"].shape == (200, 64)
        assert np.isfinite(trajectory["qpos"]).all()
        walk = course.select(lab, "walk")
        runs = {
            "normal": course.run(lab, walk, 200),
            **lesson.run_cases(lab, walk, 200),
        }
        assert set(runs) == {"normal", "A", "B", "C", "D"}
        assert runs["normal"][0]["simulated_frames"] == 200
        report = {"group": summary, "walk": {k: r[0] for k, r in runs.items()}}
        (out / "results.json").write_text(json.dumps(report, indent=2))
        print({k: r[0]["simulated_frames"] for k, r in runs.items()})


if __name__ == "__main__":
    main()
