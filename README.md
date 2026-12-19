> **Moved & Unified:** `rail-timetable` is now maintained alongside `rail-route-map` inside the unified **[`transit-design-kit`](https://github.com/seventhmoon/transit-design-kit)** repository.
> Install via `npx skills add seventhmoon/transit-design-kit` (or `--skill rail-timetable`).

<p align="center">
  <img src="assets/logo.svg" width="108" height="108" alt="Rail &amp; Transit Timetable Designer Logo">
</p>

<h1 align="center">Rail &amp; Transit Timetable Designer (<code>rail-timetable</code>)</h1>

<p align="center">
  <strong>An open-source AI agent skill &amp; zero-dependency vector typography engine for Japanese and international railway timetables.</strong><br>
  9 Layout Engines · 39 Authentic Presets · Station Wall Boards (<code>駅時刻表</code>) · Line <em>Jikokuhyo</em> (<code>列車時刻表</code>) · Operational <em>Dia</em> (<code>ダイヤグラム</code>) · European DB/SBB <em>Abfahrtsplan</em> · Metro Headway Cards · Swiss SBB <em>Netzgrafik</em> · Last-Train Reachability Trees (<code>終電案内図</code>) · UK/TfL Pocket Clockface Spines · JR LED / Solari Departure Boards (<code>発車標</code>)<br>
  <em>Companion skill to <a href="https://github.com/seventhmoon/rail-route-map"><code>rail-route-map</code></a>.</em>
</p>

---

## Why This Skill Exists

Japanese railway timetables pack an extraordinary density of operational clarity into a single poster or book page — **without** sacrificing instant commuter readability:
- **JR East station boards (`駅時刻表`)** stack `[top: train type/liner name 特踊·特湘]` / `[middle: underlined bold minute + ● origin / ◆ seasonal / ■ change marks]` / `[bottom: 1-kanji destination 小·平·国]`.
- **Minatomirai &amp; Tokyu / F-Liner station posters** pair bold navy/coral **hour squares (`4`–`24`)** with tall condensed numerals, `[36]` **rectangular orange frames** for Commuter/Limited Express, red numerals for Express, `Q渋` Q SEAT indicators, and **`—` horizontal passing dashes** in daytime hours where non-stop Limited Express trains skip the station.
- **Hankyu, Hanshin &amp; JR West wall posters** place **Weekdays (`平日`)** and **Saturdays/Holidays (`土・休日`)** side-by-side around a shared central **`時` (Hour)** column with high-contrast filled and outlined colored minute capsules.
- **Line *Jikokuhyo* tables (`列車時刻表`)** align every train down an entire corridor with `営業キロ km`, split `着`/`発` rows at major hubs, and crisp vector **`ﾚ`** non-stop pass marks.
- **Graphical *Dia* charts (`列車運行図表 / ダイヤグラム`)** plot **Time × Distance (`km`)** on a Japanese *Sujishi* green grid, revealing exact train speeds, single-track crossings, and **horizontal dwell plateaus where Rapid/Romancecar trains overtake Local trains (`緩急接続・待避`)**.

**`rail-timetable`** pairs a live timetable research &amp; visual QA workflow with a **100% Python 3 standard-library deterministic SVG + Interactive HTML + PDF/PNG compiler** (zero `pip install` required).

---

## Output Formats

Every timetable compiles into four synchronized formats:
1. **Clean Layered Vector SVG (`.svg`)** — Semantic `<g>` layers (`layer-backdrop`, `layer-grid`, `layer-header`, `layer-lines`, `layer-cells`, `layer-labels`, `layer-annotations`, `layer-legend`) ready for Figma, Illustrator, Inkscape, or print signage.
2. **Vector PDF &amp; 2x Retina PNG (`.pdf`, `.png`)** — Auto-exported via local headless Chrome/Chromium/Edge/Brave, `resvg`, `rsvg-convert`, Inkscape, or macOS QuickLook.
3. **Standalone Interactive HTML Viewer (`.html`)** — Zero-CDN single-file offline web app with **clickable train-type highlight pills**, **live "Next Train" clock simulator (`Now` / time picker)**, **one-click Print / Poster mode**, zoom controls, and a live hover inspector.
4. **Declarative Timetable Source (`.timetable.json`)** — Chronologically &amp; WCAG-contrast validated (`--strict --a11y`) JSON specification with formal IDE JSON Schema (`timetable.schema.json`) that can be re-themed across any of the 39 presets in one flag.

---

## 9 Layout Engines &amp; 39 Authentic Presets

| Layout Engine (`layout.type`) | Built-in Presets (`style.preset`) | Signature Typography &amp; Visual Grammar |
| :--- | :--- | :--- |
| **`station_matrix`** *(Single Panel)* | **JR**: `jr_east`, `jr_central`, `jr_hokkaido`, `jr_shikoku`<br>**Private**: `minatomirai`, `tokyu`, `odakyu`, `keio`, `seibu`, `tobu`, `keisei`, `sotetsu`<br>**Subway**: `tokyo_metro`, `toei_subway`, `osaka_metro`, `yokohama_subway` | Four authentic cell micro-layouts (`jr_east`, `tokyu_mm`, `kansai_filled`, `subway_ring`), station-number badges (`JT03`, `MM04`, `G11`), boxed/filled express minutes, `—` passing dashes, and auto-wrapped 3-section legend footers. |
| **`station_matrix`** *(Dual Weekday + Holiday Poster via `panels`)* | `hankyu`, `hanshin`, `jr_west`, `kintetsu`, `nankai`, `keihan`, `keikyu`, `meitetsu`, `jr_kyushu`, `nishitetsu` | Side-by-side **Weekday (`平日`)** and **Holiday (`土・休日`)** departure grids with optional `shared_center_hours: true` central `時` column and filled/outlined colored capsules. |
| **`line_jikokuhyo`** | `jtb_jikokuhyo`, `shinkansen` *(plus any operator preset)* | Classic Japanese book-style **Trains (columns) × Stations (rows)** table with `km` column, split `着`/`発` hub rows, train numbers &amp; liner names, vector **`ﾚ`** non-stop pass check-hooks, `||`, and `・・`. |
| **`train_diagram`** | `sujishi_dia` *(plus any operator preset)* | Japanese *Sujishi* **Time (X) × Distance `km` (Y)** green ruling grid (`60m` / `10m` / `2m`), speed-proportional diagonal stringlines (`スジ`), overtake dwell plateaus, and collision-free rotated train tags. |
| **`abfahrtsplan`** | `db_abfahrt`, `db_ankunft`, `sbb_abfahrt` | Iconic European yellow `Abfahrt` / white `Ankunft` chronological posters with train badges (`ICE`, `EC`, `RE`, `S`), calling-point arrival times, platforms, and coach sectors (`A–G`). |
| **`headway_card`** | `tfl_metro_headway`, `hk_mtr_headway` | Turn-up-and-go urban metro headway interval bars (`05:00–01:00`) paired with a structured **First &amp; Last Train (`始発・終電`)** table per branch/direction. |
| **`netzgrafik`** | `sbb_netzgrafik` | Swiss SBB *Symmetrischer Taktfahrplan* hub-and-spoke diagram with `:00 / :30` *Knotenbahnhof* hubs, frequency-weighted strokes (`1 / 2 / 4 tph`), and clockface departure/arrival minute callouts. |
| **`last_train_tree`** | `jr_last_train` | Dark-mode Japanese concourse **Last-Train Reachability Guide (`終電案内図`)** radiating into color-coded suburban corridors with direct vs. transfer (`乗換`) departure time pills. |
| **`clockface_spine`** | `tfl_pocket` | UK / TfL two-column pocket timetable pairing compact **Every-Hour Clockface (`:01 :16 :31 :46`)** schedules with a vertical **Average Journey-Time Spine** supporting split branches. |
| **`departure_board`** | `jr_led_board`, `solari_flap` | Digital concourse LED/LCD `発車標` (glowing service pills, car formations, stopping-station marquee) and classic European **Solari** mechanical split-flap boards. |

---

## Preview Gallery

### 1. Minatomirai / Tokyu Condensed Station Poster (`minatomirai` preset)
*Bashamichi Station (`MM04`) Weekday departures for Yokohama, Shibuya &amp; Ikebukuro — featuring navy hour squares, `[36]` orange-framed Commuter/Limited Express minutes, `Q渋` Q SEAT tags, and daytime `—` passing F-Liner dashes:*
<p align="center">
  <img src="assets/previews/minatomirai-bashamichi-weekday.svg" width="840" alt="Minatomirai Line Bashamichi Station Weekday Timetable Preview">
</p>

### 2. JR East Station Timetable (`jr_east` preset)
*Shinagawa Station (`JT03`) Tokaido Line Outbound — featuring `特踊` / `特S踊` / `特湘` superscripts, underlined minutes, `●` origin marks, and 1-kanji destination subscripts:*
<p align="center">
  <img src="assets/previews/jreast-shinagawa-tokaido.svg" width="760" alt="JR East Shinagawa Station Tokaido Line Timetable Preview">
</p>

### 3. Dual Weekday &amp; Holiday Station Wall Poster (`hankyu` preset · `shared_center_hours: true`)
*Hankyu Kyoto Main Line Osaka-Umeda (`HK01`) side-by-side Weekday (`平日`) and Saturday/Holiday (`土・休日`) departure board with shared central `時` column:*
<p align="center">
  <img src="assets/previews/hankyu-umeda-dual-poster.svg" width="900" alt="Hankyu Osaka-Umeda Dual Weekday and Holiday Timetable Poster Preview">
</p>

### 4. Urban Subway Ring-Badge Station Timetable (`tokyo_metro` preset)
<p align="center">
  <img src="assets/previews/tokyo-metro-ginza-nihombashi.svg" width="820" alt="Tokyo Metro Ginza Line Nihombashi Station Timetable Preview">
</p>

### 5. Classic Japanese *Jikokuhyo* Full-Line Table (`jtb_jikokuhyo` preset · `line_jikokuhyo`)
*Tokaido, Ito &amp; Izukyu Lines Downbound (`列車時刻表`) with `営業キロ km`, split `着`/`発` rows at Odawara &amp; Atami, and vector `ﾚ` pass hooks:*
<p align="center">
  <img src="assets/previews/tokaido-odoriko-jikokuhyo.svg" width="880" alt="Tokaido Line and Odoriko Limited Express Jikokuhyo Table Preview">
</p>

### 6. Graphical Train Operation Diagram / *Dia* (`sujishi_dia` preset · `train_diagram`)
*Odakyu Odawara Line morning peak stringline diagram (`列車運行図表 / ダイヤグラム`) visualizing Local overtake dwell steps at Seijogakuen-mae &amp; Kyodo:*
<p align="center">
  <img src="assets/previews/odakyu-morning-overtake-dia.svg" width="900" alt="Odakyu Odawara Line Morning Peak Train Operation Diagram Preview">
</p>

### 7. European Station Departure Poster (*Abfahrtsplan* · `db_abfahrt` preset)
*Frankfurt (Main) Hbf iconic yellow Deutsche Bahn departure poster with `ICE` / `EC` / `RE` / `S` badges, intermediate arrival times, platforms, and coach sectors (`A–G`):*
<p align="center">
  <img src="assets/previews/db-frankfurt-abfahrt.svg" width="900" alt="DB Frankfurt Hbf Yellow Abfahrtsplan Preview">
</p>

### 8. High-Frequency Metro Headway &amp; First/Last Train Card (`hk_mtr_headway` preset · `headway_card`)
*Hong Kong MTR Admiralty (`金鐘`) service interval timeline (`1.9–2.1m` peak to `5–6m` late) paired with First &amp; Last Train (`始発・終電`) times across 4 lines:*
<p align="center">
  <img src="assets/previews/hk-mtr-island-headway.svg" width="880" alt="HK MTR Admiralty Headway and First Last Train Card Preview">
</p>

### 9. Swiss SBB Integrated Clockface Diagram (*Netzgrafik* · `sbb_netzgrafik` preset)
*Zürich HB / Bern / Olten / Basel SBB timed-transfer hub diagram (*Symmetrischer Taktfahrplan* `:00 / :30`) with frequency-weighted lines and departure/arrival clockface minutes:*
<p align="center">
  <img src="assets/previews/sbb-zurich-netzgrafik.svg" width="900" alt="SBB Integrated Clockface Netzgrafik Preview">
</p>

### 10. Japanese Concourse Last-Train Reachability Tree (`jr_last_train` preset · `last_train_tree`)
*JR East Shinjuku Station (`新宿駅`) dark-mode concourse `終電案内図` showing direct vs. transfer (`乗換`) latest departure times across Chuo, Saikyo, and Shonan-Shinjuku corridors:*
<p align="center">
  <img src="assets/previews/jr-shinjuku-last-train.svg" width="900" alt="JR East Shinjuku Last Train Reachability Tree Preview">
</p>

### 11. UK / TfL Pocket Clockface Summary &amp; Journey-Time Spine (`tfl_pocket` preset · `clockface_spine`)
*Northern Line Mill Hill East pocket timetable combining repeating every-hour clockface callouts (`:01 :16 :31 :46`) with a vertical Average Journey-Time Spine splitting into Charing Cross &amp; Bank branches:*
<p align="center">
  <img src="assets/previews/tfl-mill-hill-east-pocket.svg" width="860" alt="TfL Mill Hill East Pocket Clockface and Journey Time Spine Preview">
</p>

### 12. Digital Station Platform Departure Board (`jr_led_board` preset · `departure_board`)
*JR East Tokyo Station (`東京駅`) Tokaido Line concourse LED `発車標`:*
<p align="center">
  <img src="assets/previews/jr-tokyo-led-board.svg" width="900" alt="JR East Tokyo Station Tokaido Line LED Departure Board Preview">
</p>

### 13. European Mechanical Split-Flap Board (`solari_flap` preset · `departure_board`)
*Milano Centrale classic Solari di Udine split-flap `PARTENZE / DEPARTURES` board with midpoint mechanical flap hinges:*
<p align="center">
  <img src="assets/previews/fs-milano-solari-board.svg" width="900" alt="Milano Centrale Solari Split-Flap Departure Board Preview">
</p>

---

## Installation

### Universal Agent Skills CLI (`npx skills` — Claude Code, Codex, Cursor, Gemini CLI, Antigravity)

```bash
npx skills add seventhmoon/rail-timetable
```

### Antigravity Plugin (`agy`)

```bash
agy plugin install https://github.com/seventhmoon/rail-timetable
```

Or clone and symlink locally:

```bash
git clone https://github.com/seventhmoon/rail-timetable.git
ln -s "$(pwd)/rail-timetable" ~/.gemini/config/plugins/rail-timetable
```

---

## Standalone CLI Usage

All scripts live under `skills/rail-timetable/scripts/` and require **only Python 3.9+ standard library**:

```bash
# 0a. (Optional) Slice a dense station wall photo into overlapping high-res strips for OCR
python3 skills/rail-timetable/scripts/slice_photo.py /path/to/station_photo.jpg \
  --strips 4 --overlap 0.12 -o ./strips

# 0b. (Optional) Extract station_matrix, line_jikokuhyo, train_diagram, headway_card, abfahrtsplan, or departure_board from a GTFS .zip feed
python3 skills/rail-timetable/scripts/gtfs_timetable.py /path/to/gtfs.zip \
  --route "Tokaido" --stop "Shinagawa" --mode headway_card -o shinagawa-headway.timetable.json

# 1. Validate a .timetable.json specification (chronological order, hex colors, schema + WCAG AA contrast)
python3 skills/rail-timetable/scripts/validate_timetable.py --strict --a11y \
  skills/rail-timetable/examples/minatomirai-bashamichi-weekday.timetable.json

# 2. Render SVG + Interactive HTML + 2x Retina PNG + Vector PDF in one command
python3 skills/rail-timetable/scripts/render_timetable.py \
  skills/rail-timetable/examples/jreast-shinagawa-tokaido.timetable.json \
  --all --scale 2.0

# 3. Re-render an existing station timetable under any of the 29 Japanese operator presets
python3 skills/rail-timetable/scripts/render_timetable.py \
  skills/rail-timetable/examples/minatomirai-bashamichi-weekday.timetable.json \
  --preset odakyu --svg /tmp/bashamichi-odakyu-style.svg
```

---

## Repository Structure

```text
rail-timetable/
├── plugin.json                                     # Antigravity plugin manifest
├── assets/
│   ├── logo.svg                                    # Square vector plugin icon
│   └── previews/                                   # 13 rendered SVG showcase timetables
└── skills/
    └── rail-timetable/
        ├── SKILL.md                                # Core 5-step agent workflow & QA checklist
        ├── scripts/
        │   ├── render_timetable.py                 # Main SVG + HTML + PDF/PNG compiler CLI
        │   ├── validate_timetable.py               # Schema, chronological & --a11y contrast validator
        │   ├── export_timetable.py                 # Zero-pip PDF & high-DPI PNG exporter
        │   ├── gtfs_timetable.py                   # Zero-pip 6-mode GTFS .zip timetable extractor
        │   ├── slice_photo.py                      # Zero-pip photo/scan strip & grid slicer for OCR
        │   └── lib/                                # 39 presets, cell primitives, & 9 layout engines
        ├── references/
        │   ├── photo-digitization.md               # Photo/scan/PDF digitization & checksum QA guide
        │   ├── schema.md                           # Full .timetable.json specification
        │   ├── timetable.schema.json               # Formal JSON Schema (Draft 2020-12) for IDEs
        │   ├── style-catalog.md                    # Operator cell grammars & 39 preset palettes
        │   └── data-research-playbook.md           # Live timetable & GTFS extraction guide
        └── examples/                               # 13 runnable showcase specifications
```

---

## License

Released under the [MIT License](LICENSE).
