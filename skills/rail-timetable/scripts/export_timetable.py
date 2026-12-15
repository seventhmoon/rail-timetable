#!/usr/bin/env python3
"""Zero-pip SVG to Vector PDF and High-DPI PNG exporter for `rail-timetable`."""

from __future__ import annotations
import argparse
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Optional, Tuple

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "google-chrome",
    "google-chrome-stable",
    "chromium",
    "chromium-browser",
]


def _find_chrome() -> Optional[str]:
    for cand in CHROME_CANDIDATES:
        if "/" in cand:
            if Path(cand).exists():
                return cand
        else:
            found = shutil.which(cand)
            if found:
                return found
    return None


def _parse_svg_dimensions(svg_path: Path) -> Tuple[int, int]:
    txt = svg_path.read_text(encoding="utf-8", errors="replace")[:2000]
    m = re.search(r'viewBox=["\']\s*([-\d.]+)\s+([-\d.]+)\s+([\d.]+)\s+([\d.]+)\s*["\']', txt)
    if m:
        return (max(100, int(math.ceil(float(m.group(3))))), max(100, int(math.ceil(float(m.group(4))))))
    mw = re.search(r'width=["\']([\d.]+)', txt)
    mh = re.search(r'height=["\']([\d.]+)', txt)
    if mw and mh:
        return (int(math.ceil(float(mw.group(1)))), int(math.ceil(float(mh.group(1)))))
    return (1200, 1600)


def export_png(svg_path: Path, png_path: Path, scale: float = 2.0) -> str:
    """Export SVG to high-DPI PNG using available local renderer."""
    png_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = _parse_svg_dimensions(svg_path)

    resvg = shutil.which("resvg")
    if resvg:
        subprocess.run([resvg, "--zoom", str(scale), str(svg_path), str(png_path)], check=True)
        return "resvg"

    rsvg = shutil.which("rsvg-convert")
    if rsvg:
        subprocess.run(
            [rsvg, "-z", str(scale), "-f", "png", "-o", str(png_path), str(svg_path)],
            check=True,
        )
        return "rsvg-convert"

    chrome = _find_chrome()
    if chrome:
        svg_body = svg_path.read_text(encoding="utf-8")
        wrapper = (
            "<!doctype html><html><head><meta charset='utf-8'>"
            f"<style>html,body{{margin:0;padding:0;width:{w}px;height:{h}px;overflow:hidden;background:#fff;}}"
            "svg{display:block;width:100%;height:100%;}</style></head>"
            f"<body>{svg_body}</body></html>"
        )
        with tempfile.TemporaryDirectory() as td:
            html_file = Path(td) / "render.html"
            html_file.write_text(wrapper, encoding="utf-8")
            subprocess.run(
                [
                    chrome,
                    "--headless",
                    "--disable-gpu",
                    "--hide-scrollbars",
                    f"--window-size={w},{h}",
                    f"--force-device-scale-factor={scale}",
                    f"--screenshot={png_path}",
                    html_file.as_uri(),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        return Path(chrome).name

    inkscape = shutil.which("inkscape")
    if inkscape:
        dpi = int(round(96.0 * scale))
        subprocess.run(
            [inkscape, str(svg_path), f"--export-filename={png_path}", f"--export-dpi={dpi}"],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return "inkscape"

    ql = shutil.which("qlmanage")
    if ql:
        max_dim = int(round(max(w, h) * scale))
        with tempfile.TemporaryDirectory() as td:
            subprocess.run([ql, "-t", "-s", str(max_dim), "-o", td, str(svg_path)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            cand = Path(td) / f"{svg_path.name}.png"
            if cand.exists():
                shutil.move(str(cand), str(png_path))
                return "qlmanage"

    raise RuntimeError("No local SVG->PNG backend found (install Chrome, resvg, librsvg, or Inkscape).")


def export_pdf(svg_path: Path, pdf_path: Path) -> str:
    """Export SVG to crisp vector PDF."""
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = _parse_svg_dimensions(svg_path)

    rsvg = shutil.which("rsvg-convert")
    if rsvg:
        subprocess.run([rsvg, "-f", "pdf", "-o", str(pdf_path), str(svg_path)], check=True)
        return "rsvg-convert"

    chrome = _find_chrome()
    if chrome:
        svg_body = svg_path.read_text(encoding="utf-8")
        wrapper = (
            "<!doctype html><html><head><meta charset='utf-8'>"
            f"<style>@page{{size:{w}px {h}px;margin:0;}}"
            f"html,body{{margin:0;padding:0;width:{w}px;height:{h}px;overflow:hidden;}}"
            "svg{display:block;width:100%;height:100%;}</style></head>"
            f"<body>{svg_body}</body></html>"
        )
        with tempfile.TemporaryDirectory() as td:
            html_file = Path(td) / "print.html"
            html_file.write_text(wrapper, encoding="utf-8")
            subprocess.run(
                [
                    chrome,
                    "--headless",
                    "--disable-gpu",
                    "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf_path}",
                    html_file.as_uri(),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        return Path(chrome).name

    inkscape = shutil.which("inkscape")
    if inkscape:
        subprocess.run(
            [inkscape, str(svg_path), f"--export-filename={pdf_path}"],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return "inkscape"

    raise RuntimeError("No local SVG->PDF backend found (install Chrome, librsvg, or Inkscape).")


def main() -> int:
    parser = argparse.ArgumentParser(description="Export a rendered timetable SVG to PDF and/or high-DPI PNG.")
    parser.add_argument("svg", type=Path, help="Input SVG file")
    parser.add_argument("--png", type=Path, help="Output PNG path")
    parser.add_argument("--pdf", type=Path, help="Output PDF path")
    parser.add_argument("--scale", type=float, default=2.0, help="PNG scale factor (default: 2.0)")
    args = parser.parse_args()

    if not args.svg.exists():
        print(f"ERROR: SVG not found: {args.svg}", file=sys.stderr)
        return 1
    if args.pdf:
        b = export_pdf(args.svg, args.pdf)
        print(f"Exported PDF -> {args.pdf} (via {b})")
    if args.png:
        b = export_png(args.svg, args.png, scale=args.scale)
        print(f"Exported PNG -> {args.png} ({args.scale}x via {b})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
