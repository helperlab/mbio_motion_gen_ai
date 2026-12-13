"""공식 자산 다운로드 (고정 리비전).

- NVlabs/GR00T-WholeBodyControl: 정책 파라미터 헤더, 시뮬레이터 설정, G1 MJCF/메쉬
- nvidia/GEAR-SONIC (Hugging Face): Encoder/Decoder ONNX, observation_config.yaml, 걷기 샘플

리비전은 07번 노트북이 Colab에서 검증한 값과 같습니다. 바꾸면 결과 재현성이 깨질 수 있습니다.
라이선스: 모델은 NVIDIA Open Model License, 코드/자산은 각 저장소 라이선스를 따릅니다.
이 저장소는 자산을 재배포하지 않고 실행 시 원본에서 내려받습니다.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import os
from pathlib import Path
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

GIT_REVISION = "4f5e118ae82e0448f2b2f441024d59fe74e0a4d9"
HF_REVISION = "6733128a3d8a523b1418b06bca3cdf61c8b0987f"
SAMPLE = "walk_forward_amateur_001__A001.pkl"
SAMPLE_MIRRORED = "walk_forward_amateur_001__A001_M.pkl"
MODEL_REL = Path("gear_sonic/data/robot_model/model_data/g1")
HEADER_REL = Path(
    "gear_sonic_deploy/src/g1/g1_deploy_onnx_ref/include/policy_parameters.hpp"
)
SIM_CONFIG_REL = Path(
    "gear_sonic/utils/mujoco_sim/wbc_configs/g1_29dof_sonic_model12.yaml"
)

RAW = f"https://raw.githubusercontent.com/NVlabs/GR00T-WholeBodyControl/{GIT_REVISION}"
MEDIA = f"https://media.githubusercontent.com/media/NVlabs/GR00T-WholeBodyControl/{GIT_REVISION}"
HF = f"https://huggingface.co/nvidia/GEAR-SONIC/resolve/{HF_REVISION}"


@dataclass
class Assets:
    root: Path
    repo: Path  # GR00T-WholeBodyControl 일부 사본
    model_dir: Path  # ONNX + observation_config.yaml
    sample_root: Path  # smpl_filtered/, robot_filtered/210531/

    @property
    def scene_xml(self) -> Path:
        return self.repo / MODEL_REL / "scene_43dof.xml"


def default_root() -> Path:
    if os.environ.get("SONIC_LAB_CACHE"):
        return Path(os.environ["SONIC_LAB_CACHE"])
    if Path("/content").exists():
        return Path("/content/sonic_assets")
    return Path.home() / ".cache" / "sonic_lab"


def download(url: str, path: Path) -> Path:
    path = Path(path)
    if path.exists() and path.stat().st_size > 100:
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    request = Request(url, headers={"User-Agent": "sonic-vibe-coding-lab"})
    with urlopen(request, timeout=120) as response:
        data = response.read()
    if data.startswith(b"version https://git-lfs.github.com/spec/v1"):
        raise ValueError(f"Git LFS pointer instead of actual asset: {url}")
    tmp = path.with_suffix(path.suffix + ".part")
    tmp.write_bytes(data)
    tmp.replace(path)
    return path


def prepare(
    root: Path | str | None = None,
    meshes: bool = True,
    mirrored: bool = True,
    quiet: bool = False,
) -> Assets:
    """필요한 공식 자산만 받습니다(ONNX 약 91 MB + 샘플 약 3 MB + G1 메쉬). 이미 있으면 재사용."""
    root = Path(root) if root is not None else default_root()
    repo, model_dir, sample_root = (
        root / "official_source",
        root / "models",
        root / "sample_data",
    )
    for relative in [
        HEADER_REL,
        SIM_CONFIG_REL,
        MODEL_REL / "scene_43dof.xml",
        MODEL_REL / "g1_29dof_with_hand.xml",
    ]:
        download(f"{RAW}/{relative.as_posix()}", repo / relative)
    if meshes:
        tree = ET.parse(repo / MODEL_REL / "g1_29dof_with_hand.xml")
        files = []
        for node in tree.findall("./asset/mesh"):
            name = node.attrib["file"]
            if Path(name).name != name:
                raise ValueError(f"Unexpected mesh filename: {name}")
            files.append(MODEL_REL / "meshes" / name)
        with ThreadPoolExecutor(max_workers=8) as pool:
            list(
                pool.map(
                    lambda rel: download(f"{MEDIA}/{rel.as_posix()}", repo / rel), files
                )
            )
    for filename in [
        "model_encoder.onnx",
        "model_decoder.onnx",
        "observation_config.yaml",
    ]:
        download(f"{HF}/{filename}", model_dir / filename)
    samples = [SAMPLE] + ([SAMPLE_MIRRORED] if mirrored else [])
    for sample in samples:
        for relative in [
            Path("smpl_filtered") / sample,
            Path("robot_filtered/210531") / sample,
        ]:
            download(f"{HF}/sample_data/{relative.as_posix()}", sample_root / relative)
    import hashlib

    for key, expected in CHECKSUMS.items():
        file = root / key
        if not mirrored and key.endswith("_M.pkl"):
            continue
        if not meshes and "/meshes/" in key:
            continue
        if hashlib.sha256(file.read_bytes()).hexdigest() != expected:
            raise ValueError(
                f"캐시 파일이 원본과 다릅니다. 해당 파일을 삭제한 뒤 다시 실행하세요 → {file}"
            )
    assets = Assets(root, repo, model_dir, sample_root)
    if not quiet:
        size = sum(p.stat().st_size for p in root.rglob("*") if p.is_file()) / 1e6
        print(
            f"공식 자산 준비 완료: {root} ({size:.0f} MB) | GitHub {GIT_REVISION[:8]} | HF {HF_REVISION[:8]}"
        )
    return assets


CHECKSUMS = {
    "models/observation_config.yaml": "466d05947c78af6c76388adfb86e3a2a77b2a1d921a64883ed3d085ebf58de1b",
    "models/model_encoder.onnx": "013ab0287236aa2721e13f1e936d699db982302d0de0bfcdae76d5c3245362d3",
    "models/model_decoder.onnx": "c7241a123eaa36b5d64bad19540efde93cac1ad443bd4572fd12ca99898118ed",
    "sample_data/smpl_filtered/walk_forward_amateur_001__A001_M.pkl": "49cbf3c604f78952474d3bcecb6bbc0b4a136eab78dc3ab8580869594383bb4f",
    "sample_data/smpl_filtered/walk_forward_amateur_001__A001.pkl": "f31a00cd23cedb9b6cc50805d912276234a35a40678529d726df3b1dec3682d8",
    "sample_data/robot_filtered/210531/walk_forward_amateur_001__A001_M.pkl": "7d9ec8a24acbb952cfce2048e2d3b5c156e8ae0c43e32443eb5ea42cbb22038e",
    "sample_data/robot_filtered/210531/walk_forward_amateur_001__A001.pkl": "005aaba3906fa6b99a8b4e89e9d01845d90c5699abf0b5072cc07b099e894f2b",
    "official_source/gear_sonic_deploy/src/g1/g1_deploy_onnx_ref/include/policy_parameters.hpp": "b9332adf07c2c9b75c9b1e0756e57c7a1c2a890d8bb0aa53c3f1905fb739b791",
    "official_source/gear_sonic/data/robot_model/model_data/g1/g1_29dof_with_hand.xml": "58c82f77753db54f8a6ca0a8e020e142b015d8587db6cfc442f9a75f2bc444c6",
    "official_source/gear_sonic/data/robot_model/model_data/g1/scene_43dof.xml": "274e7b3755dc1eedcf210af54d1c97749f31457d77ae2c499ec234e804065b21",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/right_ankle_roll_link.STL": "4b66222ea56653e627711b56d0a8949b4920da5df091da0ceb343f54e884e3a5",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/left_hand_thumb_2_link.STL": "3d8dbe5085acfc213d21aa8b0782e89cd79084e9678f3a85fc7b04a86b029db5",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/right_hand_middle_0_link.STL": "12ab4300c95e437e834f9aef772b3b431c671bf34338930b52ad11aef73bbd0d",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/left_wrist_roll_link.STL": "edc387c9a0ba8c2237e9b296d32531426fabeb6f53e58df45c76106bca74148c",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/left_ankle_roll_link.STL": "c4092af943141d4d9f74232f3cfa345afc6565f46a077793b8ae0e68b39dc33f",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/logo_link.STL": "8571a0a19bc4916fa55f91449f51d5fdefd751000054865a842449429d5f155b",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/pelvis.STL": "5ba6bbc888e630550140d3c26763f10206da8c8bd30ed886b8ede41c61f57a31",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/waist_yaw_link.STL": "2883f20e03f09b669b5b4ce10677ee6b5191c0934b584d7cbaef2d0662856ffb",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/right_hand_thumb_2_link.STL": "3f1bfb37668e8f61801c8d25f171fa1949e08666be86c67acad7e0079937cc45",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/left_hip_roll_link.STL": "91f25922ee8a7c3152790051bebad17b4d9cd243569c38fe340285ff93a97acf",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/left_hand_thumb_1_link.STL": "445c54a45bc13ce36001556f66bc0f49c83cb40321205ae4d676bb2874325684",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/right_ankle_pitch_link.STL": "15be426539ec1be70246d4d82a168806db64a41301af8b35c197a33348c787a9",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/left_wrist_yaw_link.STL": "83f8fb3a726bf9613d65dd14f0f447cb918c3c95b3938042a0c9c09749267d3b",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/waist_support_link.STL": "1fae9e1bb609848a1667d32eed8d6083ae443538a306843056a2a660f1b2926a",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/right_knee_link.STL": "63c4008449c9bbe701a6e2b557b7a252e90cf3a5abcf54cee46862b9a69f8ec8",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/left_elbow_link.STL": "fa752198accd104d5c4c3a01382e45165b944fbbc5acce085059223324e5bed3",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/right_hip_pitch_link.STL": "e4f3c99d7f4a7d34eadbef9461fc66e3486cb5442db1ec50c86317d459f1a9c6",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/left_hand_index_0_link.STL": "6b35f2f77211d5a366f0b9a4e47c4ee35e536731266f1a34e9efa12db579b892",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/left_shoulder_yaw_link.STL": "1aa97e9748e924336567992181f78c7cd0652fd52a4afcca3df6b2ef6f9e712e",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/right_hand_palm_link.STL": "86c0b231cc44477d64a6493e5a427ba16617a00738112dd187c652675b086fb9",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/waist_roll_link.STL": "34f0aa73f41131230be4d25876c944fdf6c24d62553f199ff8b980c15e8913df",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/right_shoulder_pitch_link.STL": "24cdb387e0128dfe602770a81c56cdce3a0181d34d039a11d1aaf8819b7b8c02",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/right_hand_index_0_link.STL": "12ab4300c95e437e834f9aef772b3b431c671bf34338930b52ad11aef73bbd0d",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/right_hip_yaw_link.STL": "e479c2936ca2057e9eb2f7dff6c189b7419d7b8484dea0b298cbb36a2a6aa668",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/left_shoulder_pitch_link.STL": "f0d1cfd02fcf0d42f95e678eeca33da3afbcc366ffba5c052847773ec4f31d52",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/left_hip_pitch_link.STL": "4725168105ee768ee31638ef22b53f6be2d7641bfd7cfefe803488d884776fa4",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/right_wrist_roll_link.STL": "a7ee9212ff5b94d6cb7f52bb1bbf3f352194d5b598acff74f4c77d340c5b344f",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/left_hand_index_1_link.STL": "9e315ebc8a7a0cb98e033985b586b20d81cf8aa761181ae61ce56fcb14077a06",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/right_elbow_link.STL": "1be925d7aa268bb8fddf5362b9173066890c7d32092c05638608126e59d1e2ab",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/left_hand_palm_link.STL": "23a486b75bd78a9bf03cec25d84d87f97f3dae038cf21a743b6d469b337e4004",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/right_hand_thumb_1_link.STL": "0a9a820da8dd10f298778b714f1364216e8a5976f4fd3a05689ea26327d44bf6",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/torso_link.STL": "e96d023f0368a4e3450b86ca5d4f10227d8141156a373e7da8cb3c93266523e0",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/left_hand_middle_0_link.STL": "6b35f2f77211d5a366f0b9a4e47c4ee35e536731266f1a34e9efa12db579b892",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/left_hip_yaw_link.STL": "a16d88aa6ddac8083aa7ad55ed317bea44b1fa003d314fba88965b7ed0f3b55b",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/right_hip_roll_link.STL": "4c254ef66a356f492947f360dd931965477b631e3fcc841f91ccc46d945d54f6",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/right_wrist_yaw_link.STL": "bc9dece2d12509707e0057ba2e48df8f3d56db0c79410212963a25e8a50f61a6",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/left_wrist_pitch_link.STL": "b251d8e05047f695d0f536cd78c11973cfa4e78d08cfe82759336cc3471de3a9",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/left_knee_link.STL": "8d92b9e3d3a636761150bb8025e32514c4602b91c7028d523ee42b3e632de477",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/right_wrist_pitch_link.STL": "d22f8f3b3127f15a63e5be1ee273cd5075786c3142f1c3d9f76cbf43d2a26477",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/left_shoulder_roll_link.STL": "fb9df21687773522598dc384f1a2945c7519f11cbc8bd372a49170316d6eee88",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/left_hand_thumb_0_link.STL": "a90c721661c0622685488a3c74d1e122c7da89242d3a1daef75edb83422d05e0",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/head_link.STL": "005fb67fbd3eff94aa8bf4a6e83238174e9f91b6721f7111594322f223724411",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/pelvis_contour_link.STL": "5cc5c2c7a312329e3feeb2b03d3fc09fc29705bd01864f6767e51be959662420",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/right_shoulder_roll_link.STL": "962b97c48f9ce9e8399f45dd9522e0865d19aa9fd299406b2d475a8fc4a53e81",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/left_ankle_pitch_link.STL": "d49e3abc6f5b12e532062cd575b87b5ef40cd2a3fc18f54a1ca5bba4f773d51d",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/right_hand_thumb_0_link.STL": "544298d0ea1088f5b276a10cc6a6a9e533efdd91594955fdc956c46211d07f83",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/left_hand_middle_1_link.STL": "9e315ebc8a7a0cb98e033985b586b20d81cf8aa761181ae61ce56fcb14077a06",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/right_hand_middle_1_link.STL": "c9c34efce4563cacdcfd29fc838a982976d40f5442c71219811dcbbf3923a33d",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/right_shoulder_yaw_link.STL": "a0b76489271da0c72461a344c9ffb0f0c6e64f019ea5014c1624886c442a2fe5",
    "official_source/gear_sonic/data/robot_model/model_data/g1/meshes/right_hand_index_1_link.STL": "c9c34efce4563cacdcfd29fc838a982976d40f5442c71219811dcbbf3923a33d",
    "official_source/gear_sonic/utils/mujoco_sim/wbc_configs/g1_29dof_sonic_model12.yaml": "28a7fb6b80692b081e880d11662a63fe179c7bb31354c3a98b9dbedc624abfae",
}
