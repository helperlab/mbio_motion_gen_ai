from pathlib import Path
from dataclasses import replace
from types import SimpleNamespace
import numpy as np
import pandas as pd
import mujoco as mj
from scipy.spatial.transform import Rotation as R
from . import reference as ref

ROOT = Path(__file__).resolve().parents[1]
GAIT = {p.stem: p for p in sorted((ROOT / "data/gait").glob("*.npz"))}
BONES = {p.stem: p for p in sorted((ROOT / "data/bones").glob("*.npz"))}
CHOICES = list(GAIT) + ["walk", "walk_mirror"] + list(BONES)


def select(lab, key):
    if key in GAIT:
        return ref.load_opensim_npz(GAIT[key])
    if key in ("walk", "walk_mirror"):
        return crop(lab.load_motion(key == "walk_mirror"), 450)
    if key not in BONES:
        raise ValueError("개인용 data/bones 파일과 선택값 확인 → " + str(CHOICES))
    with np.load(BONES[key]) as h:
        g = h["robot"]
        t = (
            np.arange(
                1
                + int(
                    50
                    * min((len(g) - 1) / 120, (len(h["pose_aa"]) - 1) / float(h["fps"]))
                )
            )
            / 50
        )
        rot = ref.resample_rotation(ref.human_root_rotation(h), float(h["fps"]), t)
        world = ref.resample(h["smpl_joints"], float(h["fps"]), t)
        q = np.deg2rad(
            ref.resample(g[:, 6:], 120, t)[
                :, [list(h["names"]).index(n) for n in ref.MJ_NAMES]
            ]
        )
        return ref.Motion(
            key,
            t,
            np.einsum("tji,tkj->tki", rot.as_matrix(), world).astype("f"),
            rot.as_quat(),
            q[:, lab.contract.mujoco_to_isaaclab][:, 23:29],
            dict(csv=str(h["csv"]), human_hz=float(h["fps"]), robot_hz=120),
            q,
            np.gradient(q, 0.02, axis=0),
            ref.resample(g[:, :3] / 100, 120, t),
            ref.resample_rotation(
                R.from_euler("xyz", g[:, 3:6], degrees=True), 120, t
            ).as_quat(),
            world,
        )


def skeleton(key):
    m = mj.MjModel.from_xml_path(
        str(ROOT / "assets/skeleton/skeleton_muscle_strong.xml")
    )
    with np.load(GAIT[key]) as z:
        names = list(z["joint_names"])
        Q = z["qpos"]
        assert names[0] == "root" and Q.shape[1] == len(names) + 6
        rows = np.zeros((len(Q), m.nq))
        rows[:, :7] = Q[:, :7]
        for i in range(1, m.njnt):
            rows[:, m.jnt_qposadr[i]] = Q[:, 6 + names.index(m.joint(i).name)]
        assert np.isfinite(rows).all() and np.allclose(
            np.linalg.norm(rows[:, 3:7], axis=1), 1, atol=1e-4
        )
        return m, rows, float(z["frequency"])


def initial(lab, m):
    lab.sim.reset(m)
    base = lab.sim.base_xyzw()
    a = R.from_euler(
        "z", ref.yaw(R.from_quat(base)) - ref.yaw(R.from_quat(m.human_root_xyzw[0]))
    )
    return base, a


def run(lab, m, n, mode=2, pipe=None, error=None):
    if error == "quat":
        m = replace(m, human_root_xyzw=m.human_root_xyzw[:, [3, 0, 1, 2]])
    if error == "order":
        pipe = SimpleNamespace(action_to_target=lambda a, c: c.default + a * c.scale)
    if error == "scale":
        pipe = SimpleNamespace(
            action_to_target=lambda a, c: c.default + a[c.isaaclab_to_mujoco]
        )
    if error == "history":
        pipe = SimpleNamespace(
            decoder_obs=lambda t, h: ref.Policy.decoder_obs(t, h[::-1])
        )
    s, x = ref.run_physics(
        lab.sim,
        lab.policy,
        m,
        mode,
        max_frames=n,
        pipeline=pipe,
        record_encoder_input=True,
    )
    if not s["simulated_frames"]:
        raise RuntimeError(s)
    return s, x


def perturb(m, kind, mask):
    j = m.local24.copy()
    rot, w = m.human_root_xyzw, m.wrists_il
    ids = np.arange(len(j))
    if kind == "noise":
        j += np.random.default_rng(42).normal(0, 0.02, j.shape)
    elif kind == "speed":
        ids = np.minimum((ids * 1.25).astype(int), len(j) - 1)
    elif kind == "mask":
        j = mask(j)
    elif kind == "drop":
        ids = np.where(ids % 25 < 5, np.maximum(0, ids - ids % 25 - 1), ids)
    else:
        raise ValueError(kind)
    return replace(m, local24=j[ids], human_root_xyzw=rot[ids], wrists_il=w[ids])


GROUPS = {
    "legs": list(range(12)),
    "waist": [12, 13, 14],
    "arms": [15, 16, 17, 18, 22, 23, 24, 25],
    "wrists": [19, 20, 21, 26, 27, 28],
}


def errors(lab, m, x):
    q = x["qpos"][:, lab.sim.qaddr]
    if m.g1_q is None:
        raise ValueError("G1 기준이 있는 짝을 선택하세요.")
    return np.rad2deg(q - m.g1_q[1 : len(q) + 1])


def evaluate(lab, m, result, rmse, score):
    s, x = result
    e = errors(lab, m, x)
    done = len(e) / s["requested_frames"]
    tilt = np.rad2deg(np.arccos(x["up_cosine"].clip(-1, 1))).mean()
    change = np.abs(np.diff(x["action_il"], axis=0)).mean() if len(e) > 1 else np.inf
    return dict(
        score=score(done, rmse(e), tilt, change),
        completion=done,
        rmse_deg=rmse(e),
        tilt_deg=tilt,
        delta_action=change,
        **{k: rmse(e[:, v]) for k, v in GROUPS.items()},
        stop=s["stop_reason"],
    )


# 화면 좌표로 투영한 뼈대는 GPU가 없는 런타임의 대체 영상에도 사용한다.
PARENTS = [
    -1,
    0,
    0,
    0,
    1,
    2,
    3,
    4,
    5,
    6,
    7,
    8,
    9,
    9,
    9,
    12,
    13,
    14,
    16,
    17,
    18,
    19,
    20,
    21,
]


def sticks(xyz, parents):
    from PIL import Image, ImageDraw

    im = Image.new("RGB", (320, 320), "#102239")
    d = ImageDraw.Draw(im)
    p = xyz - xyz[0]
    uv = np.c_[160 + 123 * (0.8 * p[:, 0] - 0.6 * p[:, 1]), 150 - 123 * p[:, 2]]
    for i, k in enumerate(parents):
        if k < 0:
            continue
        d.line([tuple(uv[i]), tuple(uv[k])], fill="#62e6ca", width=4)
        u, v = uv[i]
        d.ellipse((u - 3, v - 3, u + 3, v + 3), fill="#ffe39d")
    return np.asarray(im)


def frames(model, rows, fps, count):
    model.vis.quality.offsamples = 0
    d = mj.MjData(model)
    cam = mj.MjvCamera()
    cam.distance = 2.9
    cam.azimuth = 125
    cam.elevation = -12
    renderer = None
    try:
        try:
            renderer = mj.Renderer(model, 320, 320)
        except Exception as exc:
            print("OpenGL 대신 골격 표시", str(exc)[:90])
        for i in range(count):
            d.qpos[:] = rows[min(round(i * fps / 10), len(rows) - 1)]
            mj.mj_forward(model, d)
            cam.lookat[:] = d.qpos[:3]
            cam.lookat[2] = 0.87
            if renderer:
                renderer.update_scene(d, camera=cam)
                yield renderer.render().copy()
            else:
                yield sticks(d.xpos[1:], model.body_parentid[1:] - 1)
    finally:
        if renderer:
            renderer.close()


def video(lab, m, path, robots=None, key=None, seconds=4):
    import imageio.v2 as io
    from PIL import Image, ImageDraw
    from IPython.display import Video, display

    count = max(1, int(min(seconds, len(m.times) / 50) * 10))
    if key in GAIT:
        human = frames(*skeleton(key), count)
    else:
        human = (sticks(m.world24[i * 5], PARENTS) for i in range(count))

    def robot(x):
        n = min(count, (len(x["qpos"]) + 4) // 5)
        yield from frames(lab.sim.model, x["qpos"], 50, n)
        for _ in range(count - n):
            yield np.zeros((320, 320, 3), np.uint8)

    streams = {"Human": human, **{k: robot(v) for k, v in (robots or {}).items()}}
    with io.get_writer(
        str(path), fps=10, codec="libx264", pixelformat="yuv420p"
    ) as out:
        for i, row in enumerate(zip(*streams.values())):
            img = Image.fromarray(np.hstack(row))
            draw = ImageDraw.Draw(img)
            for k, label in enumerate(streams):
                draw.rectangle([320 * k, 0, 320 * k + 319, 20], fill="#112339")
                draw.text((320 * k + 8, 3), f"{label}   {i / 10:.1f} s", fill="white")
            out.append_data(np.asarray(img))
    display(Video(str(path), embed=True, width=min(960, len(streams) * 320)))


def crop(m, start):
    return replace(
        m,
        **{
            k: (v[start:] - v[start] if k == "times" else v[start:])
            for k, v in vars(m).items()
            if isinstance(v, np.ndarray)
        },
    )
