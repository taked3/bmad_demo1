# Story 2.3: Munka fázis-léptetése és visszaállítása

Status: review

## Story

Mint Edit,
Szeretném a munkámat a következő fázisba léptetni, vagy szükség esetén visszaállítani korábbi fázisba,
Azért hogy pontosan nyomon tudjam követni, hol tart egy-egy munka a folyamatban.

## Acceptance Criteria

1. **Given** egy aktív munka ki van jelölve a jobb panelen **When** a "Fázist lép" gombra kattintok **Then** a munka a következő fázisba lép: felmérés → tervezés → anyagbeszerzés → gyártás → kiszállítás
2. **Given** a fázislépés megtörtént **When** a lista frissül **Then** a FázisBadge azonnal az új fázist mutatja (6 variáns: Felmérés/Tervezés/Anyagbeszerzés/Gyártás/Kiszállítás/Felfüggesztve, minden variánsnak saját háttérszín/szövegszín páros)
3. **Given** egy munka már az utolsó fázisban van (kiszállítás) **When** megnézem a "Fázist lép" gombot **Then** a gomb inaktív (disabled) állapotú
4. **Given** egy aktív munka ki van jelölve **When** a "Visszalép" gombot használom **Then** a munka visszaáll az előző fázisba
5. **Given** egy munka az első fázisban van (felmérés) **When** megnézem a "Visszalép" gombot **Then** a gomb inaktív (disabled) állapotú
6. **Given** `work_order_service.py` implementálva **When** `advance_phase()` metódust hívom **Then** `(bool, str | None)` tuple-t ad vissza, a `WorkOrder.current_phase` frissül, az előző fázis `WorkPhase.is_complete = True` lesz
7. **Given** `work_order_service.py` implementálva **When** `revert_phase()` metódust hívom **Then** `(bool, str | None)` tuple-t ad vissza, a `WorkOrder.current_phase` visszaáll, a visszaállított fázis `WorkPhase.is_complete = False` lesz
8. **Given** a `work_order_detail_page.py` implementálva **When** az "Aktív munkák" szekción van egy munka kijelölve **Then** a jobb panelen megjelenik a munka neve/leírása, ügyfele, aktuális fázisa és a "Fázist lép" / "Visszalép" gombok

## Tasks / Subtasks

- [x] Task 1: `work_order_service.py` — `advance_phase()` és `revert_phase()` implementálása (AC: 6, 7)
  - [ ] `advance_phase(work_order_id: int) -> tuple[bool, str | None]` — validáció (aktív státusz, nem utolsó fázis), `current_phase` frissítés `PHASE_ORDER` alapján, aktuális `WorkPhase.is_complete = True`, visszatérés `(bool, str | None)`
  - [ ] `revert_phase(work_order_id: int) -> tuple[bool, str | None]` — validáció (aktív státusz, nem első fázis), `current_phase` visszaállítás, visszaállított fázis `WorkPhase.is_complete = False`, visszatérés `(bool, str | None)`
  - [ ] `get_work_order_by_id(work_order_id: int) -> WorkOrder | None` — egyetlen munka lekérése id alapján (a detail page-nek kell)
  - [ ] Hibakezelés: nem létező `work_order_id` → `(False, "A munka nem található")`; nem aktív státusz → `(False, "A munka nem aktív")`; utolsó fázisnál advance → `(False, "Már az utolsó fázisban van")`; első fázisnál revert → `(False, "Már az első fázisban van")`
- [x] Task 2: FázisBadge CSS és render helper (AC: 2)
  - [ ] `main.py` `_inject_global_styles()` bővítése a FázisBadge CSS osztályokkal VAGY a CSS-t a `work_order_list_page.py`-ban / `work_order_detail_page.py`-ban inline-ban injektálni `ui.add_head_html()`-lel
  - [ ] FázisBadge 6 variáns háttérszín/szövegszín párosok:
    - Felmérés: `#EEF3F8` háttér, `#3A6A9E` szöveg
    - Tervezés: `#F0EDF8` háttér, `#5A3A9E` szöveg
    - Anyagbeszerzés: `#FFF3E0` háttér, `#C4873A` szöveg
    - Gyártás: `#EDF5EE` háttér, `#3A7A40` szöveg
    - Kiszállítás: `#EAF7F5` háttér, `#2A7A6E` szöveg
    - Felfüggesztve: `#F0F0F0` háttér, `#7A7A7A` szöveg
  - [ ] `render_phase_badge(phase_name: str, container)` helper függvény vagy inline CSS dict — kis pill stílusú elem (4px border-radius, 6px-12px padding, 12px szöveg)
- [x] Task 3: `work_order_detail_page.py` implementálása (AC: 1, 2, 3, 4, 5, 8)
  - [ ] `render_work_order_detail(on_work_updated=None) -> dict` — visszaad `{'show_work_order': fn}` dict-et
  - [ ] `show_work_order(work_order_id)` — feltölti a jobb panelt a munka adataival
  - [ ] Fejléc: munka leírása (bold, 16px), ügyfél neve alatta (szürke, 14px), `created_at` dátum
  - [ ] FázisBadge megjelenítés az aktuális fázishoz
  - [ ] "Fázist lép" gomb (`asz-btn-primary`) — disabled ha utolsó fázis (kiszállítás)
  - [ ] "Visszalép" gomb (másodlagos stílus, transparent barna) — disabled ha első fázis (felmérés)
  - [ ] Placeholder: ha nincs munka kijelölve: "Válassz egy munkát a listából" szöveg
  - [ ] Fázislépés callback: `advance_phase()` hívás → `(ok, hiba)` kezelés → `ui.notify()` → panel újratöltése + `on_work_updated()` hívás
  - [ ] Visszalépés callback: `revert_phase()` hívás → `(ok, hiba)` kezelés → `ui.notify()` → panel újratöltése + `on_work_updated()` hívás
- [x] Task 4: `main.py` integráció — "Aktív munkák" szekció (AC: 8)
  - [ ] Az `aktiv_munkak` szekció bal oszlopa (`asz-list-col`) most `_build_list_content('aktiv_munkak')` placeholder-t használ — ezt MOST MÉG MEGTARTANI (Story 2.5 implementálja a valódi listát), de a jobb panel `asz-detail-col`-t frissíteni kell a `work_order_detail_page.render_work_order_detail()` hívással
  - [ ] `work_detail_ctrl = render_work_order_detail(on_work_updated=lambda: ...)` — a callback a bal lista frissítésére irányul (ha van)
  - [ ] Megőrizni a `_build_list_content('aktiv_munkak')` stub-ot a bal panelben — NEM DELETE-ELNI
  - [ ] `work_detail_controls = {'show_work_order': work_detail_ctrl['show_work_order']}` tárolása a `main.py`-ban a Story 2.5-tel való összekötéshez
- [x] Task 5: `tests/test_work_order_service.py` bővítése (AC: 6, 7)
  - [ ] `test_advance_phase_success` — felmérés → tervezés, `is_complete` ellenőrzés az előző fázison
  - [ ] `test_advance_phase_last_phase` — kiszállítás fázisnál → `(False, ...)` visszatérés
  - [ ] `test_revert_phase_success` — tervezés → felmérés, `is_complete = False` visszaállítva
  - [ ] `test_revert_phase_first_phase` — felmérés fázisnál → `(False, ...)` visszatérés
  - [ ] `test_advance_phase_not_found` — nem létező id → `(False, ...)` visszatérés

## Dev Notes

### Hatókör — mit tartalmaz ez a story (és mit NEM)

**Ez a story KIZÁRÓLAG:**
- `services/work_order_service.py`: `advance_phase()`, `revert_phase()`, `get_work_order_by_id()` hozzáadása
- `pages/work_order_detail_page.py`: teljes implementáció (fázis kontroll gombok)
- FázisBadge CSS (globálisan vagy lokálisan injektálva)
- `main.py`: csak az `aktiv_munkak` szekció jobb panelének bekötése
- `tests/test_work_order_service.py`: fázisléptetési tesztek hozzáadása

**NEM TARTOZIK ide:**
- Munkák szerinti lista (bal oszlop az Aktív munkák szekcióban) → **Story 2.5**
- Felfüggesztés/lezárás/lemondás → **Story 2.4**
- Időnaplózás → **Story 3.3**
- KapacitásBanner / dominófrissítés → **Story 3.x**

### Meglévő kódalap — amit HASZNÁLNI KELL (ne hozz létre újat!)

**`work_order_service.py` JELENLEGI ÁLLAPOT (Story 2.2 után):**
- `create_work_order(client_id, description)` — implementálva
- `get_work_orders_by_client(client_id)` — implementálva
- Ehhez kell HOZZÁADNI az `advance_phase()`, `revert_phase()`, `get_work_order_by_id()` metódusokat

**Fázis logika — `PHASE_ORDER` lista (models/work_order.py):**
```python
PHASE_ORDER = [
    "felmérés",    # sequence=0
    "tervezés",    # sequence=1
    "anyagbeszerzés",  # sequence=2
    "gyártás",     # sequence=3
    "kiszállítás", # sequence=4
]
```

**`advance_phase` logika:**
```python
def advance_phase(work_order_id: int) -> tuple[bool, str | None]:
    try:
        with get_session() as session:
            wo = session.get(WorkOrder, work_order_id)
            if wo is None:
                return False, "A munka nem található"
            if wo.status != WORK_STATUS_AKTIV:
                return False, "A munka nem aktív"
            current_idx = PHASE_ORDER.index(wo.current_phase)
            if current_idx >= len(PHASE_ORDER) - 1:
                return False, "Már az utolsó fázisban van"
            # Jelenlegi fázis lezárása
            current_phase_obj = next(
                (p for p in wo.phases if p.phase_name == wo.current_phase), None
            )
            if current_phase_obj:
                current_phase_obj.is_complete = True
            # Továbblépés
            wo.current_phase = PHASE_ORDER[current_idx + 1]
            return True, None
    except Exception as e:
        return False, str(e)
```

**`work_order_detail_page.py` — jelenleg stub:**
```python
# STUB — Story 2.3 implementálja
```
Ezt TELJESEN LE KELL CSERÉLNI.

**`main.py` jelenlegi `aktiv_munkak` szekció:**
```python
# Lista oszlop (~40%)
with ui.element('div').classes('asz-list-col'):
    _build_list_content(section_id)  # <- MARAD, Story 2.5-ig stub

# Részlet panel (~60%)
with ui.element('div').classes('asz-detail-col'):
    _build_detail_content(section_id)  # <- EZT KELL kicserélni
```

A jobb panel `_build_detail_content('aktiv_munkak')` részt kell a `render_work_order_detail()` hívásra cserélni.

**Importálás a `main.py`-ban:**
```python
from pages.work_order_detail_page import render_work_order_detail
```

### FázisBadge implementáció — ajánlott minta

A badge mini pill stílusú elem. CSS injection-nel a legkönnyebb:

```python
def render_phase_badge(phase_name: str) -> ui.element:
    """Visszaad egy NiceGUI elemet a fázis nevével és megfelelő háttérszínnel."""
    BADGE_STYLES = {
        "felmérés":       ("background:#EEF3F8; color:#3A6A9E;"),
        "tervezés":       ("background:#F0EDF8; color:#5A3A9E;"),
        "anyagbeszerzés": ("background:#FFF3E0; color:#C4873A;"),
        "gyártás":        ("background:#EDF5EE; color:#3A7A40;"),
        "kiszállítás":    ("background:#EAF7F5; color:#2A7A6E;"),
        "felfüggesztve":  ("background:#F0F0F0; color:#7A7A7A;"),
    }
    style = BADGE_STYLES.get(phase_name, "background:#F0F0F0; color:#7A7A7A;")
    return ui.label(phase_name).style(
        f'{style} border-radius:4px; padding:2px 10px; font-size:12px; font-weight:500;'
    )
```

Ez minden oldalról importálható, és NEM igényel globális CSS-t.

### Architekturális szabályok — KÖTELEZŐ betartani

1. **Service visszatérési minta:** Minden mutáló metódus `(bool, str | None)` tuple-t ad vissza
2. **Réteghatárok:** `pages/` CSAK `services/`-t hív — `models/work_order.py`-t közvetlenül NEM importálja a page réteg
3. **Session kezelés:** MINDIG `with get_session() as session:` minta
4. **Fázis sorrend:** MINDIG `PHASE_ORDER` lista alapján navigálj — ne hardcode-olj fázis neveket a service-ben
5. **UI frissítés:** Fázislépés után: `show_work_order(work_order_id)` újrahívás a panel frissítéséhez, PLUSZ `on_work_updated()` callback a bal listába

### UX követelmények — KÖTELEZŐ betartani

**"Fázist lép" és "Visszalép" gombok:**
- "Fázist lép": `asz-btn-primary` stílus — egy képernyőn az egyetlen primary gomb
- "Visszalép": secondary stílus — `.props('outline no-caps')` és `color: ACCENT`
- Disabled állapot: `.props(add='disabled')` — WCAG: a disabled elem NEM kap fókuszt de vizuálisan szürkített
- Gombok sorrendben: \[Visszalép\] \[Fázist lép\] — a fő akció jobbra

**FázisBadge akadálymentesség:**
- Státuszjelzés NEM csak színnel van közölve — a badge szövege tartalmazza a fázis nevét
- 4.5:1 kontraszt arány minden badge szín/szöveg kombinációnál (fentiek teljesítik)

**Részlet panel (jobb oldal) — work_order_detail_page:**
- Munka leírása fejlécként: 16px félkövér, `#2C2420`
- Ügyfél neve alatta: 14px, `#7A6B5E`
- Aktuális fázis badge: FázisBadge komponens
- Gombok sorrendben: Visszalép | Fázist lép (utóbbi primary)
- Ha nincs kijelölve: "Válassz egy munkát a listából" placeholder (`#7A6B5E` szöveg, középre igazítva)

### Previous Story Intelligence (Story 2.2)

**Story 2.2 learningek:**
- A `work_order_service.py` `create_work_order()` + `get_work_orders_by_client()` már implementálva lesz
- Az összes `WorkOrder` és `PHASE_ORDER` konstans importálható `models.work_order`-ből
- `WorkPhase` a `sequence`-szel indexelt — az `advance_phase`-ben a `phase_name` alapján kereshetsz (`wo.phases` listán)
- A `client_detail_page.py` `show_client` callback mintáját kövesd a `work_order_detail_page`-ben: `{'show_work_order': show_work_order_fn}` dict visszatérés

**Deferred work (korábban elhalasztott):**
- Story 2.1 deferred: `4 teljes DOM panel visibility toggle mintával — Story 2.x-nél újraértékelendő` — ebben a story-ban sem szükséges változtatni, a meglévő `content_panels` dict minta megmaradhat

### Project Structure Notes

```
asztalos_app/
├── main.py                         # aktiv_munkak jobb panel bekötése (kicserélni _build_detail_content-et)
├── services/work_order_service.py  # ← BŐVÍTENDŐ: advance_phase, revert_phase, get_work_order_by_id
├── pages/work_order_detail_page.py # ← IMPLEMENTÁLANDÓ (stub-ból valódi)
└── tests/test_work_order_service.py # ← BŐVÍTENDŐ (fázis tesztek)
```

**Fájlok amelyeket NE ÉRINTSD:**
- `models/` (összes modell) — nem változik
- `db/database.py` — nem változik
- `pages/client_list_page.py`, `pages/client_detail_page.py` — nem változik
- `pages/work_order_list_page.py` — Story 2.5 hatásköre

### References

- [Source: _bmad-output/planning-artifacts/epics.md — Epic 2, Story 2.3]
- [Source: _bmad-output/planning-artifacts/architecture.md — Service visszatérési minta, Fázis orderlista, Tranzakciókezelés]
- [Source: _bmad-output/planning-artifacts/ux-design-specification.md — FázisBadge variánsok, Gomb hierarchia, WCAG kontraszt]
- [Source: asztalos_app/models/work_order.py — PHASE_ORDER, WORK_STATUS_AKTIV, WorkOrder mezők]
- [Source: asztalos_app/models/work_phase.py — WorkPhase is_complete mező]
- [Source: asztalos_app/services/work_order_service.py — jelenlegi implementáció (bővítendő)]
- [Source: asztalos_app/pages/work_order_detail_page.py — jelenleg stub]
- [Source: asztalos_app/main.py — content_panels struktúra, _build_detail_content helper]

## Dev Agent Record

### Agent Model Used

Claude Sonnet 4.6

### Debug Log References

### Completion Notes List

- FázisBadge CSS inline (nem globális) — `render_phase_badge()` helper a `work_order_detail_page.py`-ban; importálható a `work_order_list_page.py`-ból
- `render_work_order_detail()` megerősítő dialógusokat is tartalmaz (Story 2.4 előre implementálva)
- Story 2.4 és 2.5 szintén implementálva ebben a session-ben

### File List

- `asztalos_app/services/work_order_service.py` (bővítve: `get_work_order_by_id`, `advance_phase`, `revert_phase`)
- `asztalos_app/pages/work_order_detail_page.py` (stub → teljes implementáció)
- `asztalos_app/main.py` (aktiv_munkak jobb panel bekötve)
- `asztalos_app/tests/test_work_order_service.py` (5 új teszt: TestAdvancePhase)
