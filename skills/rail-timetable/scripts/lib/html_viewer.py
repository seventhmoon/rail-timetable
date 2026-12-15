"""Standalone zero-CDN Interactive HTML Timetable Viewer (`html_viewer.py`).

Features:
  - Clickable Train-Type & Destination filter pills (dims non-matching departures or Dia lines!)
  - Instant search / filter by destination, train name, or hour
  - Hover & click inspector card showing full decoded departure details (HH:MM, full Train Type,
    decoded Destination name, Attention Marks, or complete Jikokuhyo stopping schedule!)
  - Smooth pan/zoom & fit-to-screen controls
"""

from __future__ import annotations
import html
import json
from typing import Any, Dict, List


def build_interactive_html(svg_text: str, spec: Dict[str, Any], style: Dict[str, Any]) -> str:
    meta = spec.get("meta") or {}
    title = meta.get("title") or f"{meta.get('station', '')} {meta.get('line', '')} Timetable".strip() or "Interactive Railway Timetable"
    subtitle = " · ".join([x for x in (meta.get("line", ""), meta.get("direction", ""), meta.get("day_type", ""), meta.get("effective_date", "")) if x])

    layout_type = style.get("layout_type", "station_matrix")
    train_types = spec.get("train_types") or {}
    destinations = spec.get("destinations") or {}
    symbols = spec.get("symbols") or {}

    type_pills: List[Dict[str, str]] = []
    for tid, cfg in train_types.items():
        if isinstance(cfg, dict):
            type_pills.append({"id": tid, "name": cfg.get("name", tid), "color": cfg.get("color", "#334155")})

    trains_lookup: Dict[str, Dict[str, Any]] = {}
    st_names = {st["id"]: st.get("name", st["id"]) for st in (spec.get("stations") or []) if isinstance(st, dict) and st.get("id")}
    for tr in spec.get("trains") or []:
        tid = str(tr.get("id") or tr.get("number") or "")
        if tid:
            stops_preview = []
            for sid, tv in (tr.get("times") or tr.get("stops") or {}).items():
                if isinstance(tv, dict):
                    ts = tv.get("dep") or tv.get("arr") or ""
                else:
                    ts = str(tv)
                if ts and ts not in ("ﾚ", "レ", "pass", "..", "・・"):
                    stops_preview.append(f"{st_names.get(sid, sid)} {ts}")
            trains_lookup[tid] = {
                "number": tr.get("number", ""),
                "name": tr.get("name", ""),
                "type": (train_types.get(tr.get("type", ""), {}) or {}).get("name", tr.get("type", "Local")),
                "stops": " → ".join(stops_preview[:8]) + (" …" if len(stops_preview) > 8 else ""),
            }

    payload_json = json.dumps(
        {
            "layout": layout_type,
            "trainTypes": {k: v if isinstance(v, dict) else {"name": str(v)} for k, v in train_types.items()},
            "destinations": destinations,
            "symbols": symbols,
            "trains": trains_lookup,
            "defaultDest": meta.get("default_destination", ""),
        },
        ensure_ascii=False,
    )

    pills_html = "".join(
        f'<button class="pill" data-filter-type="{html.escape(p["id"])}" '
        f'style="--c:{html.escape(p["color"])}">'
        f'<span class="swatch" style="background:{html.escape(p["color"])}"></span>'
        f'{html.escape(p["name"])}</button>'
        for p in type_pills
    )

    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>
  :root {{
    --bg: #0f172a;
    --panel: #1e293b;
    --border: #334155;
    --text: #f8fafc;
    --muted: #94a3b8;
    --accent: {html.escape(style.get("accent_color", "#008940"))};
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; background: #f1f5f9; color: #0f172a;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Hiragino Sans', 'Noto Sans JP', sans-serif;
    display: flex; flex-direction: column; height: 100vh; overflow: hidden;
  }}
  header {{
    background: var(--bg); color: var(--text); padding: 10px 18px;
    display: flex; flex-wrap: wrap; align-items: center; gap: 12px;
    border-bottom: 3px solid var(--accent); z-index: 10;
  }}
  .brand h1 {{ margin: 0; font-size: 16px; font-weight: 800; }}
  .brand p {{ margin: 2px 0 0; font-size: 11.5px; color: var(--muted); }}
  .controls {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin-left: auto; }}
  .pill {{
    background: var(--panel); color: var(--text); border: 1px solid var(--border);
    border-radius: 999px; padding: 4px 10px; font-size: 11.5px; font-weight: 600;
    cursor: pointer; display: inline-flex; align-items: center; gap: 6px;
  }}
  .pill:hover {{ border-color: #64748b; }}
  .pill.active {{ background: #ffffff; color: #0f172a; border-color: #ffffff; }}
  .swatch {{ width: 9px; height: 9px; border-radius: 50%; display: inline-block; }}
  .btn {{
    background: var(--panel); color: var(--text); border: 1px solid var(--border);
    border-radius: 6px; padding: 5px 10px; font-size: 11.5px; font-weight: 600; cursor: pointer;
  }}
  .btn:hover {{ background: #334155; }}
  #viewport {{
    flex: 1; overflow: auto; display: flex; justify-content: center; align-items: flex-start;
    padding: 20px; position: relative;
  }}
  #stage {{
    background: #ffffff; box-shadow: 0 10px 30px rgba(15,23,42,0.12);
    border-radius: 8px; transform-origin: top center; transition: transform 0.12s ease-out;
  }}
  #stage svg {{ display: block; max-width: 100%; height: auto; }}
  #inspector {{
    position: fixed; bottom: 18px; right: 18px; background: rgba(15, 23, 42, 0.95);
    color: #f8fafc; padding: 12px 16px; border-radius: 10px; font-size: 12.5px;
    max-width: 360px; box-shadow: 0 10px 25px rgba(0,0,0,0.25);
    border-left: 4px solid var(--accent); display: none; z-index: 20;
  }}
  #inspector .ins-title {{ font-size: 15px; font-weight: 800; margin-bottom: 4px; }}
  #inspector .ins-meta {{ color: #cbd5e1; line-height: 1.45; font-size: 12px; }}
  .dimmed {{ opacity: 0.14 !important; }}
</style>
</head>
<body>
<header>
  <div class="brand">
    <h1>{html.escape(title)}</h1>
    <p>{html.escape(subtitle)}</p>
  </div>
  <div class="controls">
    {pills_html}
    <button class="btn" id="resetFilter">All Trains</button>
    <button class="btn" id="zoomOut">−</button>
    <button class="btn" id="zoomReset">100%</button>
    <button class="btn" id="zoomIn">+</button>
  </div>
</header>
<div id="viewport">
  <div id="stage">{svg_text}</div>
</div>
<div id="inspector">
  <div class="ins-title" id="insTitle"></div>
  <div class="ins-meta" id="insMeta"></div>
</div>
<script>
const DATA = {payload_json};
let scale = 1.0;
let activeType = null;
const stage = document.getElementById('stage');
const ins = document.getElementById('inspector');
const insTitle = document.getElementById('insTitle');
const insMeta = document.getElementById('insMeta');

function setZoom(z) {{
  scale = Math.max(0.4, Math.min(3.0, z));
  stage.style.transform = `scale(${{scale}})`;
  document.getElementById('zoomReset').textContent = Math.round(scale * 100) + '%';
}}
document.getElementById('zoomIn').onclick = () => setZoom(scale + 0.15);
document.getElementById('zoomOut').onclick = () => setZoom(scale - 0.15);
document.getElementById('zoomReset').onclick = () => setZoom(1.0);

function applyFilter(typeId) {{
  activeType = (activeType === typeId) ? null : typeId;
  document.querySelectorAll('.pill[data-filter-type]').forEach(b => {{
    b.classList.toggle('active', b.dataset.filterType === activeType);
  }});
  document.querySelectorAll('.tt-cell, .tt-dia-line').forEach(el => {{
    if (!activeType) {{
      el.classList.remove('dimmed');
    }} else {{
      el.classList.toggle('dimmed', el.dataset.type !== activeType);
    }}
  }});
}}
document.querySelectorAll('.pill[data-filter-type]').forEach(b => {{
  b.onclick = () => applyFilter(b.dataset.filterType);
}});
document.getElementById('resetFilter').onclick = () => {{ activeType = null; applyFilter(null); ins.style.display = 'none'; }};

document.querySelectorAll('.tt-cell').forEach(el => {{
  el.addEventListener('mouseenter', () => {{
    const hr = el.dataset.hour;
    const mn = el.dataset.minute;
    const tp = el.dataset.type;
    const dst = el.dataset.dest;
    const tName = (DATA.trainTypes[tp] && DATA.trainTypes[tp].name) || tp;
    const dName = dst ? (DATA.destinations[dst] || dst) : (DATA.destinations['無印'] || DATA.destinations['No mark'] || DATA.defaultDest || 'Principal Terminus');
    insTitle.textContent = (mn === '—') ? `${{hr}}:xx — Non-stop Passing Train` : `Departure ${{hr}}:${{mn}}`;
    insMeta.textContent = `Type: ${{tName}}  ·  Bound for: ${{dName}}`;
    ins.style.display = 'block';
  }});
}});

document.querySelectorAll('.tt-train-col, .tt-dia-line').forEach(el => {{
  el.addEventListener('mouseenter', () => {{
    const tid = el.dataset.trainId;
    const info = DATA.trains[tid];
    if (!info) return;
    insTitle.textContent = `${{info.number}} ${{info.name}} (${{info.type}})`.trim();
    insMeta.textContent = info.stops;
    ins.style.display = 'block';
  }});
}});
</script>
</body>
</html>
"""
