"""Repair millisecond ties in staged B03 WebM audio without re-encoding."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def packets(path):
    result = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_packets", "-show_data_hash", "sha256",
        "-show_entries", "packet=codec_type,pts,dts,data_hash:stream=time_base",
        "-of", "json", str(path),
    ])
    data = json.loads(result)
    if any(s["time_base"] != "1/1000" for s in data["streams"]):
        raise ValueError(f"Expected millisecond WebM timestamps: {path}")
    streams = {"audio": [], "video": []}
    for pkt in data["packets"]:
        if pkt["pts"] != pkt["dts"]:
            raise ValueError(f"Unexpected reordered stream: {path}")
        streams[pkt["codec_type"]].append((pkt["pts"], pkt["data_hash"]))
    if not all(streams.values()):
        raise ValueError(f"Incomplete movie: {path}")
    return streams


def repair(path):
    expected = packets(path)
    audio = expected["audio"]
    changed = 0
    for i in range(1, len(audio)):
        pts, digest = audio[i]
        corrected = max(pts, audio[i - 1][0] + 1)
        if corrected - pts > 2:
            raise ValueError(f"Audio drift exceeds 2 ms: {path}")
        if corrected != pts:
            audio[i] = (corrected, digest)
            changed += 1
    if not changed:
        return 0
    with TemporaryDirectory(dir=path.parent) as folder:
        output = Path(folder) / path.name
        subprocess.run([
            "ffmpeg", "-v", "error", "-nostdin", "-i", str(path), "-map", "0",
            "-c", "copy", "-bsf:a", r"setts=ts=if(eq(N\,0)\,TS\,max(TS\,PREV_OUTPTS+1))",
            str(output),
        ], check=True)
        if packets(output) != expected:
            raise ValueError(f"Movie payload or timeline changed: {path}")
        output.replace(path)
    return changed


def prepare(project):
    project = project.resolve()
    if project.is_relative_to(Path(__file__).resolve().parents[2]):
        raise ValueError("請指定倉庫外的遊戲生成目錄")
    for chapter in (15, 28, 29):
        path = project / "game" / "duet" / f"{chapter}.webm"
        if not path.resolve().is_relative_to(project) or path.is_symlink():
            raise ValueError(path)
        print(path.name, repair(path), "audio timestamps adjusted")


if __name__ == "__main__":
    prepare(Path(sys.argv[1]))
