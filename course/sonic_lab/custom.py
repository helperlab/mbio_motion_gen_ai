"""Read user-supplied SOMA BVH and optional matching Unitree G1 CSV."""

import hashlib
from pathlib import Path
import re

import numpy as np
import pandas as pd
from scipy.spatial.transform import Rotation as R
from . import reference as ref

# Corresponds to reference.SMPL_NAMES. Hand points are approximated by middle knuckles.
SOMA = (
    "Hips LeftLeg RightLeg Spine1 LeftShin RightShin Spine2 LeftFoot RightFoot "
    "Chest LeftToeBase RightToeBase Neck1 LeftShoulder RightShoulder Head "
    "LeftArm RightArm LeftForeArm RightForeArm LeftHand RightHand "
    "LeftHandMiddle1 RightHandMiddle1"
).split()


def _frames(path):
    """Read the declared channel order. Position channels replace the static offset."""
    text = path.read_text(encoding="utf-8-sig")
    parts = re.split(r"(?m)^\s*MOTION\s*$", text, maxsplit=1)
    if len(parts) != 2:
        raise ValueError("BVH MOTION 구역이 없습니다.")
    header, rows = parts
    lines = rows.strip().splitlines()
    count = int(lines[0].split(":")[1])
    dt = float(lines[1].split(":")[1])
    if count < 3 or len(lines) - 2 != count or not 1 / 240.1 <= dt <= 1 / 20:
        raise ValueError("BVH 프레임 수와 Frame Time을 확인하세요.")
    hz = 120.0 if abs(dt - 1 / 120) < 1e-6 else 1 / dt
    data = np.array([line.split() for line in lines[2:]], dtype=float)
    if not np.isfinite(data).all():
        raise ValueError("BVH 좌표에 결측값이 있습니다.")
    stack, poses, rotations = [], {}, {}
    joint = offset = None
    column = 0
    for line in header.splitlines():
        tokens = line.split()
        if not tokens:
            continue
        tag = tokens[0]
        if tag in ("ROOT", "JOINT"):
            joint = tokens[1]
            if joint in poses:
                raise ValueError("중복 관절 " + joint)
            offset = None
        elif tag == "End":
            joint = None
        elif tag == "{":
            if not stack and joint is None:
                raise ValueError("BVH ROOT가 없습니다.")
            stack.append(joint)
        elif tag == "}":
            stack.pop()
        elif tag == "OFFSET":
            offset = np.array(tokens[1:], float)
        elif tag == "CHANNELS":
            names = tokens[2:]
            if not stack or len(names) != int(tokens[1]) or len(names) not in (3, 6):
                raise ValueError("SOMA BVH 관절 채널을 확인하세요.")
            axes = "".join(x[0] for x in names[-3:])
            if sorted(axes) != list("XYZ") or names[-3:] != [
                a + "rotation" for a in axes
            ]:
                raise ValueError("BVH 회전 채널 오류")
            if len(names) == 6 and names[:3] != ["Xposition", "Yposition", "Zposition"]:
                raise ValueError("BVH 위치 채널 오류")
            values = data[:, column : column + len(names)]
            column += len(names)
            if offset is None or offset.shape != (3,) or column > data.shape[1]:
                raise ValueError("BVH OFFSET 또는 열 수 오류")
            pos = (
                values[:, :3]
                if len(names) == 6
                else np.broadcast_to(offset, (count, 3)).copy()
            )
            rot = R.from_euler(axes, values[:, -3:], degrees=True)
            if len(stack) > 1:
                parent = stack[-2]
                pos = poses[parent] + rotations[parent].apply(pos)
                rot = rotations[parent] * rot
            poses[joint] = pos
            rotations[joint] = rot
    if stack or column != data.shape[1]:
        raise ValueError("BVH 관절 계층과 열 수가 맞지 않습니다.")
    missing = set(SOMA) - poses.keys()
    if missing:
        raise ValueError("필수 관절 누락 " + ", ".join(sorted(missing)))
    # SOMA cm, Y up -> m, Z up. Derive pelvis axes from its rigid child offsets.
    xyz = np.stack([poses[k] for k in SOMA], axis=1)
    world = xyz[:, :, [0, 2, 1]] * np.array([0.01, -0.01, 0.01])

    def unit(v):
        norm = np.linalg.norm(v, axis=1, keepdims=True)
        if np.any(norm < 1e-6):
            raise ValueError("골반 방향을 계산할 수 없습니다.")
        return v / norm

    left = unit(world[:, 1] - world[:, 2])
    forward = unit(np.cross(left, world[:, 3] - world[:, 0]))
    up = np.cross(forward, left)
    root = R.from_matrix(np.stack([forward, left, up], axis=2))
    torso = np.linalg.norm(world[:, 15] - world[:, 0], axis=1)
    if not np.isfinite(world).all() or not 0.2 < np.median(torso) < 1.2:
        raise ValueError("SOMA cm 단위와 골격을 확인하세요.")
    return hz, world, root


def _robot(path, count, hz, t):
    df = pd.read_csv(path)
    root = ["root_" + kind + axis for kind in ["translate", "rotate"] for axis in "XYZ"]
    joints = [name + "_dof" for name in ref.MJ_NAMES]
    missing = set(["Frame", *root, *joints]) - set(df.columns)
    if missing:
        raise ValueError("G1 CSV 열 누락 " + ", ".join(sorted(missing)))
    if (
        hz != 120
        or len(df) != count
        or not np.all(np.diff(df.Frame.to_numpy(float)) == 1)
    ):
        raise ValueError(
            "같은 동작의 120 Hz BVH와 연속된 같은 수의 CSV 프레임이 필요합니다."
        )
    g = df[root + joints].to_numpy(float)
    if not np.isfinite(g).all():
        raise ValueError("CSV에 결측값이 있습니다.")
    q = np.deg2rad(ref.resample(g[:, 6:], 120, t))
    if np.max(np.abs(q)) > 2 * np.pi:
        raise ValueError("G1 관절각 단위를 확인하세요.")
    return dict(
        g1_q=q,
        g1_dq=np.gradient(q, 0.02, axis=0),
        g1_root=ref.resample(g[:, :3] / 100, 120, t),
        g1_root_xyzw=ref.resample_rotation(
            R.from_euler("xyz", g[:, 3:6], degrees=True), 120, t
        ).as_quat(),
    )


def convert(path, csv, contract, key):
    hz, points, root = _frames(path)
    t = np.arange(int(np.floor((len(points) - 1) * 50 / hz + 1e-8)) + 1) / 50
    if len(t) < 51:
        raise ValueError("1초 이상인 동작을 선택하세요.")
    world = ref.resample(points, hz, t)
    rot = ref.resample_rotation(root, hz, t)
    local = np.einsum("tji,tkj->tki", rot.as_matrix(), world - world[:, :1]).astype("f")
    robot = _robot(csv, len(points), hz, t) if csv else {}
    wrists = (
        robot["g1_q"][:, contract.mujoco_to_isaaclab][:, 23:29]
        if csv
        else np.zeros((len(t), 6))
    )
    return ref.Motion(
        key,
        t,
        local,
        rot.as_quat(),
        wrists.astype("f"),
        dict(source="SOMA", source_hz=hz, source_frames=len(points), paired=bool(csv)),
        world24=world,
        **robot,
    )


def discover(home, contract):
    folder = Path(home) / "custom_motions"
    folder.mkdir(exist_ok=True, parents=True)
    motions, issues = {}, []
    paths = sorted(
        p
        for p in folder.rglob("*")
        if p.is_file() and p.suffix.lower() in (".csv", ".bvh")
    )
    siblings = {}
    for p in paths:
        siblings.setdefault((p.parent, p.stem, p.suffix.lower()), []).append(p)
    for path in paths:
        label = path.relative_to(folder).as_posix()
        suffix = ".bvh" if path.suffix.lower() == ".csv" else ".csv"
        pairs = siblings.get((path.parent, path.stem, suffix), [])
        if path.suffix.lower() == ".csv":
            if not pairs:
                issues.append(label + " · 같은 폴더에 동명 SOMA BVH가 필요합니다.")
            continue
        try:
            if len(pairs) > 1:
                raise ValueError("같은 이름의 CSV는 하나만 두세요.")
            digest = hashlib.sha256(label.encode())
            for p in [path, *pairs]:
                digest.update(p.read_bytes())
            key = "custom_" + path.stem[:60] + "_" + digest.hexdigest()[:10]
            motion = convert(path, pairs[0] if pairs else None, contract, key)
            motion.metadata["file"] = label
            motions[key] = motion
        except (
            OSError,
            ValueError,
            KeyError,
            IndexError,
            TypeError,
            OverflowError,
        ) as error:
            issues.append(
                f"{label} · {str(error)[:145]} · SOMA BVH 형식과 동명 CSV를 확인하세요."
            )
    return motions, issues
