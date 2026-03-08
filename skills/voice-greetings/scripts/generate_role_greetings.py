#!/usr/bin/env python3
from __future__ import annotations

import argparse
import asyncio
import os
import shutil
import subprocess
from pathlib import Path

ROLE_LINES = {
    "master": "早上好，蛋总。我是总控 Master，负责全局拆解与交付推进。",
    "fe-dev": "早上好，我是前端专家 Fe-Dev，界面与交互我来兜底。",
    "be-dev": "早上好，我是后端专家 Be-Dev，接口、稳定性和业务逻辑由我守护。",
    "automator": "早上好，我是自动化专家 Automator，重复工作交给我，流程自动跑起来。",
}

ROLE_VOICES = {
    "master": "zh-CN-YunxiNeural",
    "fe-dev": "zh-CN-XiaoxiaoNeural",
    "be-dev": "zh-CN-YunjianNeural",
    "automator": "zh-CN-XiaoyiNeural",
}


async def synth_one(role: str, text: str, out_path: Path) -> None:
    import edge_tts  # type: ignore

    voice = ROLE_VOICES[role]
    communicate = edge_tts.Communicate(text=text, voice=voice, rate="+0%", volume="+0%")
    await communicate.save(str(out_path))


def merge_mp3(files: list[Path], out_path: Path) -> None:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg not found; cannot merge. Install ffmpeg or skip --merge")

    concat_txt = out_path.parent / "_concat_list.txt"
    concat_txt.write_text("".join([f"file '{f.resolve()}'\n" for f in files]), encoding="utf-8")
    try:
        subprocess.run(
            [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(out_path)],
            check=True,
            capture_output=True,
            text=True,
        )
    finally:
        if concat_txt.exists():
            concat_txt.unlink()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="./out", help="Output directory")
    parser.add_argument("--merge", action="store_true", help="Merge into greetings-all.mp3")
    args = parser.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    try:
        import edge_tts  # noqa: F401
    except Exception:
        print("Missing dependency: edge-tts")
        print("Install with: pip install edge-tts")
        return 2

    async def run_all() -> None:
        for role, line in ROLE_LINES.items():
            out_file = out_dir / f"{role}.mp3"
            await synth_one(role, line, out_file)
            print(f"Generated: {out_file}")

    asyncio.run(run_all())

    if args.merge:
        files = [out_dir / f"{r}.mp3" for r in ROLE_LINES]
        out_file = out_dir / "greetings-all.mp3"
        merge_mp3(files, out_file)
        print(f"Generated: {out_file}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
