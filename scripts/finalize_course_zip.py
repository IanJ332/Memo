# SPDX-License-Identifier: MIT
"""Build and verify the private CS598 SAO final submission zip package.

Takes --video-url <URL> (and optional --slides, --paper, --readme, --output),
updates the private course README.md with the video URL, packages exact 3 root
entries (paper.pdf, slides.pdf, README.md) into the target submission zip,
and verifies the archive structure and non-empty contents.
"""
from __future__ import annotations

import argparse
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PAPER = ROOT / "MEMO_FINAL_DELIVERY" / "V4.0" / "MEMO_v4.0_Course_and_SafeOSE.pdf"
FALLBACK_PAPER = ROOT / "paper" / "v4" / "paper.pdf"
DEFAULT_SLIDES = ROOT / "MEMO_FINAL_DELIVERY" / "V4.0" / "MEMO_v4.0_Slides.pdf"
FALLBACK_SLIDES = ROOT / "presentation" / "slides.pdf"
DEFAULT_README = ROOT / "paper" / "course-submission" / "README.md"
DEFAULT_OUTPUT = ROOT / "MEMO_FINAL_DELIVERY" / "V4.0" / "CS598SAO_Final_netid.zip"

EXPECTED_ENTRIES = ["README.md", "paper.pdf", "slides.pdf"]


def _resolve_existing(primary: Path, fallback: Path, label: str) -> Path:
    if primary.is_file():
        return primary
    if fallback.is_file():
        return fallback
    raise FileNotFoundError(f"Could not find {label} at {primary} or {fallback}")


def update_course_readme(readme_path: Path, video_url: str) -> str:
    text = readme_path.read_text(encoding="utf-8")
    video_line = f"- **Presentation & Demo Video:** {video_url}"
    pattern = re.compile(r"^- \*\*Presentation & Demo Video:\*\* .*$", re.MULTILINE)
    if pattern.search(text):
        updated = pattern.sub(video_line, text)
    else:
        sep = "\n" if text.endswith("\n") else "\n\n"
        updated = f"{text}{sep}## Video\n\n{video_line}\n"
    readme_path.write_text(updated, encoding="utf-8", newline="\n")
    return updated


def build_and_verify_zip(paper_path: Path, slides_path: Path, readme_path: Path, output_path: Path) -> dict:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(paper_path, arcname="paper.pdf")
        zf.write(slides_path, arcname="slides.pdf")
        zf.write(readme_path, arcname="README.md")

    with zipfile.ZipFile(output_path, "r") as zf:
        names = sorted(zf.namelist())
        if names != EXPECTED_ENTRIES:
            raise AssertionError(f"Zip root entries mismatch: expected {EXPECTED_ENTRIES}, got {names}")
        sizes = {info.filename: info.file_size for info in zf.infolist()}
        for name in EXPECTED_ENTRIES:
            if sizes.get(name, 0) <= 0:
                raise AssertionError(f"Zip entry {name} is empty")
    return {"output": str(output_path), "entries": sizes}


def main() -> int:
    parser = argparse.ArgumentParser(description="Update private course README.md and build CS598SAO_Final_<netid>.zip.")
    parser.add_argument("--video-url", required=True, help="Recorded presentation/demo video URL.")
    parser.add_argument("--slides", type=Path, default=None, help="Optional path to slides PDF.")
    parser.add_argument("--paper", type=Path, default=None, help="Optional path to course paper PDF.")
    parser.add_argument("--readme", type=Path, default=DEFAULT_README, help="Private course README.md path.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Output zip path.")
    args = parser.parse_args()

    paper_path = args.paper if args.paper else _resolve_existing(DEFAULT_PAPER, FALLBACK_PAPER, "course paper PDF")
    slides_path = args.slides if args.slides else _resolve_existing(DEFAULT_SLIDES, FALLBACK_SLIDES, "slides PDF")
    if not paper_path.is_file():
        raise FileNotFoundError(f"Paper PDF not found: {paper_path}")
    if not slides_path.is_file():
        raise FileNotFoundError(f"Slides PDF not found: {slides_path}")
    if not args.readme.is_file():
        raise FileNotFoundError(f"Course README.md not found: {args.readme}")

    update_course_readme(args.readme, args.video_url)
    result = build_and_verify_zip(paper_path, slides_path, args.readme, args.output)
    print(f"VERIFIED {result['output']}")
    for name, size in result["entries"].items():
        print(f"  - {name}: {size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
