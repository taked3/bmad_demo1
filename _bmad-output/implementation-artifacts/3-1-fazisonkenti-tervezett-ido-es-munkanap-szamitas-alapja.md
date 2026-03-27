# Story 3.1: Fázisonkénti tervezett idő és munkanap-számítás alapja

Status: done


## Story

Mint Edit,
Szeretném munka létrehozásakor minden fázishoz tervezett időt megadni,
Azért hogy a rendszer már az első pillanattól reális kapacitásképet tudjon számítani.

## Acceptance Criteria

1. **Given** új munkát hozok létre **When** a létrehozó modálban vagyok **Then** minden fázishoz (felmérés, tervezés, anyagbeszerzés, gyártás, kiszállítás) megadhatok tervezett időt órában (float)
2. **Given** a fázis idő mezők megjelennek **When** üresen hagyom vagy 0-t írok **Then** a munka elmenthető — a mezők opcionálisak
3. **Given** a `WorkPhase` modell már létezik **When** ellenőrzöm a mezőket **Then** tartalmazza: `id`, `work_order_id`, `phase_name`, `estimated_hours`, `remaining_hours`, `actual_hours`, `waiting_days` mezőket (ezek már mind definiálva vannak)
4. **Given** a `date_utils.py` implementálva van **When** `get_next_workday(date)` hívom **Then** a következő munkanapot adja vissza (hétfő–péntek); hétvégét kihagyja
5. **Given** a `date_utils.py` implementálva van **When** `calculate_end_date(start_date, hours)` hívom **Then** a befejezési dátumot adja vissza, napi 6 munkaórával számolva, hétvégéket kihagyva
6. **Given** a `tests/test_date_utils.py` lefuttatva **When** az összes tesztet ellenőrzöm **Then** lefedi: hétvége kihagyás, hétfő-indulás, több hetes span, 0 óra, törtrész óra eseteit

## Tasks / Subtasks

- [x] Task 1: `utils/date_utils.py` — teljes implementáció (AC: 4, 5)
  - [x] `DAILY_HOURS = 6` konstans megtartása (már definiálva van)
  - [x] `get_next_workday(d: date) -> date` — ha `d` hétvégére esik, a következő hétfőt adja vissza; egyébként `d`-t
  - [x] `calculate_end_date(start_date: date, hours: float) -> date` — adott kezdő dátumtól `hours` munkaórát elosztva napi 6 órával, a befejezési dátumot adja vissza (hétfő–péntek munkanapok, hétvégék kihagyva)
  - [x] `calculate_working_days(hours: float) -> int` — munkaórák → szükséges munkanapok száma (ceil(hours / DAILY_HOURS)); a meglévő stub felülírása
  - [x] Edge case-ek: 0 óra → start_date; negatív óra → start_date; törtrész óra (pl. 3.5) → helyes kerekítés felfelé napra
- [x] Task 2: `tests/test_date_utils.py` — teljes tesztlefedettség (AC: 6)
  - [x] Meglévő placeholder teszt lecserélése valós tesztekre
  - [x] `test_get_next_workday_weekday` — hétfő → hétfő, péntek → péntek
  - [x] `test_get_next_workday_saturday` — szombat → hétfő
  - [x] `test_get_next_workday_sunday` — vasárnap → hétfő
  - [x] `test_calculate_end_date_single_day` — 6 óra → start_date (1 nap, start_date-en belül)
  - [x] `test_calculate_end_date_multiple_days` — 12 óra → start_date + 1 munkanap
  - [x] `test_calculate_end_date_across_weekend` — péntek start + 12 óra → hétfő (+1 munkanap, hétvégét kihagyva)
  - [x] `test_calculate_end_date_multi_week` — 60 óra → 10 munkanap (2 teljes hét)
  - [x] `test_calculate_end_date_zero_hours` — 0 óra → start_date
  - [x] `test_calculate_end_date_fractional_hours` — 7 óra → start_date + 1 munkanap (felfelé kerekített)
  - [x] `test_calculate_working_days_basic` — 6 → 1, 12 → 2, 18 → 3
  - [x] `test_calculate_working_days_fractional` — 7 → 2 (ceil)
  - [x] `test_calculate_working_days_zero` — 0 → 0
- [x] Task 3: `main.py` — Új munka modál bővítése fázisonkénti idő mezőkkel (AC: 1, 2)
  - [x] A `_new_work_header_dialog` bővítése: 5 db `ui.number()` mező minden fázishoz (felmérés, tervezés, anyagbeszerzés, gyártás, kiszállítás)
  - [x] Mezők: `label` = fázis neve, `min=0`, `step=0.5`, `value=0`, `format='%.1f'`; `props('outlined dense')`
  - [x] Opcionálisak: 0-val vagy üresen is menthető
  - [x] A mentés során a fázis órákat átadni a `create_work_order()` metódusnak
- [x] Task 4: `services/work_order_service.py` — `create_work_order()` bővítése tervezett idő paraméterrel (AC: 1, 2, 3)
  - [x] `create_work_order(client_id, description, phase_hours: dict[str, float] | None = None)` — opcionális dict, kulcsok: fázis nevek, értékek: tervezett órák
  - [x] Ha `phase_hours` adott: az adott fázis `estimated_hours` és `remaining_hours` értékeit beállítja a dict alapján
  - [x] Ha `phase_hours` nincs megadva vagy üres: a jelenlegi viselkedés (0.0 default-ok) — visszafelé kompatibilis
  - [x] **FONTOS:** `remaining_hours = estimated_hours` kezdetben (a becslés = hátralévő indulásnál)

## Dev Notes

### Hatókör — mit tartalmaz ez a story (és mit NEM)

**Ez a story KIZÁRÓLAG:**
- `utils/date_utils.py`: `get_next_workday()`, `calculate_end_date()`, `calculate_working_days()` implementáció (a meglévő stub felülírva)
- `tests/test_date_utils.py`: teljes tesztlefedettség (meglévő placeholder lecserélése)
- `main.py`: Új munka modál bővítése fázisonkénti tervezett idő mezőkkel
- `services/work_order_service.py`: `create_work_order()` opcionális `phase_hours` paraméter bővítés

**NEM TARTOZIK ide:**
- Kapacitáskalkulátor service → **Story 3.2**
- Időnaplózás UI (IdőNaplóPanel) → **Story 3.3**
- Dominófrissítés → **Story 3.4**
- Anyagbeszerzési várakozási idő UI → **Story 3.5**
- Dashboard KapacitásBanner → **Story 3.6**

### Meglévő kódalap — amit HASZNÁLNI KELL (ne hozz létre újat!)

**`utils/date_utils.py` jelenlegi stub:**
```python
# STUB — Story 3.1 implementálja
DAILY_HOURS = 6

def calculate_working_days(hours: float) -> float:
    """Munkaórák átváltása munkanapokba."""
    raise NotImplementedError
```
Ez LECSERÉLENDŐ a teljes implementációra. A `DAILY_HOURS = 6` konstanst megtartani!

**`tests/test_date_utils.py` jelenlegi stub:**
```python
import pytest

def test_placeholder():
    """Placeholder — tényleges tesztek Story 3.1-ben kerülnek ide."""
    pass
```
Ez LECSERÉLENDŐ valódi tesztekre.

**`services/work_order_service.py` — `create_work_order()` jelenlegi állapota:**
```python
def create_work_order(client_id: int, description: str) -> tuple[bool, str | None]:
    # ...
    for seq, phase_name in enumerate(PHASE_ORDER):
        phase = WorkPhase(
            work_order_id=wo.id,
            phase_name=phase_name,
            sequence=seq,
            estimated_hours=0.0,
            remaining_hours=0.0,
            actual_hours=0.0,
            waiting_days=0,
            is_complete=False,
        )
        session.add(phase)
```
Bővítendő az opcionális `phase_hours` dict paraméterrel; a meglévő default viselkedés (0.0) megmarad ha nincs megadva.

**`main.py` — `_new_work_header_dialog` releváns része:**
A fejléc "+ Új munka" modálban az ügyfélválasztó és leírás mező után kell 5 db `ui.number()` mezőt hozzáadni.
A `_hw_save()` mentés függvényben a `phase_hours` dict-et összeállítani és átadni a `create_work_order()`-nek.

A `client_detail_page.py`-ban is van egy "+ Új munka" gomb (azon az oldalon ügyfél kontextusban) — **ott is ugyanez a bővítés szükséges** a konzisztencia érdekében.

**`models/work_phase.py` — WorkPhase modell (nem változik!):**
```python
class WorkPhase(Base):
    __tablename__ = "work_phase"
    id = Column(Integer, primary_key=True, autoincrement=True)
    work_order_id = Column(Integer, ForeignKey("work_order.id"), nullable=False)
    phase_name = Column(String(50), nullable=False)
    sequence = Column(Integer, nullable=False)
    estimated_hours = Column(Float, default=0.0)
    remaining_hours = Column(Float, default=0.0)
    actual_hours = Column(Float, default=0.0)
    planned_completion_date = Column(String(20), nullable=True)
    waiting_days = Column(Integer, default=0)
    is_complete = Column(Boolean, default=False)
```
A modell már tartalmazza az összes szükséges mezőt — NEM KELL módosítani.

### Implementációs minták és konvenciók

**`date_utils.py` implementáció — ajánlott:**
```python
from datetime import date, timedelta
from math import ceil

DAILY_HOURS = 6

def get_next_workday(d: date) -> date:
    while d.weekday() >= 5:  # 5=szombat, 6=vasárnap
        d += timedelta(days=1)
    return d

def calculate_end_date(start_date: date, hours: float) -> date:
    if hours <= 0:
        return start_date
    days_needed = ceil(hours / DAILY_HOURS)
    current = get_next_workday(start_date)
    days_counted = 1  # start_date is egy munkanap
    while days_counted < days_needed:
        current += timedelta(days=1)
        current = get_next_workday(current)
        days_counted += 1
    return current

def calculate_working_days(hours: float) -> int:
    if hours <= 0:
        return 0
    return ceil(hours / DAILY_HOURS)
```

**Service visszatérési minta:** `(bool, str | None)` — konzisztens a teljes projektben.

**Teszt fixture minta (más tesztfájlokból):**
```python
import pytest
from datetime import date

def test_calculate_working_days_basic():
    from utils.date_utils import calculate_working_days
    assert calculate_working_days(6) == 1
    assert calculate_working_days(12) == 2
```

### Project Structure Notes

- `utils/date_utils.py` — meglévő stub, felülírandó
- `tests/test_date_utils.py` — meglévő placeholder, felülírandó
- `services/work_order_service.py` — nem fájl felülírás, hanem `create_work_order()` signature bővítés
- `main.py` — modál bővítés, nem újraírás
- `models/work_phase.py` — NEM változik

### References

- [Source: _bmad-output/planning-artifacts/epics.md — Story 3.1 acceptance criteria]
- [Source: _bmad-output/planning-artifacts/architecture.md — ARCH3: capacity_service egyetlen fájl; ARCH6: óra egység; ARCH8: pytest tesztek]
- [Source: _bmad-output/planning-artifacts/ux-design-specification.md — UX-DR5: IdőNaplóPanel, UX-DR11: Modal kezelés]
- [Source: asztalos_app/utils/date_utils.py — meglévő stub kód]
- [Source: asztalos_app/models/work_phase.py — WorkPhase modell definíció]
- [Source: asztalos_app/services/work_order_service.py — create_work_order() jelenlegi implementáció]

### Korábbi story tanulságok (Epic 2)

- **Eager loading kötelező:** minden service metódus, ami ORM objektumot ad vissza zárt session után, eager loading-gal legyen (`joinedload`) — Story 2.5 code review tanulság
- **`(bool, str | None)` return minta:** minden mutáló service metódus ezt a mintát kövesse
- **Tesztek `in-memory SQLite`-tal:** a tesztekhez `test_session` fixture, amely in-memory SQLite-ot hoz létre; `mock_session` patch-eli a `get_session()`-t
- **CSS osztályok újrahasználata:** ne duplikáld az `asz-btn-primary`, `asz-empty` stb. osztályokat — használd a `main.py`-ban injektáltakat
- **NiceGUI modál minta:** dialog létrehozás egyszer, `open()`/`close()` hívásokkal — lásd Story 2.5 `_new_work_header_dialog` implementációja

## Dev Agent Record

### Agent Model Used

Claude Sonnet 4.5

### Debug Log References

### Completion Notes List

- `utils/date_utils.py` — stub lecserélve: `get_next_workday()`, `calculate_end_date()`, `calculate_working_days()`, `add_working_days()` implementálva
- `tests/test_date_utils.py` — 29 teszt (4 osztály), mind zöld; köztük hétvége-átugrás, multi-hetes span, törtrészes kerekítés
- `services/work_order_service.py` — `create_work_order()` opcionális `phase_hours: dict[str, float] | None` paraméterrel bővítve; visszafelé kompatibilis; `remaining_hours = estimated_hours` indulásnál
- `main.py` — `_new_work_header_dialog` `ui.grid` 2 oszlopos elrendezésben 5 fázisonkénti `ui.number()` mezővel bővítve
- `pages/client_detail_page.py` — `_open_new_work_dialog()` ugyanígy bővítve konzisztencia érdekében
- 75/75 teszt átment, nincsenek regressziók

### File List

- asztalos_app/utils/date_utils.py
- asztalos_app/tests/test_date_utils.py
- asztalos_app/services/work_order_service.py
- asztalos_app/main.py
- asztalos_app/pages/client_detail_page.py
