#!/usr/bin/env python3
"""Deterministic zero-dependency railway timetable SVG + Interactive HTML + PDF/PNG compiler.

Supports 9 timetable paradigms and 39 authentic Japanese & international railway presets:
  Layouts (9):
    - station_matrix   (駅時刻表 — single panel OR dual Weekday/Holiday wall posters)
    - line_jikokuhyo   (列車時刻表 — JTB/JR/Shinkansen Train × Station matrix with ﾚ pass marks)
    - train_diagram    (ダイヤグラム — Time × Distance graphical train operation stringline Dia)
    - abfahrtsplan     (DB/SBB/ÖBB Yellow Departure / White Arrival chronological poster)
    - headway_card     (TfL/HK MTR high-frequency headway timeline + First/Last train card)
    - netzgrafik       (Swiss SBB integrated clockface hub-and-spoke Taktfahrplan diagram)
    - last_train_tree  (Japanese concourse Last-Train Reachability tree / 終電案内図)
    - clockface_spine  (UK/TfL Pocket clockface schedule + vertical average journey-time spine)
    - departure_board  (Digital station LED/LCD 発車標 & European Solari split-flap board)

  Presets (39):
    JR Group (7):
      jr_east, jr_west, jr_central, jr_kyushu, jr_hokkaido, jr_shikoku, shinkansen
    Major Japanese Private Railways + Minatomirai (16):
      minatomirai, tokyu, odakyu, keio, seibu, tobu, keisei, keikyu, sotetsu,
      meitetsu, kintetsu, nankai, keihan, hankyu, hanshin, nishitetsu
    Subways & Operational Formats (6):
      tokyo_metro, toei_subway, osaka_metro, yokohama_subway, jtb_jikokuhyo, sujishi_dia
    International & Concourse Specialist Formats (10):
      db_abfahrt, db_ankunft, sbb_abfahrt, tfl_metro_headway, hk_mtr_headway,
      sbb_netzgrafik, jr_last_train, tfl_pocket, jr_led_board, solari_flap
"""

from __future__ import annotations
import argparse
import copy
import json
import sys
from pathlib import Path
from typing import Any, Dict, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from export_timetable import export_pdf, export_png  # noqa: E402
from lib.html_viewer import build_interactive_html  # noqa: E402
from lib.presets import LAYOUT_TYPES, PRESETS, resolve_style  # noqa: E402
from lib.render_abfahrtsplan import render_abfahrtsplan  # noqa: E402
from lib.render_clockface_spine import render_clockface_spine  # noqa: E402
from lib.render_departure_board import render_departure_board  # noqa: E402
from lib.render_dia import render_train_diagram  # noqa: E402
from lib.render_headway_card import render_headway_card  # noqa: E402
from lib.render_jikokuhyo import render_line_jikokuhyo  # noqa: E402
from lib.render_last_train_tree import render_last_train_tree  # noqa: E402
from lib.render_netzgrafik import render_netzgrafik  # noqa: E402
from lib.render_station_matrix import render_station_matrix  # noqa: E402
from validate_timetable import validate_timetable_dict  # noqa: E402


def compile_timetable(spec: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
    """Compile a validated `.timetable.json` dict into (svg_string, resolved_style)."""
    style = resolve_style(spec)
    layout_type = style["layout_type"]

    if layout_type == "station_matrix":
        canvas = render_station_matrix(spec, style)
    elif layout_type == "line_jikokuhyo":
        canvas = render_line_jikokuhyo(spec, style)
    elif layout_type == "train_diagram":
        canvas = render_train_diagram(spec, style)
    elif layout_type == "abfahrtsplan":
        canvas = render_abfahrtsplan(spec, style)
    elif layout_type == "headway_card":
        canvas = render_headway_card(spec, style)
    elif layout_type == "netzgrafik":
        canvas = render_netzgrafik(spec, style)
    elif layout_type == "last_train_tree":
        canvas = render_last_train_tree(spec, style)
    elif layout_type == "clockface_spine":
        canvas = render_clockface_spine(spec, style)
    elif layout_type == "departure_board":
        canvas = render_departure_board(spec, style)
    else:
        raise ValueError(f"Unsupported layout.type: {layout_type}")

    return (canvas.render(), style)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Render a .timetable.json specification to clean SVG, interactive HTML, PNG, and/or PDF."
    )
    parser.add_argument("spec", type=Path, help="Input .timetable.json file")
    parser.add_argument("--svg", type=Path, help="Output SVG path (defaults to <spec_stem>.svg)")
    parser.add_argument("--html", type=Path, help="Optional output interactive HTML viewer path")
    parser.add_argument("--png", type=Path, help="Optional output high-DPI PNG path")
    parser.add_argument("--pdf", type=Path, help="Optional output vector PDF path")
    parser.add_argument("--all", action="store_true", help="Emit .svg, .html, .png, and .pdf side-by-side")
    parser.add_argument("--preset", choices=sorted(PRESETS.keys()), help="Override style.preset")
    parser.add_argument("--layout", choices=sorted(LAYOUT_TYPES), help="Override layout.type")
    parser.add_argument("--scale", type=float, default=2.0, help="PNG export scale factor (default: 2.0)")
    args = parser.parse_args()

    if not args.spec.exists():
        print(f"ERROR: Spec file not found: {args.spec}", file=sys.stderr)
        return 1

    try:
        raw_spec = json.loads(args.spec.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"ERROR: Invalid JSON in {args.spec}: {exc}", file=sys.stderr)
        return 1

    spec = copy.deepcopy(raw_spec)
    if args.preset:
        spec.setdefault("style", {})["preset"] = args.preset
    if args.layout:
        spec.setdefault("layout", {})["type"] = args.layout

    errors, warnings = validate_timetable_dict(spec)
    for w in warnings:
        print(f"WARN:  {w}")
    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1

    stem = args.spec.name
    for suffix in (".timetable.json", ".json"):
        if stem.endswith(suffix):
            stem = stem[: -len(suffix)]
            break
    base_dir = args.spec.parent

    svg_out = args.svg or (base_dir / f"{stem}.svg")
    html_out = args.html or ((base_dir / f"{stem}.html") if args.all else None)
    png_out = args.png or ((base_dir / f"{stem}.png") if args.all else None)
    pdf_out = args.pdf or ((base_dir / f"{stem}.pdf") if args.all else None)

    svg_text, resolved_style = compile_timetable(spec)
    svg_out.parent.mkdir(parents=True, exist_ok=True)
    svg_out.write_text(svg_text, encoding="utf-8")
    print(
        f"Rendered SVG  -> {svg_out} "
        f"(preset='{resolved_style['preset']}', layout='{resolved_style['layout_type']}')"
    )

    if html_out:
        html_out.parent.mkdir(parents=True, exist_ok=True)
        html_text = build_interactive_html(svg_text, spec, resolved_style)
        html_out.write_text(html_text, encoding="utf-8")
        print(f"Rendered HTML -> {html_out}")

    if pdf_out:
        backend = export_pdf(svg_out, pdf_out)
        print(f"Exported PDF  -> {pdf_out} (via {backend})")

    if png_out:
        backend = export_png(svg_out, png_out, scale=args.scale)
        print(f"Exported PNG  -> {png_out} ({args.scale}x via {backend})")

    return 0


if __name__ == "__main__":
    sys.exit(main())
