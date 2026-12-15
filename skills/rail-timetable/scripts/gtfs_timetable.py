#!/usr/bin/env python3
"""Zero-dependency GTFS (.zip or folder) timetable extractor for `rail-timetable`.

Extracts real departures and trip schedules from any standard GTFS feed and emits
either a `station_matrix` (駅時刻表), `line_jikokuhyo` (列車時刻表), or `train_diagram` (ダイヤグラム)
`.timetable.json` skeleton!
"""

from __future__ import annotations
import argparse
import csv
import io
import json
import sys
import zipfile
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional


def _open_gtfs_table(src: Path, filename: str) -> List[Dict[str, str]]:
    if src.is_dir():
        f = src / filename
        if not f.exists():
            return []
        with f.open("r", encoding="utf-8-sig", newline="") as fp:
            return list(csv.DictReader(fp))
    with zipfile.ZipFile(src, "r") as zf:
        names = {Path(n).name: n for n in zf.namelist()}
        if filename not in names:
            return []
        raw = zf.read(names[filename]).decode("utf-8-sig", errors="replace")
        return list(csv.DictReader(io.StringIO(raw)))


def extract_gtfs_timetable(
    gtfs_path: Path,
    route_query: str,
    stop_query: Optional[str] = None,
    direction_id: Optional[str] = None,
    mode: str = "station_matrix",
    preset: str = "jr_east",
    max_trains: int = 24,
) -> Dict[str, Any]:
    routes = _open_gtfs_table(gtfs_path, "routes.txt")
    trips = _open_gtfs_table(gtfs_path, "trips.txt")
    stops = _open_gtfs_table(gtfs_path, "stops.txt")
    stop_times = _open_gtfs_table(gtfs_path, "stop_times.txt")

    rq = route_query.lower()
    matched_routes = [
        r
        for r in routes
        if rq in (r.get("route_short_name", "") + " " + r.get("route_long_name", "") + " " + r.get("route_id", "")).lower()
    ]
    if not matched_routes:
        raise ValueError(f"No GTFS routes matched '{route_query}'.")
    route_ids = {r["route_id"] for r in matched_routes}
    r0 = matched_routes[0]
    route_name = r0.get("route_long_name") or r0.get("route_short_name") or r0["route_id"]
    r_col = r0.get("route_color", "").strip().lstrip("#")
    accent = f"#{r_col}" if len(r_col) == 6 else "#008940"

    stop_by_id = {s["stop_id"]: s for s in stops}
    matched_trips = [
        t
        for t in trips
        if t.get("route_id") in route_ids
        and (direction_id is None or str(t.get("direction_id", "")) == str(direction_id))
    ]
    if not matched_trips:
        raise ValueError(f"No trips found for route '{route_name}'.")
    trip_by_id = {t["trip_id"]: t for t in matched_trips}

    st_by_trip: Dict[str, List[Dict[str, str]]] = defaultdict(list)
    for row in stop_times:
        tid = row.get("trip_id", "")
        if tid in trip_by_id:
            st_by_trip[tid].append(row)
    for tid in st_by_trip:
        st_by_trip[tid].sort(key=lambda x: int(x.get("stop_sequence", "0") or 0))

    if mode == "station_matrix":
        if not stop_query:
            # Default to first stop of longest trip
            longest = max(st_by_trip.values(), key=len)
            target_stop_id = longest[0]["stop_id"]
        else:
            sq = stop_query.lower()
            cand = [
                s["stop_id"]
                for s in stops
                if sq in (s.get("stop_name", "") + " " + s.get("stop_id", "")).lower()
            ]
            if not cand:
                raise ValueError(f"No GTFS stop matched '{stop_query}'.")
            target_stop_id = cand[0]
        target_name = stop_by_id.get(target_stop_id, {}).get("stop_name", target_stop_id)

        by_hour: Dict[int, List[Dict[str, Any]]] = defaultdict(list)
        dest_codes: Dict[str, str] = {}
        for tid, seq in st_by_trip.items():
            last_stop = stop_by_id.get(seq[-1]["stop_id"], {}).get("stop_name", seq[-1]["stop_id"])
            for item in seq[:-1]:
                if item["stop_id"] == target_stop_id:
                    dep_t = item.get("departure_time", "")
                    parts = dep_t.split(":")
                    if len(parts) >= 2 and parts[0].isdigit() and parts[1].isdigit():
                        hr, mn = int(parts[0]), int(parts[1])
                        d_code = last_stop[:2]
                        dest_codes[d_code] = last_stop
                        by_hour[hr].append({"minute": mn, "type": "local", "dest": d_code})

        hours_out = []
        for hr in sorted(by_hour):
            deps = sorted(by_hour[hr], key=lambda d: d["minute"])
            hours_out.append({"hour": hr, "departures": deps})

        return {
            "meta": {
                "station": target_name,
                "line": route_name,
                "direction": "Outbound" if direction_id != "1" else "Inbound",
                "day_type": "Weekdays",
            },
            "style": {"preset": preset, "accent_color": accent},
            "layout": {"type": "station_matrix"},
            "train_types": {"local": {"name": "Local", "color": "#111827"}},
            "destinations": dest_codes,
            "hours": hours_out,
        }

    # line_jikokuhyo or train_diagram
    longest_seq = max(st_by_trip.values(), key=len)
    ordered_stop_ids = [r["stop_id"] for r in longest_seq]
    stations_out = [
        {
            "id": sid,
            "name": stop_by_id.get(sid, {}).get("stop_name", sid),
            "km": round(idx * 1.8, 1),
        }
        for idx, sid in enumerate(ordered_stop_ids)
    ]

    def _first_time(seq: List[Dict[str, str]]) -> str:
        return seq[0].get("departure_time", "99:99") if seq else "99:99"

    sorted_tids = sorted(st_by_trip.keys(), key=lambda tid: _first_time(st_by_trip[tid]))[:max_trains]
    trains_out = []
    for idx, tid in enumerate(sorted_tids, 1):
        seq = st_by_trip[tid]
        t_obj = trip_by_id[tid]
        tmap = {}
        for item in seq:
            sid = item["stop_id"]
            if sid in ordered_stop_ids:
                raw_t = item.get("departure_time") or item.get("arrival_time") or ""
                parts = raw_t.split(":")
                if len(parts) >= 2:
                    tmap[sid] = f"{int(parts[0])}:{parts[1]}"
        trains_out.append(
            {
                "id": tid,
                "number": t_obj.get("trip_short_name") or f"{idx:03d}M",
                "name": t_obj.get("trip_headsign", ""),
                "type": "local",
                "times": tmap,
            }
        )

    return {
        "meta": {"title": f"{route_name} Timetable", "line": route_name, "day_type": "Weekdays"},
        "style": {"preset": preset, "accent_color": accent},
        "layout": {"type": mode},
        "train_types": {"local": {"name": "Local", "color": "#111827"}},
        "stations": stations_out,
        "trains": trains_out,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract a .timetable.json specification from a GTFS .zip or directory.")
    parser.add_argument("gtfs", type=Path, help="Path to GTFS .zip or unpacked folder")
    parser.add_argument("--route", required=True, help="Route short/long name or route_id substring")
    parser.add_argument("--stop", help="Stop name/id substring (for station_matrix mode)")
    parser.add_argument("--direction", help="Optional GTFS direction_id ('0' or '1')")
    parser.add_argument("--mode", choices=["station_matrix", "line_jikokuhyo", "train_diagram"], default="station_matrix")
    parser.add_argument("--preset", default="jr_east")
    parser.add_argument("-o", "--output", type=Path, help="Output .timetable.json path (stdout if omitted)")
    args = parser.parse_args()

    spec = extract_gtfs_timetable(
        gtfs_path=args.gtfs,
        route_query=args.route,
        stop_query=args.stop,
        direction_id=args.direction,
        mode=args.mode,
        preset=args.preset,
    )
    out_txt = json.dumps(spec, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(out_txt, encoding="utf-8")
        print(f"Wrote {args.output}")
    else:
        sys.stdout.write(out_txt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
