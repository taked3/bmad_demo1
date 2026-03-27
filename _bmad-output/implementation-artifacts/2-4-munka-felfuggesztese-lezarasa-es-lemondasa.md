# Story 2.4: Munka felfüggesztése, lezárása és lemondása

Status: review

## Story

Mint Edit,
Szeretném egy munkát felfüggeszteni, lezárni, vagy lemondottnak jelölni,
Azért hogy a kapacitásképem mindig a valóságot tükrözze, és az előzmények megmaradjanak.

## Acceptance Criteria

1. **Given** egy aktív munka ki van jelölve a jobb panelen **When** a "Felfüggeszt" gombra kattintok **Then** a munka státusza `felfüggesztett` lesz, kikerül az aktív kapacitásból, a listán szürkített megjelenéssel és "Felfüggesztve" FázisBadge-dzsel jelenik meg
2. **Given** egy aktív munka ki van jelölve **When** a "Lezár" gombra kattintok **Then** megerősítő modális jelenik meg; jóváhagyás után a munka státusza `lezárt` lesz, `closed_at` időbélyeggel, és a lezárt munkák szekciója alá kerül
3. **Given** egy aktív munka ki van jelölve **When** a "Lemondott" gombra kattintok **Then** megerősítő modális jelenik meg; jóváhagyás után a munka státusza `lemondott` lesz, kikerül az aktív kapacitásból, de az előzmény megtekinthető marad
4. **Given** egy `felfüggesztett` státuszú munka a listán **When** megnézem **Then** `inactive` állapotban jelenik meg: szürkített szöveg, szürke státusz-dot, "Felfüggesztve" FázisBadge
5. **Given** egy `lemondott` státuszú munka a listán **When** megnézem **Then** szintén `inactive` állapotban jelenik meg a listán ahol látható (Lezárt munkák szekcióban)
6. **Given** `work_order_service.py` implementálva **When** `suspend_work_order()` metódust hívom **Then** `(bool, str | None)` visszatérés; a státusz `felfüggesztett`-re vált; csak `aktív` státuszú munkán működik
7. **Given** `work_order_service.py` implementálva **When** `close_work_order()` metódust hívom **Then** `(bool, str | None)` visszatérés; a státusz `lezárt`-ra vált, `closed_at = datetime.now(timezone.utc)` beállítva; csak `aktív` vagy `felfüggesztett` státuszú munkán működik
8. **Given** `work_order_service.py` implementálva **When** `cancel_work_order()` metódust hívom **Then** `(bool, str | None)` visszatérés; a státusz `lemondott`-ra vált; csak `aktív` vagy `felfüggesztett` státuszú munkán működik
9. **Given** a megerősítő modál megnyílik (lezárás vagy lemondás) **When** az Escape billentyűt nyomom vagy a "Mégsem" gombra kattintok **Then** a modál bezáródik, a munka státusza NEM változik

## Tasks / Subtasks

- [x] Task 1: `work_order_service.py` — `suspend_work_order()`, `close_work_order()`, `cancel_work_order()` implementálása (AC: 6, 7, 8)
  - [ ] `suspend_work_order(work_order_id: int) -> tuple[bool, str | None]` — csak `aktív` státuszból lép át `felfüggesztett`-re; más státusznál: `(False, "A munka nem aktív")`
  - [ ] `close_work_order(work_order_id: int) -> tuple[bool, str | None]` — `aktív` vagy `felfüggesztett` státuszból `lezárt`-ra; `closed_at = datetime.now(timezone.utc)` beállítása; más státusznál hiba
  - [ ] `cancel_work_order(work_order_id: int) -> tuple[bool, str | None]` — `aktív` vagy `felfüggesztett` státuszból `lemondott`-ra; más státusznál hiba
  - [ ] Mindhárom metódus: `(False, "A munka nem található")` ha nincs ilyen id
  - [ ] Hibakezelés: Exception elkapása és `(False, str(e))` visszatérés
- [x] Task 2: Megerősítő modális ablakok a `work_order_detail_page.py`-ban (AC: 2, 3, 9)
  - [ ] "Lezár" gombhoz: `ui.dialog()` megerősítő modál — "Biztosan le szeretnéd zárni ezt a munkát?" szöveg + "Lezárás" (primary) + "Mégsem" gombok; Escape bezárja
  - [ ] "Lemondott" gombhoz: hasonló modál — "Biztosan lemondottnak jelölöd ezt a munkát? Az előzmény megmarad." szöveg
  - [ ] Max. 1 modál egyszerre — NiceGUI `ui.dialog()` minta
  - [ ] Megerősítés után: service hívás → `(ok, hiba)` kezelés → `ui.notify()` → panel + lista frissítés
- [x] Task 3: `work_order_detail_page.py` bővítése — státuszváltás gombok (AC: 1, 2, 3, 4)
  - [ ] "Felfüggeszt" gomb hozzáadása (secondary, narancs/veszélyes stílus) — csak `aktív` munkán látható/aktív
  - [ ] "Lezár" gomb hozzáadása — csak `aktív` vagy `felfüggesztett` munkán látható/aktív; megerősítő modállal
  - [ ] "Lemondott" gomb hozzáadása — csak `aktív` vagy `felfüggesztett` munkán látható/aktív; megerősítő modállal
  - [ ] Ha a munka `felfüggesztett`: megjeleníteni a "Felfüggesztve" FázisBadge-et + "Aktivál" gomb (státusz visszaállítás `aktív`-ra — ez is szolgálat metódust igényel: `reactivate_work_order()`)
  - [ ] Ha a munka `lezárt` vagy `lemondott`: csak olvasható nézet, gombok nem jelennek meg
  - [ ] `on_work_updated()` callback hívása minden sikeres státuszváltás után
- [x] Task 3b: `work_order_service.py` — `reactivate_work_order()` hozzáadása (felfüggesztett → aktív)
  - [ ] `reactivate_work_order(work_order_id: int) -> tuple[bool, str | None]` — `felfüggesztett` státuszból `aktív`-ra; más státusznál `(False, "A munka nem felfüggesztett")`
- [x] Task 4: MunkaListaSor `inactive` állapot CSS — felfüggesztett/lemondott (AC: 4, 5)
  - [ ] `asz-list-row-inactive` CSS osztály: szürkített szöveg (`color: #A89E95`), szürke státusz-dot
  - [ ] Ez a CSS a Story 2.5-ben lesz teljes mértékben felhasználva (`work_order_list_page.py`), de az osztálydefiníciót már most kell belevenni a globális CSS-be
  - [ ] A CSS injektálás helye: `main.py` `_inject_global_styles()` bővítése `asz-list-row-inactive`-vel és státusz-dot stílusokkal
- [x] Task 5: `tests/test_work_order_service.py` bővítése (AC: 6, 7, 8)
  - [ ] `test_suspend_work_order_success` — aktív munka → státusz `felfüggesztett`
  - [ ] `test_suspend_work_order_not_active` — már felfüggesztett munka → `(False, ...)` visszatérés
  - [ ] `test_close_work_order_success` — aktív munka → státusz `lezárt`, `closed_at` nem None
  - [ ] `test_close_work_order_from_suspended` — felfüggesztett → `lezárt` is működik
  - [ ] `test_cancel_work_order_success` — aktív munka → státusz `lemondott`
  - [ ] `test_reactivate_work_order_success` — felfüggesztett → `aktív`

## Dev Notes

### Hatókör — mit tartalmaz ez a story (és mit NEM)

**Ez a story KIZÁRÓLAG:**
- `services/work_order_service.py`: `suspend_work_order()`, `close_work_order()`, `cancel_work_order()`, `reactivate_work_order()` hozzáadása
- `pages/work_order_detail_page.py` bővítése: státuszváltás gombok + megerősítő modálok
- `main.py` `_inject_global_styles()`: `asz-list-row-inactive` CSS hozzáadása
- `tests/test_work_order_service.py`: státuszváltás tesztek

**NEM TARTOZIK ide:**
- A munkák listájának szűrése státusz szerint (Aktív/Lezárt szekciók) → **Story 2.5**
- MunkaListaSor teljes implementáció a listában → **Story 2.5**
- Kapacitásból való kivétel logika → **Story 3.x** (a státusz `felfüggesztett`/`lemondott`/`lezárt` lesz, a kapacitásszámítás már ezeket kizárja majd Story 3.x-ben)

### Meglévő kódalap — amit HASZNÁLNI KELL (ne hozz létre újat!)

**Státusz konstansok (`models/work_order.py` — MÁR LÉTEZIK):**
```python
WORK_STATUS_AKTIV = "aktív"
WORK_STATUS_FELFUGGESZTETT = "felfüggesztett"
WORK_STATUS_LEZART = "lezárt"
WORK_STATUS_LEMONDOTT = "lemondott"
```
Ezeket IMPORTÁLD és HASZNÁLD — ne hardcode-old a string értékeket a service-ben.

**`WorkOrder.closed_at` mező (MÁR LÉTEZIK):**
```python
closed_at = Column(DateTime, nullable=True)  # lezárásnál beállítandó
```

**`work_order_service.py` JELENLEGI ÁLLAPOT (Story 2.3 után):**
- `create_work_order()`, `get_work_orders_by_client()`, `get_work_order_by_id()`, `advance_phase()`, `revert_phase()` — mind implementálva
- Ezekhez kell HOZZÁADNI a státuszváltó metódusokat

**`work_order_detail_page.py` JELENLEGI ÁLLAPOT (Story 2.3 után):**
- `render_work_order_detail(on_work_updated=None) -> dict` implementálva
- `show_work_order(work_order_id)` — a részlet panel feltöltése
- A Fázist lép / Visszalép gombok már megvannak
- Ehhez kell HOZZÁADNI a Felfüggeszt/Lezár/Lemondott gombokat és a megerősítő modálokat

**Service metódus minta (`close_work_order`):**
```python
from datetime import datetime, timezone
from models.work_order import WorkOrder, WORK_STATUS_AKTIV, WORK_STATUS_FELFUGGESZTETT, WORK_STATUS_LEZART

def close_work_order(work_order_id: int) -> tuple[bool, str | None]:
    try:
        with get_session() as session:
            wo = session.get(WorkOrder, work_order_id)
            if wo is None:
                return False, "A munka nem található"
            if wo.status not in (WORK_STATUS_AKTIV, WORK_STATUS_FELFUGGESZTETT):
                return False, "A munka nem aktív vagy felfüggesztett"
            wo.status = WORK_STATUS_LEZART
            wo.closed_at = datetime.now(timezone.utc)
            return True, None
    except Exception as e:
        return False, str(e)
```

**NiceGUI megerősítő modál minta:**
```python
with ui.dialog() as confirm_dialog, ui.card().style('min-width: 320px;'):
    ui.label('Biztosan le szeretnéd zárni ezt a munkát?').style(
        'font-size: 14px; color: #2C2420; margin-bottom: 16px;'
    )
    with ui.row().style('justify-content: flex-end; gap: 8px;'):
        ui.button('Mégsem', on_click=confirm_dialog.close).props('flat no-caps')
        ui.button('Lezárás', on_click=lambda: _do_close()).classes('asz-btn-primary').props('unelevated no-caps')
```
- Max. 1 modál egyszerre — a `ui.dialog()` NiceGUI-ban kezeli ezt
- Az `ui.dialog()` Escape-re automatikusan bezárul

### Gomb megjelenítési logika

A `work_order_detail_page.py` `_render_buttons(wo, ...)` szekciójában a gombok láthatóságát a státusz vezérli:

| Státusz | Megjelenő gombok |
|---|---|
| `aktív` | Visszalép, Fázist lép, Felfüggeszt, Lezár, Lemondott |
| `felfüggesztett` | Aktivál, Lezár, Lemondott (Visszalép/Fázist lép nem jelenik meg) |
| `lezárt` | Nincs gomb (csak olvasható nézet) |
| `lemondott` | Nincs gomb (csak olvasható nézet) |

### MunkaListaSor inactive stílus — előkészítés Story 2.5-höz

A `main.py` `_inject_global_styles()` bővítése:
```css
/* ── MunkaListaSor inactive állapot (felfüggesztett, lemondott) ── */
.asz-list-row-inactive {
  color: #A89E95 !important;
  opacity: 0.75;
}
.asz-list-row-inactive .asz-phase-badge {
  background: #F0F0F0 !important;
  color: #A89E95 !important;
}

/* ── Státusz-dot ── */
.asz-status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  display: inline-block;
  flex-shrink: 0;
}
.asz-status-dot-active   { background-color: #5A8A5A; }
.asz-status-dot-warning  { background-color: #C4873A; }
.asz-status-dot-danger   { background-color: #B84040; }
.asz-status-dot-inactive { background-color: #A89E95; }
```

### Architekturális szabályok — KÖTELEZŐ betartani

1. **Service visszatérési minta:** Minden mutáló metódus `(bool, str | None)` tuple — nincs kivétel
2. **Réteghatárok:** `pages/` CSAK `services/`-t hív, modelleket NEM importál közvetlenül
3. **Státusz konstansok:** MINDIG `WORK_STATUS_*` konstansokat importálj `models.work_order`-ből — ne hardcode-olj string-eket
4. **Session kezelés:** `with get_session() as session:` — a session auto-commit a context manager kilépésekor
5. **`closed_at`:** CSAK `close_work_order`-ben állítódik be — `suspend` és `cancel` NEM állít `closed_at`-et

### UX követelmények — KÖTELEZŐ betartani

**Megerősítő modálok:**
- Max. 1 modál egyszerre — NEM nyílik modálból modál
- Escape bezárja → NEM változik státusz
- "Mégsem": secondary stílus (`.props('flat no-caps')`)
- Megerősítő gomb (`Lezárás` / `Lemondott`): `asz-btn-primary` stílus
- Szöveg: konkrét, rövid — max. 2 sor

**Felfüggesztés visszajelzés:**
- Felfüggesztés NEM igényel megerősítő modált (gyorsabb workflow)
- Sikeres után: `ui.notify('Munka felfüggesztve', type='info')` toast

**Lezárás visszajelzés:**
- Megerősítés után: `ui.notify('Munka lezárva', type='positive')` toast
- A munkát ezután a "Lezárt munkák" szekción lehet megtalálni

**Lemondás visszajelzés:**
- Megerősítés után: `ui.notify('Munka lemondottnak jelölve', type='warning')` toast

**inactive állapot (felfüggesztett a listán):**
- Szürkített szöveg: `#A89E95`
- Szürke státusz-dot a sor bal szélén
- "Felfüggesztve" FázisBadge (szürke tónus, Story 2.3-ban már definiált)
- 0.75 opacity az egész soron

### Previous Story Intelligence (Story 2.3)

**Story 2.3 learningek:**
- `work_order_detail_page.py` `render_work_order_detail()` `{'show_work_order': fn}` dict-et ad vissza — ezt NE módosítsd, csak ADD HOZZÁ a gombokat a meglévő rendereléshez
- `advance_phase()` / `revert_phase()` pattern: service hívás → `(ok, hiba)` → `ui.notify()` → panel újratöltés — UGYANEZT az establish patterntet kövesse a suspend/close/cancel is
- FázisBadge `render_phase_badge()` helper már implementálva — használd a "Felfüggesztve" badge-hez is
- A `on_work_updated()` callback-et minden státuszváltás után hívni kell (a bal lista frissítéséhez)

### Project Structure Notes

```
asztalos_app/
├── main.py                         # _inject_global_styles() bővítése: inactive + státusz-dot CSS
├── services/work_order_service.py  # ← BŐVÍTENDŐ: suspend, close, cancel, reactivate metódusok
├── pages/work_order_detail_page.py # ← BŐVÍTENDŐ: státuszváltó gombok + megerősítő modálok
└── tests/test_work_order_service.py # ← BŐVÍTENDŐ: státuszváltás tesztek
```

**Fájlok amelyeket NE ÉRINTSD:**
- `models/` — nem változik
- `db/database.py` — nem változik
- `pages/client_list_page.py`, `pages/client_detail_page.py` — nem változik
- `pages/work_order_list_page.py` — Story 2.5 hatásköre

### References

- [Source: _bmad-output/planning-artifacts/epics.md — Epic 2, Story 2.4]
- [Source: _bmad-output/planning-artifacts/architecture.md — Service visszatérési minta, Hibakezelési Minta]
- [Source: _bmad-output/planning-artifacts/ux-design-specification.md — Modal ablakok kezelése, MunkaListaSor inactive állapot, Visszajelzési Minták]
- [Source: asztalos_app/models/work_order.py — WORK_STATUS_* konstansok, closed_at mező]
- [Source: asztalos_app/services/work_order_service.py — jelenlegi implementáció (bővítendő)]
- [Source: asztalos_app/pages/work_order_detail_page.py — jelenlegi implementáció (bővítendő)]
- [Source: asztalos_app/main.py — _inject_global_styles(), dialog minta]

## Dev Agent Record

### Agent Model Used

Claude Sonnet 4.6

### Debug Log References

### Completion Notes List

- Story 2.3-ban implementált `render_work_order_detail()` már tartalmazza a státuszváltó gombokat és megerősítő modálokat
- `asz-list-row-inactive` és `asz-status-dot-*` CSS hozzáadva a `main.py` `_inject_global_styles()`-hoz

### File List

- `asztalos_app/services/work_order_service.py` (bővítve: `suspend_work_order`, `close_work_order`, `cancel_work_order`, `reactivate_work_order`)
- `asztalos_app/pages/work_order_detail_page.py` (státuszváltó gombok + megerősítő modálok)
- `asztalos_app/main.py` (`_inject_global_styles()` bővítve: inactive + státusz-dot CSS)
- `asztalos_app/tests/test_work_order_service.py` (6 új teszt: TestStatusChange)
