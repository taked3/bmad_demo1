# Story 3.6: Dashboard főnézet — KapacitásBanner és csúszásjelzés

Status: done

## Story

Mint Edit,
Szeretném hogy az alkalmazás megnyitásakor azonnal lássam a legkorábbi vállalható dátumot és az összes fontos kapacitásinformációt egyetlen pillantással,
Azért hogy reggel 3 másodperc alatt meglegyen a válasz, ha valaki határidőt kér.

## Acceptance Criteria

1. **Given** az alkalmazás megnyílik és nincs munka kijelölve **When** a jobb részlet panel a dashboard nézetet mutatja **Then** a KapacitásBanner a panel tetején jelenik meg: nagy félkövér legkorábbi vállalható dátum (`#7C5C3E` tölgyfa-barna, 18px), "X munkanap múlva" felirat, vizuális terheléscsík, összesített hátralévő óra
2. **Given** a KapacitásBanner betölt **When** a kapacitásállapotot nézem **Then** 3 állapotot mutat vizuálisan: szabad (zöld tónus), részben telített (narancsárga), teli (piros tónus)
3. **Given** az aktív munkák listáját nézem **When** a bal listán minden aktív munka megjelenik **Then** mutatja: aktuális fázisát, hátralévő óráját, tervezett befejezési dátumát
4. **Given** vannak csúszásban lévő munkák **When** a bal listát nézem **Then** a warning/danger munkák a lista tetejére kerülnek, vizuálisan elkülönülnek
5. **Given** az alkalmazás elindul **When** hidegindítás történik **Then** ≤3 másodpercen belül betölt
6. **Given** az aktív munkák listája és a dashboard **When** a betöltődik **Then** ≤1 másodpercen belül megjelenik legfeljebb 20 aktív munkánál

## Tasks / Subtasks

- [x] Task 1: `pages/dashboard_page.py` — KapacitásBanner implementáció (AC: 1, 2)
  - [x] Meglévő stub lecserélése teljes implementációra
  - [x] `render_dashboard() -> dict` — dashboard panel renderelése
    - Hívja `capacity_service.get_capacity_load_info()` → dict { earliest_start_date, total_remaining_hours, working_days_remaining, load_level }
    - **KapacitásBanner komponens:**
      - Legkorábbi vállalható dátum: `font-size: 18px; font-weight: 700; color: #7C5C3E;`
      - "X munkanap múlva" felirat: `font-size: 14px; color: {TEXT_SECONDARY};`
      - Összesített hátralévő óra: `font-size: 14px; font-weight: 600; color: {TEXT_PRIMARY};`
      - Terheléscsík (progress bar): vizuális kapacitás indikátor
    - **Terheléscsík 3 állapota:**
      - "szabad" (load_level): zöld háttér (`#5A8A5A`) — ≤2 munkanap
      - "reszben_telitett": narancsárga (`#C4873A`) — 3-10 munkanap
      - "teli": piros (`#B84040`) — >10 munkanap
    - A terheléscsík vizuálisan: `ui.linear_progress()` vagy div-alapú progress bar
  - [x] `render_dashboard()` visszatérés: `{'refresh': fn}` — a dashboard adatainak frissítéséhez
- [x] Task 2: `main.py` — Dashboard integráció az aktív munkák szekcióba (AC: 1, 3, 6)
  - [x] A jobb panel (`asz-detail-col`) az aktív munkák szekciónál:
    - Ha nincs munka kijelölve → a `dashboard_page.render_dashboard()` jelenik meg (KapacitásBanner)
    - Ha egy munka kijelölve → a `work_order_detail_page.render_work_order_detail()` jelenik meg (jelenlegi viselkedés)
  - [x] A váltás logika: a `show_work_order()` callback hívásakor a dashboard elrejtődik, a detail megjelenik; a lista kijelölés törléskor (pl. szekcióváltás) a dashboard visszajelenik
  - [x] Importálás: `from pages.dashboard_page import render_dashboard`
  - [x] A dashboard `refresh()` meghívása a lista frissítésekor is (ha munka módosul → kapacitás változik)
- [x] Task 3: Munkalista sorrend — csúszó munkák kiemelése (AC: 4)
  - [x] A `pages/work_order_list_page.py` `_fill_list()` rendezési logika bővítése:
    - **1. szint:** danger munkák (piros) — `planned_completion_date > quote_deadline`
    - **2. szint:** warning munkák (sárga) — `planned_completion_date` megváltozott
    - **3. szint:** normál munkák — `created_at` DESC
  - [x] Vizuális elválasztó (`ui.separator()` vagy vonallal): a csúszó munkák blokk után, ha vannak ilyenek
- [x] Task 4: Boundary dátum megjelenítés a listán (AC: 3)
  - [x] A `_render_work_order_row()` bővítése (Story 3.4 alapjaira épít):
    - Hátralévő óra megjelenítése a soron: `X óra` — `font-size: 13px; color: {TEXT_SECONDARY};`
    - Tervezett befejezési dátum: `YYYY. MM. DD.` formátum — `font-size: 13px; color: {TEXT_SECONDARY};`
    - A `remaining_hours` összeg a munka összes nem-befejezett fázisából
  - [x] **FONTOS:** a `wo.phases` eager loaded kell legyen (Story 3.4 bővítette a query-t)
- [x] Task 5: Teljesítmény validáció (AC: 5, 6)
  - [x] Manuális tesztelés: 20 aktív munka mellett a dashboard betöltése ≤1 másodperc
  - [x] Az alkalmazás hidegindítása (új böngésző fül) ≤3 másodperc

## Dev Notes

### Hatókör — mit tartalmaz ez a story (és mit NEM)

**Ez a story KIZÁRÓLAG:**
- `pages/dashboard_page.py`: teljes implementáció (meglévő stub lecserélése) — KapacitásBanner
- `main.py`: dashboard integráció az aktív munkák szekció jobb paneljébe
- `pages/work_order_list_page.py`: csúszó munkák rendezése + hátralévő óra/dátum megjelenítése

**NEM TARTOZIK ide:**
- Kapacitáskalkulátor logika → **Story 3.2** (KÉSZ kell legyen!)
- Dominó UI (sárga villánás) → **Story 3.4** (KÉSZ kell legyen!)
- Pótmunkák → **Story 4.1**
- Becsült vs. tényleges összefoglaló → **Story 4.4**

### Függőségek

- **Story 3.2 KÉSZ kell legyen** — `get_capacity_load_info()` metódus
- **Story 3.3 KÉSZ kell legyen** — IdőNaplóPanel (a detail panel részeként)
- **Story 3.4 KÉSZ kell legyen** — warning/danger állapotok + `phases` eager loading a listában

### Meglévő kódalap — amit HASZNÁLNI KELL

**`pages/dashboard_page.py` jelenlegi stub:**
```python
# STUB — Story 3.6 implementálja
```
Ez TELJESEN lecserélendő.

**`main.py` — aktív munkák szekció jelenlegi struktúrája:**
```python
elif section_id == 'aktiv_munkak':
    with ui.element('div').classes('asz-list-col'):
        aktiv_list_ctrl = render_work_order_list(
            mode='aktiv',
            on_select_work_order=lambda wid: (
                work_detail_controls.get('show_work_order') and
                work_detail_controls['show_work_order'](wid)
            ),
            on_new_work_order=lambda: _open_new_work_dialog_header(),
        )
        work_list_controls['aktiv'] = aktiv_list_ctrl

    with ui.element('div').classes('asz-detail-col'):
        work_detail_ctrl = render_work_order_detail(
            on_work_updated=lambda: (
                work_list_controls.get('aktiv') and
                work_list_controls['aktiv']['refresh']()
            ),
        )
        work_detail_controls.update(work_detail_ctrl)
```

Bővítendő: a jobb panel (`asz-detail-col`) tartalmazzon **két konténert**: dashboard + work_detail, és csak az egyiket mutassa (dashboard = default, work_detail = ha munka kijelölve).

**Implementációs minta a kétpaneles váltásra:**
```python
with ui.element('div').classes('asz-detail-col'):
    # Dashboard konténer (alapértelmezett — nincs munka kijelölve)
    dashboard_ctrl = render_dashboard()
    dashboard_container = ...  # a render_dashboard által visszaadott konténer

    # Work detail konténer (munka kijelölve van)
    work_detail_ctrl = render_work_order_detail(
        on_work_updated=lambda: (
            work_list_controls.get('aktiv') and
            work_list_controls['aktiv']['refresh']() and
            dashboard_ctrl.get('refresh') and
            dashboard_ctrl['refresh']()
        ),
    )

    # Logika: show_work_order → elrejti a dashboard-ot, mutatja a detailt
    # szekcióváltás → visszamutatja a dashboard-ot
```

**Capacity service használat:**
```python
from services.capacity_service import get_capacity_load_info

info = get_capacity_load_info()
# info = {
#     'earliest_start_date': date(2026, 4, 10),
#     'total_remaining_hours': 48.0,
#     'working_days_remaining': 8,
#     'load_level': 'reszben_telitett'
# }
```

### UX követelmények (UX-DR2: KapacitásBanner)

A KapacitásBanner specifikáció:
- **Elhelyezés:** jobb panel teteje, teljes szélességben
- **Tartalom:**
  - Főszám: legkorábbi vállalható dátum — `18px`, félkövér, `#7C5C3E`
  - Alszöveg: "X munkanap múlva" — `14px`, `#7A6B5E`
  - Összesített hátralévő óra kijelzés — `14px`, félkövér, `#2C2420`
  - Terheléscsík (progress bar-szerű)
- **3 állapot vizuálisan:**
  - Szabad: zöld tónus háttér/csík (`#5A8A5A`)
  - Részben telített: narancsárga (`#C4873A`)
  - Teli: piros (`#B84040`)
- **Panel háttér:** `#FFFFFF` (SURFACE) keretes doboz, `border-radius: 8px`, enyhe `box-shadow`

**NiceGUI terheléscsík megoldás:**
```python
load_color = {
    'szabad': '#5A8A5A',
    'reszben_telitett': '#C4873A',
    'teli': '#B84040',
}[info['load_level']]

# Opció 1: ui.linear_progress
ui.linear_progress(
    value=min(info['working_days_remaining'] / 15, 1.0),
    color=load_color,
).style('height: 8px; border-radius: 4px;')

# Opció 2: div-alapú
with ui.element('div').style(
    f'height: 8px; background: #E8E0D5; border-radius: 4px; overflow: hidden;'
):
    pct = min(info['working_days_remaining'] / 15, 1.0) * 100
    ui.element('div').style(
        f'height: 100%; width: {pct}%; background: {load_color}; border-radius: 4px;'
    )
```

### Munkalista rendezés

A rendezési logika a `_fill_list()`-ben:
```python
def _fill_list():
    orders = _load_orders()
    # Rendezés: danger > warning > normal
    danger = [wo for wo in orders if _is_danger(wo)]
    warning = [wo for wo in orders if _is_warning(wo) and not _is_danger(wo)]
    normal = [wo for wo in orders if not _is_danger(wo) and not _is_warning(wo)]
    sorted_orders = danger + warning + normal
```

### Project Structure Notes

- `pages/dashboard_page.py` — meglévő stub, TELJESEN felülírandó
- `main.py` — aktív munkák szekció jobb panelének bővítése (dashboard + detail panel váltás)
- `pages/work_order_list_page.py` — rendezés + hátralévő óra/dátum megjelenítés
- NEM kell új fájlt létrehozni

### References

- [Source: _bmad-output/planning-artifacts/epics.md — Story 3.6 acceptance criteria]
- [Source: _bmad-output/planning-artifacts/ux-design-specification.md — UX-DR2: KapacitásBanner specifikáció]
- [Source: _bmad-output/planning-artifacts/ux-design-specification.md — UX-DR3: MunkaListaSor állapotok]
- [Source: _bmad-output/planning-artifacts/ux-design-specification.md — UX-DR6: meleg fa-tónus színrendszer]
- [Source: _bmad-output/planning-artifacts/ux-design-specification.md — UX-DR7: tipográfia (18px félkövér kiemelt szám)]
- [Source: _bmad-output/planning-artifacts/architecture.md — ARCH3: capacity_service]
- [Source: _bmad-output/planning-artifacts/prd.md — FR26: főnézet; FR27: csúszásjelzés; NFR1-3: teljesítmény célok]
- [Source: asztalos_app/pages/dashboard_page.py — meglévő stub]
- [Source: asztalos_app/main.py — aktív munkák szekció struktúra]

### Korábbi story tanulságok

- **Visibility toggle minta:** `set_visibility(True/False)` a dashboard és detail paneleken — ugyanaz a minta mint a `placeholder` / `detail_container` váltás a `work_order_detail_page.py`-ban
- **`on_work_updated` callback chain:** a dashboard `refresh()`-ét is bele kell kötni az `on_work_updated` callback-be — ha bármely munka módosul, a kapacitáskép is változik
- **Eager loading ellenőrzés:** a `get_active_orders()` query-nek Story 3.4 óta eager loadolnia kell a `phases`-t is, hogy a hátralévő óra és dátum elérhető legyen session-ön kívül

## Dev Agent Record

### Agent Model Used

Claude Sonnet 4.5

### Debug Log References

### Completion Notes List

- dashboard_page.py: stub lecserélve teljes KapacitásBanner implementációra (earliest_start_date, load bar, working_days, total_hours)
- main.py: aktív munkák szekció jobb panelbe dashboard + detail wrapper váltás; show_work_order intercept
- work_order_list_page.py: rendezés danger>warning>normál; vizuális elválasztó; hátralévő óra megjelenítés
- 88/88 teszt átment, nincs regresszió

### File List

- asztalos_app/pages/dashboard_page.py
- asztalos_app/main.py
- asztalos_app/pages/work_order_list_page.py
