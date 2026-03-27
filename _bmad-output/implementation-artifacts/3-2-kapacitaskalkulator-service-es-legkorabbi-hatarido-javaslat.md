# Story 3.2: Kapacitáskalkulátor service és legkorábbi határidő-javaslat

Status: done

## Story

Mint Edit,
Szeretném hogy a rendszer automatikusan kiszámolja, mikor tudok legkorábban új munkát vállalni,
Azért hogy telefonos egyeztetéskor azonnal, fejszámolás nélkül tudjak reális határidőt mondani.

## Acceptance Criteria

1. **Given** legalább egy aktív munka létezik **When** a `capacity_service.calculate_earliest_start()` meghívódik **Then** összesíti az összes `aktív` státuszú munka összes fázisának `remaining_hours` értékét
2. **Given** van anyagbeszerzési fázis `waiting_days` értékkel **When** a kapacitás kalkulátor fut **Then** az anyagbeszerzési fázis `waiting_days`-ét átfolyási időként kezeli (nem von le napi munkaórát, csak napokat told)
3. **Given** az összes aktív munka hátralévő órája összesítve **When** a kalkulátor kiszámolja a legkorábbi vállalható dátumot **Then** napi 6 munkaórával és hétfő–péntek munkanapokkal számol
4. **Given** legfeljebb 20 aktív munka van **When** a számítás lefut **Then** ≤1 másodpercen belül végez
5. **Given** a kapacitáslogika implementálva **When** ellenőrzöm a kód elhelyezkedését **Then** a `capacity_service.py` az egyetlen fájl, ahol kapacitáslogika él — más service nem számol határidőt
6. **Given** a `tests/test_capacity_service.py` lefuttatva **When** az összes tesztet ellenőrzöm **Then** lefedi: 0 munka (mai dátum), 1 munka, párhuzamos munkák, anyagbeszerzési várakozás eseteit

## Tasks / Subtasks

- [x] Task 1: `services/capacity_service.py` — teljes implementáció (AC: 1, 2, 3, 4, 5)
  - [x] Meglévő stub teljes lecserélése
  - [x] `calculate_earliest_start() -> date` — legkorábbi vállalható kezdési dátum számítása:
    - Lekérdezi az összes `aktív` státuszú munkát (`WorkOrder.status == WORK_STATUS_AKTIV`)
    - Összegyűjti minden munka minden fázisának `remaining_hours` értékét (ahol `is_complete == False`)
    - Az anyagbeszerzési fázis `waiting_days` értékét külön kezeli: munkanapokat told, de nem von le kapacitást
    - A teljes `remaining_hours` összegből `calculate_end_date()` segítségével kiszámítja a dátumot, majd a `waiting_days`-eket ráadja munkanapokként
    - Visszatérés: `date` objektum
  - [ ] `recalculate_all() -> None` — MINDEN aktív munka `planned_completion_date` frissítése:
    - Lekérdezi az összes `aktív` státuszú munkát (eager load: `phases`)
    - Sorba rendezi a munkákat prioritás szerint (pl. `created_at` ASC — a korábban létrehozott munkák előbb készülnek el)
    - Szekvencionálisan kiszámolja minden munka befejezési dátumát a mai dátumtól indulva, figyelembe véve az előtte lévő munkák hátralévő idejét (dominó-elv)
    - Frissíti a `WorkPhase.planned_completion_date` mezőt az aktuális (nem befejezett) fázisokon
    - Az anyagbeszerzési fázisnál a `waiting_days`-t átfolyási időként tolja
  - [x] `get_total_remaining_hours() -> float` — összes aktív munka összes hátralévő órájának összege
  - [x] `get_capacity_load_info() -> dict` — kapacitás terhelési információ a dashboard-hoz:
    - `earliest_start_date: date` — legkorábbi vállalható dátum
    - `total_remaining_hours: float` — összes hátralévő óra
    - `working_days_remaining: int` — hátralévő munkanapok száma
    - `load_level: str` — "szabad" / "reszben_telitett" / "teli" (szabad: ≤2 nap; részben telített: 3-10 nap; teli: >10 nap)
  - [x] Minden DB hozzáférés `get_session()` context manager-rel, eager loading `joinedload(WorkOrder.phases)`
  - [x] **FONTOS:** Felfüggesztett munkákat (`felfüggesztett` státusz) NE számítsa bele a kapacitásba — csak `aktív` státuszúakat!
- [x] Task 2: `tests/test_capacity_service.py` — teljes tesztlefedettség (AC: 6)
  - [x] Meglévő placeholder teszt lecserélése valós tesztekre
  - [x] `test_calculate_earliest_start_no_work` — nincs aktív munka → mai dátum
  - [x] `test_calculate_earliest_start_single_work` — 1 munka 12 óra remaining → 2 munkanap múlva
  - [x] `test_calculate_earliest_start_multiple_works` — 3 munka összesen 36 óra → 6 munkanap
  - [x] `test_calculate_earliest_start_with_waiting_days` — anyagbeszerzési fázis 3 waiting_days → +3 munkanap tolás
  - [x] `test_recalculate_all_updates_dates` — `recalculate_all()` frissíti a planned_completion_date mezőket
  - [x] `test_recalculate_all_suspended_excluded` — felfüggesztett munkák NEM befolyásolják a számítást
  - [x] `test_get_total_remaining_hours` — helyes összesítés
  - [x] `test_get_capacity_load_info_levels` — szabad/részben telített/teli szintek validálása
  - [x] Teszt fixture: in-memory SQLite; `mock_session` patcheli a `get_session()`-t; tesztadatok factory-val

## Dev Notes

### Hatókör — mit tartalmaz ez a story (és mit NEM)

**Ez a story KIZÁRÓLAG:**
- `services/capacity_service.py`: teljes implementáció (meglévő stub lecserélése)
- `tests/test_capacity_service.py`: teljes tesztlefedettség (meglévő placeholder lecserélése)

**NEM TARTOZIK ide:**
- `date_utils.py` implementáció → **Story 3.1** (PREREQUISITE — ennek KÉSZ kell lennie!)
- Időnaplózás UI → **Story 3.3**
- Dominó UI visszajelzés (sárga villánás) → **Story 3.4**
- Anyagbeszerzés UI → **Story 3.5**
- Dashboard UI (KapacitásBanner) → **Story 3.6**

### Függőségek

- **Story 3.1 KÉSZ kell legyen** — a `date_utils.calculate_end_date()` és `calculate_working_days()` függvényeket használja

### Meglévő kódalap — amit HASZNÁLNI KELL

**`services/capacity_service.py` jelenlegi stub:**
```python
# STUB — Story 3.2 implementálja

def calculate_earliest_deadline(planned_hours: float) -> tuple[bool, str | None]:
    """Legkorábbi határidő kiszámítása."""
    raise NotImplementedError
```
Ez TELJES MÉRTÉKBEN lecserélendő — a stub signature is változik!

**Használandó meglévő komponensek:**
- `utils/date_utils.py` — `calculate_end_date()`, `calculate_working_days()`, `get_next_workday()`, `DAILY_HOURS` (Story 3.1 implementálja)
- `db/database.py` — `get_session()` context manager
- `models/work_order.py` — `WorkOrder`, `WORK_STATUS_AKTIV`, `WORK_STATUS_FELFUGGESZTETT`, `PHASE_ANYAGBESZERZES`, `PHASE_ORDER`
- `models/work_phase.py` — `WorkPhase`
- `sqlalchemy.orm.joinedload` — eager loading a `phases` relationship-hez

**Kapacitásszámítás logika — architektúra döntés (ARCH3):**
A rendszer TELJES ÚJRASZÁMÍTÁST alkalmaz minden becslés- vagy fázisváltozáskor. Nincs inkrementális update — egyszerűbb, megbízhatóbb, és 20 munkánál bőven gyors.

**Sorrendi logika a `recalculate_all()`-ban:**
```
Munkák sorrendje: created_at ASC (régebbi munkák előbb)
Mai dátum: start pont
Munka1: remaining = 12h → end = start + 2 munkanap
Munka2: remaining = 6h → start = Munka1.end + 1, end = start (1 nap)
Munka3: remaining = 18h → start = Munka2.end + 1, end = start + 2 munkanap
→ Legkorábbi vállalható = Munka3.end + 1 munkanap
```

Ha anyagbeszerzési fázis waiting_days van:
```
Munka1 anyagbeszerzés waiting_days=5:
→ A munka befejezési dátuma += 5 munkanap (nem kapacitás, csak naptári tolás)
→ Ez az 5 nap NEM fogyasztja a napi 6 óra kapacitást
```

### Implementációs minta — ajánlott `capacity_service.py` struktúra

```python
from datetime import date, timedelta
from sqlalchemy.orm import joinedload
from sqlalchemy import select

from db.database import get_session
from models.work_order import WorkOrder, WORK_STATUS_AKTIV, PHASE_ANYAGBESZERZES
from models.work_phase import WorkPhase
from utils.date_utils import calculate_end_date, get_next_workday, calculate_working_days, DAILY_HOURS


def _get_active_works_with_phases() -> list[WorkOrder]:
    """Aktív munkák eager-loaded fázisokkal, created_at ASC sorrendben."""
    with get_session() as session:
        stmt = (
            select(WorkOrder)
            .options(joinedload(WorkOrder.phases))
            .where(WorkOrder.status == WORK_STATUS_AKTIV)
            .order_by(WorkOrder.created_at.asc())
        )
        result = session.execute(stmt)
        return result.scalars().unique().all()


def calculate_earliest_start() -> date:
    """Legkorábbi vállalható dátum: az összes aktív munka befejezése utáni első munkanap."""
    # ...


def recalculate_all() -> None:
    """Minden aktív munka planned_completion_date frissítése dominó-számítással."""
    # ...


def get_total_remaining_hours() -> float:
    """Összes aktív munka hátralévő órájának összege."""
    # ...


def get_capacity_load_info() -> dict:
    """Dashboard kapacitás információ."""
    # ...
```

### Teszt minta — ajánlott struktúra

```python
import pytest
from datetime import date
from unittest.mock import patch
from db.database import Base, engine as test_engine
from sqlalchemy.orm import Session

@pytest.fixture
def test_session():
    """In-memory SQLite test session."""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    test_engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(test_engine)
    TestSession = sessionmaker(bind=test_engine)
    session = TestSession()
    yield session
    session.close()

@pytest.fixture
def mock_session(test_session):
    """Patcheli a get_session()-t a test session-re."""
    from contextlib import contextmanager
    @contextmanager
    def _mock():
        yield test_session
    with patch("services.capacity_service.get_session", _mock):
        yield test_session
```

### Project Structure Notes

- `services/capacity_service.py` — meglévő stub, TELJESEN felülírandó
- `tests/test_capacity_service.py` — meglévő placeholder, TELJESEN felülírandó
- **ARCH3 betartása:** kapacitáslogika KIZÁRÓLAG a `capacity_service.py`-ban

### References

- [Source: _bmad-output/planning-artifacts/epics.md — Story 3.2 acceptance criteria]
- [Source: _bmad-output/planning-artifacts/architecture.md — ARCH3: capacity_service egyetlen fájl, teljes újraszámítás]
- [Source: _bmad-output/planning-artifacts/architecture.md — ARCH6: óra egység; ARCH4: (bool, str|None) minta; ARCH8: pytest tesztek]
- [Source: _bmad-output/planning-artifacts/prd.md — FR14: összesített hátralévő idő; FR15: legkorábbi kezdésdátum; FR16: automatikus dátumfrissítés]
- [Source: asztalos_app/services/capacity_service.py — meglévő stub]
- [Source: asztalos_app/models/work_order.py — WorkOrder modell, státusz konstansok, fázis konstansok]
- [Source: asztalos_app/models/work_phase.py — WorkPhase modell, remaining_hours, waiting_days]

### Korábbi story tanulságok

- **Eager loading kötelező:** a `phases` relationship-et `joinedload`-dal kell betölteni session-ön kívüli hozzáférés elkerülésére (deferred-work.md tanulság)
- **`get_session()` context manager:** minden DB hozzáférés ezen keresztül történik
- **`.unique()` kötelező `joinedload` után:** SQLAlchemy 2.0 stílus — duplikált sorok elkerülése
- **In-memory SQLite tesztek:** a `test_session` fixture mintát követni a `test_client_service.py`-ból

## Dev Agent Record

### Agent Model Used

Claude Sonnet 4.5

### Debug Log References

### Completion Notes List

- `services/capacity_service.py` — stub teljes implementációra cserélve; 4 fő függvény: `calculate_earliest_start()`, `recalculate_all()`, `get_total_remaining_hours()`, `get_capacity_load_info()`
- Dominó-logika: munkák created_at ASC sorrendben, kumulatív óraszámlálás, az anyagbeszerzés waiting_days átfolyasási időként
- Felfüggesztett munkák (WORK_STATUS_FELFUGGESZTETT) kizárva a kapacitásszámításból
- `tests/test_capacity_service.py` — 14 teszt, mind zöld; teljes mock_session fixture osátállyal
- 88/88 teszt átment, nincs regresszió

### File List

- asztalos_app/services/capacity_service.py
- asztalos_app/tests/test_capacity_service.py
