"""Run from the repository root with Python 3.10+, ffprobe and Blender 4.5 LTS."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import platform
import struct
import subprocess
import zipfile


root = Path(__file__).resolve().parents[1]
project = root / "SignalHarbor"
cases = ("packed", "intact", "rest", "fork", "gap", "north", "south")
package_sha = "a75b8904a961e3460988ec4a43a08a11c6d1ea82bf2f09b725cd27a1db15d402"


def check_package():
    path = root / "SignalHarbor.zip"
    h = hashlib.sha256(path.read_bytes()).hexdigest()
    assert h == package_sha
    with zipfile.ZipFile(path) as z:
        assert len(z.namelist()) == 14 and not z.testzip()
        index = (project / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
        checks = {name: sha for sha, name in (row.split("  ", 1) for row in index)}
        assert len(checks) == 13
        assert set(z.namelist()) == {"SignalHarbor/" + n for n in [*checks, "SHA256SUMS.txt"]}
        for name in z.namelist():
            p = root / name
            assert p.is_file() and not p.is_symlink() and project in p.resolve().parents
            data = p.read_bytes()
            assert data == z.read(name), name
            if p.name != "SHA256SUMS.txt":
                assert hashlib.sha256(data).hexdigest() == checks[p.relative_to(project).as_posix()]
    print(f"PACKAGE files=14 matched=14 sha256={h}", flush=True)
    meta = json.loads((project / "manifest.json").read_text(encoding="utf-8"))
    for frame in meta["still_frames"]:
        data = (project / "stills" / f"signal-{frame:04d}.png").read_bytes()
        assert data.startswith(b"\x89PNG\r\n\x1a\n")
        assert struct.unpack(">II", data[16:24]) == (1280, 720)
    cmd = ["ffprobe", "-v", "error", "-count_frames", "-show_streams",
           "-of", "json", str(project / "SignalHarbor.mp4")]
    streams = json.loads(subprocess.check_output(cmd))["streams"]
    assert len(streams) == 1
    v = streams[0]
    assert v["codec_name"] == "h264" and v["pix_fmt"] == "yuv420p"
    assert (v["width"], v["height"]) == (1280, 720)
    assert v["avg_frame_rate"] == "24/1" and int(v["nb_read_frames"]) == 216
    assert abs(float(v["duration"]) - 9) < 0.0001
    print("VIDEO {} {}x{} fps={} frames={} seconds={} stills={}".format(
        v["codec_name"], v["width"], v["height"], v["avg_frame_rate"],
        v["nb_read_frames"], v["duration"], len(meta["still_frames"])), flush=True)


def check_scene(case):
    cmd = [os.environ.get("BLENDER", "blender"), "--background", "--factory-startup",
           "--offline-mode", "--disable-autoexec", "-t", "2", "--python-exit-code", "31",
           str(project / "SignalHarbor.blend"), "--python", str(root / "checks/scene.py"),
           "--", case]
    result = subprocess.run(cmd, cwd=root, stderr=subprocess.STDOUT, stdout=subprocess.PIPE,
                            text=True, errors="replace")
    if result.returncode:
        print(result.stdout[-1600:])
        raise SystemExit(result.returncode)
    rows = [line for line in result.stdout.splitlines() if line.startswith("CHECK ")]
    assert any(line.startswith("CHECK " + case + " ") for line in rows), case
    print(*rows, sep="\n", flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without Python optimization")
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", choices=cases + ("all", "files"), default="all")
    choice = parser.parse_args().case
    probe = subprocess.check_output(["ffprobe", "-version"], text=True).split()[2]
    print("ENV", platform.system(), platform.machine(), "Python", platform.python_version(), "ffprobe", probe)
    check_package()
    for c in (cases if choice == "all" else () if choice == "files" else (choice,)):
        check_scene(c)
    print("PASS", choice)
