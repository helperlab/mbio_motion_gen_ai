"""Synthetic inputs only. No downloaded motions are required for CI."""

from types import SimpleNamespace
from pathlib import Path
import sys
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "course"))
from sonic_lab import custom, reference as ref

CONTRACT = SimpleNamespace(mujoco_to_isaaclab=np.arange(29))


def fixture(folder):
    folder.mkdir(parents=True)
    offsets = {
        "LeftLeg": "10 0 0",
        "RightLeg": "-10 0 0",
        "Spine1": "0 10 0",
        "Head": "0 60 0",
    }
    lines = [
        "HIERARCHY",
        "ROOT Hips",
        "{",
        "OFFSET 0 0 0",
        "CHANNELS 6 Xposition Yposition Zposition Zrotation Yrotation Xrotation",
    ]
    for joint in custom.SOMA[1:]:
        lines.extend(
            [
                "JOINT " + joint,
                "{",
                "OFFSET " + offsets.get(joint, "0 0 0"),
                "CHANNELS 3 Zrotation Yrotation Xrotation",
                "}",
            ]
        )
    lines.extend(["}", "MOTION", "Frames: 121", "Frame Time: 0.008333"])
    lines.extend(f"{i} 100 0" + " 0" * 72 for i in range(121))
    (folder / "test.bvh").write_text("\n".join(lines))
    csv = {"Frame": np.arange(121)}
    csv.update({"root_" + k + a: 0 for k in ("translate", "rotate") for a in "XYZ"})
    csv.update(
        {name + "_dof": i for i, name in reversed(list(enumerate(ref.MJ_NAMES)))}
    )
    return pd.DataFrame(csv)


def test_motion_paths(tmp_path):
    assert custom.discover(tmp_path, CONTRACT) == ({}, [])
    folder = tmp_path / "custom_motions/demo"
    frame = fixture(folder)
    motions, issues = custom.discover(tmp_path, CONTRACT)
    assert not issues
    (m,) = motions.values()
    assert m.local24.shape == (51, 24, 3) and m.g1_q is None
    np.testing.assert_allclose(m.local24[:, 0], 0)
    np.testing.assert_allclose(m.world24[-1, 0], [1.2, 0, 1])
    np.testing.assert_allclose(m.local24[0, 1], [0, 0.1, 0], atol=1e-6)
    assert not m.wrists_il.any()
    frame.to_csv(folder / "test.csv", index=False)
    paired, issues = custom.discover(tmp_path, CONTRACT)
    assert not issues and set(motions).isdisjoint(paired)
    (m,) = paired.values()
    np.testing.assert_allclose(m.g1_q[0], np.deg2rad(np.arange(29)))
    np.testing.assert_allclose(m.wrists_il[0], m.g1_q[0, 23:])


def test_bad_inputs_are_isolated(tmp_path):
    folder = tmp_path / "custom_motions/demo"
    frame = fixture(folder)
    (folder / "bad.bvh").write_text("not a motion")
    frame.to_csv(folder / "orphan.csv", index=False)
    motions, issues = custom.discover(tmp_path, CONTRACT)
    assert len(motions) == 1 and len(issues) == 2
    for bad in [
        frame.iloc[:-1],
        frame.drop(columns=["left_knee_joint_dof"]),
        frame.assign(root_translateX=np.inf),
    ]:
        bad.to_csv(folder / "test.csv", index=False)
        motions, issues = custom.discover(tmp_path, CONTRACT)
        assert not motions and len(issues) == 3
