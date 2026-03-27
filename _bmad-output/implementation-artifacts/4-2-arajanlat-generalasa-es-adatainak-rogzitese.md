# Story 4.2: Árajánlat generálása és adatainak rögzítése

Status: done

## Story

Mint Edit,
Szeretném egy munkához nyomtatható árajánlatot generálni az ügyfél adataival, a munka leírásával, az anyagköltséggel, a munkadíjjal és a vállalt határidővel,
Azért hogy az ügyfeleknek gyorsan, professzionálisan tudjak ajánlatot adni 15 percen belül.

## Acceptance Criteria

1. **Given** egy munka ki van jelölve **When** az "Árajánlat" gombra kattintok **Then** az árajánlat oldal (`pages/quote_page.py`) betölt az ügyfél adataival és a munka leírásával előre kitöltve
2. **Given** az árajánlat oldal megnyílt **When** manuálisan megadom az anyagköltséget (Ft, float) és a munkadíjat (Ft, float) **Then** azok rögzítve jelennek meg
3. **Given** az árajánlat oldal megnyílt **When** a vállalt határidő mező megjelenik **Then** automatikusan a rendszer által javasolt legkorábbi befejezési dátummal töltődik fel, de szerkeszthető
4. **Given** az adatokat kitöltöttem **When** a "Mentés" gombra kattintok **Then** a `quote_service.py` `create_quote()` metódusa `(bool, str | None)` visszatéréssel menti az árajánlat adatait
5. **Given** az árajánlat mentve van **When** ismét megnyitom a munkát **Then** a mentett árajánlat adatai visszatölthetők (a munka korábban generált árajánlatai megtekinthetők)

## Tasks / Subtasks

- [x] Task 1: `quote_service.py` — `create_quote()` metódus implementálása (AC: 4)
  - [x] Metódus aláírás: `create_quote(work_order_id, material_cost, labor_cost, deadline_str) -> tuple[bool, str | None]`
  - [x] Validáció: munka létezik-e, material_cost >= 0, labor_cost >= 0, deadline_str nem üres
  - [x] Mentés: `WorkOrder.quote_material_cost`, `quote_labor_cost`, `quote_deadline`, `quote_generated_at` frissítése
- [x] Task 2: `quote_service.py` — `get_quote()` metódus implementálása (AC: 5)
  - [x] Metódus aláírás: `get_quote(work_order_id) -> dict | None`
  - [x] Visszatér: dict az összes quote mezővel (material_cost, labor_cost, deadline, generated_at, client_name, description) vagy None ha nincs
- [x] Task 3: `pages/quote_page.py` — árajánlat oldal implementálása (AC: 1, 2, 3, 5)
  - [x] `render_quote_panel(work_order_id, on_close)` függvény
  - [x] Ügyfél neve és elérhetősége, munka leírása: előre kitöltve (csak olvasható)
  - [x] Anyagköltség (Ft) és munkadíj (Ft): szerkeszthető number input
  - [x] Vállalt határidő: alapértelmezett legkorábbi dátum (`capacity_service.calculate_earliest_start()`), szerkeszthető
  - [x] "Mentés" gomb → `create_quote()` hívása + visszajelzés
  - [x] Betöltésnél: ha létező quote van, az adatokat visszatölti (`get_quote()`)
- [x] Task 4: `work_order_detail_page.py` — "Árajánlat" gomb hozzáadása (AC: 1)
  - [x] Aktív és lezárt munka detail panelén megjelenik az "Árajánlat" gomb
  - [x] Gomb kattintásra előhozza a quote panelt (inline vagy dialog)
- [x] Task 5: Tesztelés — unit teszt (AC: 1–5)
  - [x] `tests/test_quote_service.py`: `create_quote()` tesztek (sikeres mentés, validációs hibák, nem létező munka)
  - [x] `tests/test_quote_service.py`: `get_quote()` tesztek (meglévő quote visszaadása, None ha nincs)

## Dev Notes

### Adatmodell
A `WorkOrder` modell már tartalmazza az árajánlat mezőit:
- `quote_material_cost`: Float, nullable
- `quote_labor_cost`: Float, nullable
- `quote_deadline`: String(20), ISO 8601, nullable (pl. "2026-04-15")
- `quote_generated_at`: DateTime, nullable

### Legkorábbi vállalható dátum
A `capacity_service.calculate_earliest_start()` visszaadja a legkorábbi ajánlható dátumot.

### Service minta
Kövesd a `(bool, str | None)` visszatérési mintát minden mutáló metódusnál.

## Dev Agent Record

### Implementation Plan
- quote_service.py: create_quote() + get_quote() implementálása
- quote_page.py: render_quote_panel() NiceGUI komponens
- work_order_detail_page.py: "Árajánlat" gomb hozzáadása
- tests/test_quote_service.py: unit tesztek

### Completion Notes
- Story 4.2 teljes implementáció kész
- create_quote() elmenti a WorkOrder quote mezőit, validációval
- get_quote() visszaadja az összes quote adatot dict formában
- quote_page.py render_quote_panel() NiceGUI panelt valósít meg: előre kitöltött ügyfél/munka adatok, szerkeszthető anyagköltség/munkadíj/határidő
- work_order_detail_page.py aktív és lezárt munkáknál "Árajánlat" gomb megjelenik, dialog-ban nyílik a quote panel
- 6 unit teszt hozzáadva (test_quote_service.py)
- 104 meglévő teszt + 6 új = 110 teszt, mind zöld

## File List
- asztalos_app/services/quote_service.py (módosítva)
- asztalos_app/pages/quote_page.py (módosítva)
- asztalos_app/pages/work_order_detail_page.py (módosítva)
- asztalos_app/tests/test_quote_service.py (létrehozva)

## Change Log
- 2026-03-27: Story 4.2 implementálva — árajánlat service, quote page, teszt

### Review Findings
- [x] [Review][Patch] `ui.timer` callback hiányzó argumentum — `feedback_label.set_visibility` argument nélkül hívódik → RuntimeError [quote_page.py:~149] — ✅ javítva
- [x] [Review][Patch] `from datetime import date` felesleges import [quote_page.py:8] — ✅ javítva
- [x] [Review][Patch] Inline SQLAlchemy importok `get_quote()` belsejében — modul szintre kell emelni [quote_service.py:50-51] — ✅ javítva
