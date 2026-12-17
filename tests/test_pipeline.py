"""Offline checks for the student distribution."""

import io
import json
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
DOWNLOADS = ROOT / "downloads"
COURSE = ROOT / "course"


def test_drive_notebooks():
    files = sorted((COURSE / "notebooks").glob("*.ipynb"))
    assert [p.name[:4] for p in files] == ["Day1", "Day2", "Day3"]
    with ZipFile(DOWNLOADS / "Student_Kit.zip") as kit:
        for path in files:
            inside = "notebooks/student/" + path.name
            assert (
                kit.read(inside)
                == path.read_bytes()
                == (DOWNLOADS / inside).read_bytes()
            )
            cells = json.loads(path.read_text())["cells"]
            code = ["".join(c["source"]) for c in cells if c["cell_type"] == "code"]
            assert "/content/drive/MyDrive/mbio_motion_gen_ai" in code[0]
            assert "course.zip" in code[0]
            assert any("raise NotImplementedError" in s for s in code)
            for source in code:
                compile(source, path.name, "exec")
        assert not any("solution" in s.lower() for s in kit.namelist())


def test_shared_files():
    with ZipFile(DOWNLOADS / "Student_Kit.zip") as kit:
        data = kit.read("course.zip")
    assert data == (DOWNLOADS / "course.zip").read_bytes()
    with ZipFile(io.BytesIO(data)) as archive:
        assert archive.testzip() is None
        assert not any("data/bones/" in s for s in archive.namelist())
        for path in [
            *(COURSE / "sonic_lab").glob("*.py"),
            *(COURSE / "data").rglob("*.npz"),
            COURSE / "assets/preview.mp4",
        ]:
            assert (
                archive.read(path.relative_to(COURSE).as_posix()) == path.read_bytes()
            )
