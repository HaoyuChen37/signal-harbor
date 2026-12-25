"""Re-render one still with Cycles CPU, compare decoded RGB, keep no extra image."""
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import argparse

root = Path(__file__).resolve().parents[1] / "SignalHarbor"


def rgb(path):
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-threads", "1", "-i", str(path),
           "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    data = subprocess.check_output(cmd)
    if len(data) != 1280 * 720 * 3:
        raise ValueError("Unexpected still dimensions")
    return data


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--frame", default=169, type=int, choices=(1, 61, 115, 169, 187))
    f = ap.parse_args().frame
    reference = rgb(root / "stills" / f"signal-{f:04d}.png")
    with tempfile.TemporaryDirectory() as tmp:
        cmd = [os.environ.get("BLENDER", "blender"), "--background", "--factory-startup",
               "--offline-mode", "--disable-autoexec", "-t", "2", "--python-exit-code", "31",
               str(root / "SignalHarbor.blend"), "-o", str(Path(tmp) / "frame-####"),
               "-F", "PNG", "-f", str(f)]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
        rendered = rgb(Path(tmp) / f"frame-{f:04d}.png")
    delta = [abs(x - y) for x, y in zip(reference, rendered)]
    print(f"RGB frame={f} channels={len(delta)} different={sum(x != 0 for x in delta)} "
          f"maximum={max(delta)} mean={sum(delta) / len(delta):.6f}")
    print("REFERENCE", hashlib.sha256(reference).hexdigest())
    print("RENDERED ", hashlib.sha256(rendered).hexdigest())
