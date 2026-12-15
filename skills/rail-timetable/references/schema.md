# `.timetable.json` Specification Reference

Every timetable compiled by `render_timetable.py` is driven by a declarative UTF-8 JSON file (`*.timetable.json`).

---

## 1. Common Top-Level Fields (`meta`, `style`, `layout`, `train_types`)

```json
{
  "meta": {
    "station": "馬車道",
    "station_secondary": "Bashamichi",
    "station_code": "MM04",
    "badge_color": "#1E4388",
    "platform": "2番線",
    "line": "みなとみらい線 (Minatomirai Line)",
    "direction": "横浜・渋谷・池袋方面 (For Yokohama, Shibuya & Ikebukuro)",
    "day_type": "平日 / Weekdays",
    "operator": "Yokohama Minatomirai Railway",
    "effective_date": "2026.3.14 改正",
    "default_destination": "和光市 (Wakoshi)",
    "footnotes": [
      "※ 無印は和光市行きです。"
    ]
  },
  "style": {
    "preset": "minatomirai",
    "cell_layout": "tokyu_mm",
    "shared_center_hours": false,
    "underline_minutes": false
  },
  "layout": {
    "type": "station_matrix",
    "cell_width": 35,
    "row_height": 44
  },
  "train_types": {
    "local":    { "name": "各停 (Local)", "color": "#111827", "box_style": "none", "short": "" },
    "express":  { "name": "急行 (Express)", "color": "#DC2626", "box_style": "none", "short": "急" },
    "comm_ltd": { "name": "通勤特急・特急 (Ltd. Exp.)", "color": "#EA580C", "box_style": "outlined", "short": "特" },
    "pass":     { "name": "通過列車 (Non-stop Pass)", "color": "#EA580C", "box_style": "none" }
  }
}
```

### `style.preset` (29 Built-in Japanese Presets)
- **JR Group (`7`)**: `"jr_east"`, `"jr_west"`, `"jr_central"`, `"jr_kyushu"`, `"jr_hokkaido"`, `"jr_shikoku"`, `"shinkansen"`
- **Private Railways + Minatomirai (`16`)**: `"minatomirai"`, `"tokyu"`, `"odakyu"`, `"keio"`, `"seibu"`, `"tobu"`, `"keisei"`, `"keikyu"`, `"sotetsu"`, `"meitetsu"`, `"kintetsu"`, `"nankai"`, `"keihan"`, `"hankyu"`, `"hanshin"`, `"nishitetsu"`
- **Subways & Specialist Operational Formats (`6`)**: `"tokyo_metro"`, `"toei_subway"`, `"osaka_metro"`, `"yokohama_subway"`, `"jtb_jikokuhyo"`, `"sujishi_dia"`

### `style.cell_layout` (for `station_matrix`)
- `"jr_east"` — `[top: train type/name]` / `[middle: underlined bold minute + ●◆■ mark]` / `[bottom: destination code]`.
- `"tokyu_mm"` — Solid colored hour squares on the left + `[top: prefix + destination + ■]` / `[main: tall condensed minute with optional rectangular outlined/filled frame, or — passing dash]`.
- `"kansai_filled"` — Solid colored pills (`box_style: "filled"`) or rounded frames (`"outlined"`) behind minutes, destination above, optional car/platform note below.
- `"subway_ring"` — Line-colored station ring/pill badge in header + solid hour blocks + crisp departure grid.

---

## 2. Mode A: `station_matrix` (`駅時刻表` — Single Panel or Multi-Panel Poster)

### Single-Panel `hours`
```json
"destinations": {
  "無印": "熱海 (Atami)",
  "小": "小田原 (Odawara)",
  "平": "平塚 (Hiratsuka)"
},
"symbols": {
  "●": "当駅始発 (Departing from this station)",
  "◆": "運転日注意 (Non-daily / seasonal)"
},
"hours": [
  {
    "hour": 9,
    "departures": [
      { "minute": 5, "dest": "平" },
      { "minute": 8, "type": "ltd_exp", "label": "特踊", "dest": "下・修" },
      15,
      "—",
      { "minute": 38, "type": "ltd_exp", "label": "特踊", "dest": "下", "mark": "◆", "italic": true }
    ]
  }
]
```

Each entry in `departures` can be:
- An **integer** `0..59` (shorthand for unmarked Local departure).
- `"—"` (shorthand for a non-stop passing express dash, e.g. Minatomirai Bashamichi F-Liner).
- An **object**:
  - `minute`: `0..59` (or `"—"`)
  - `pass`: `true` (renders horizontal passing dash `—`)
  - `type`: key in `train_types` (`"local"`, `"express"`, `"comm_ltd"`, `"ltd_exp"`, etc.)
  - `dest`: short destination code (`"渋"`, `"小"`, `"下・修"`)
  - `label`: superscript train abbreviation (`"特踊"`, `"特S踊"`, `"特湘"`, `"快"`)
  - `prefix`: colored prefix before destination (`"Q"` for Q SEAT, `"F"` for F-Liner)
  - `mark`: attention mark (`"●"`, `"◆"`, `"■"`, `"P"`, `"終"`)
  - `bottom`: optional subscript platform/car note (`"①"`, `"▲8"`)
  - `box_style`: override `"none"` | `"outlined"` | `"filled"`
  - `italic`: `true` for seasonal / non-daily trains

### Dual / Multi-Panel Side-by-Side Wall Poster (`panels`)
Replace top-level `hours` with `panels` (and optionally set `"style": { "shared_center_hours": true }` for Kansai/Hankyu shared central `時` column):
```json
"panels": [
  { "id": "weekday", "day_type": "平 日 / Weekdays", "is_holiday": false, "hours": [ ... ] },
  { "id": "holiday", "day_type": "土・休日 / Saturdays & Holidays", "is_holiday": true, "hours": [ ... ] }
]
```

---

## 3. Mode B: `line_jikokuhyo` (`列車時刻表` — Train × Station Book Table)

```json
"layout": {
  "type": "line_jikokuhyo",
  "train_col_width": 72,
  "station_row_height": 26
},
"stations": [
  { "id": "tokyo", "name": "東京", "name_secondary": "Tokyo", "km": 0.0, "hub": true },
  { "id": "shinagawa", "name": "品川", "name_secondary": "Shinagawa", "km": 6.8, "hub": true },
  { "id": "odawara", "name": "小田原", "name_secondary": "Odawara", "km": 83.9, "hub": true, "show_arrival": true },
  { "id": "atami", "name": "熱海", "name_secondary": "Atami", "km": 104.6, "hub": true, "show_arrival": true }
],
"trains": [
  {
    "id": "3023M",
    "number": "3023M",
    "type": "odoriko",
    "name": "踊り子3号",
    "name_secondary": "Odoriko 3",
    "cars": "全車指定",
    "times": {
      "tokyo": "9:00",
      "shinagawa": "9:08",
      "odawara": { "arr": "10:01", "dep": "10:02" },
      "atami": { "arr": "10:21", "dep": "10:23" }
    }
  }
]
```
- Intermediate stations omitted between a train's first and last stop automatically render the authentic vector **`ﾚ`** non-stop pass glyph.
- Explicit `"||"` renders the double-bar alternate-route symbol; stations before origin or after terminus render `"・・"`.

---

## 4. Mode C: `train_diagram` (`ダイヤグラム` — Graphical Stringline *Dia*)

Uses the exact same `stations` (with `km`) and `trains` structure as `line_jikokuhyo`, plus optional layout & time-window controls:
```json
"meta": {
  "title": "小田急小田原線 朝ラッシュ運行図表",
  "time_start": "07:30",
  "time_end": "08:40"
},
"style": { "preset": "sujishi_dia" },
"layout": {
  "type": "train_diagram",
  "px_per_minute": 10.5,
  "px_per_km": 17.0,
  "min_station_gap": 34.0
}
```
- Specifying `{"arr": "7:45", "dep": "7:49"}` at a passing-loop station plots the exact horizontal dwell plateau so faster trains visually overtake slower trains cleanly.
- Supports both downbound and upbound trains on the same diagram (single-track crossings `列車交換` or double-track operations).
