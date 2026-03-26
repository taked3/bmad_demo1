# Story 1.2: SQLite adatbázisréteg és tesztelési alap inicializálása

Status: done

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

Mint Edit,
Szeretném hogy az alkalmazás helyi SQLite adatbázist inicializáljon indításkor,
Azért hogy az adataim internet-kapcsolat nélkül, biztonságosan tárolódjanak a gépen.

## Acceptance Criteria

1. **Given** az alkalmazás első alkalommal indul **When** a `main.py` lefut **Then** a `db/database.py` létrehozza az SQLite engine-t és a `get_session()` session factory-t
2. **Given** az alkalmazás elindul **When** `init_db()` meghívódik **Then** létrehozza az összes táblát, ha azok még nem léteznek (idempotens: kétszeri futtatás nem okoz hibát)
3. **Given** az alkalmazás elindul **When** az adatbázis inicializálódik **Then** az adatbázis fájl (`asztalos.db`) az `asztalos_app/` mappában jön létre (a `main.py` mellett)
4. **Given** egy service metódus DB-t módosít **When** meghívják **Then** `(bool, str | None)` tuple-t ad vissza — `(True, None)` sikernél, `(False, hibaüzenet)` hibánál
5. **Given** a modellek definiálva **When** időértéket tárolnak **Then** minden időadat `float` típusú, óra egységben (nem perc, nem munkanap)
6. **Given** a `tests/` mappa és a pytest konfiguráció létezik **When** `pytest tests/` parancsot futtatnak (az `asztalos_app/` könyvtárból) **Then** minden teszt zöld — beleértve egy alapvető DB-kapcsolat + tábla-létrehozás tesztet

## Tasks / Subtasks

- [x] `requirements.txt` frissítése pytest-tel (AC: 6)
  - [x] `pytest` bejegyzés hozzáadása az `asztalos_app/requirements.txt`-hez
- [x] `pytest.ini` konfiguráció létrehozása (AC: 6)
  - [x] Új `asztalos_app/pytest.ini` fájl: `testpaths = tests`, `pythonpath = .`
- [x] `db/database.py` implementálása (AC: 1, 3)
  - [x] SQLite engine létrehozása `asztalos.db`-re — az `asztalos_app/` könyvtárban (`os.path.dirname(os.path.dirname(os.path.abspath(__file__)))`)
  - [x] `connect_args={"check_same_thread": False}` beállítása (NiceGUI többszálassághoz)
  - [x] `Base = declarative_base()` definiálása — ez lesz minden modell alapja
  - [x] `SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)`
  - [x] `get_session()` context manager implementálása: `yield session` + `commit()` sikernél, `rollback()` + `raise` hibánál, `close()` a `finally` blokkban
- [x] SQLAlchemy modellek implementálása (AC: 2, 4, 5)
  - [x] `models/client.py` — `Client` modell (részleteket lásd Dev Notes)
  - [x] `models/work_order.py` — `WorkOrder` modell (részleteket lásd Dev Notes)
  - [x] `models/work_phase.py` — `WorkPhase` modell (részleteket lásd Dev Notes)
  - [x] `models/extra_work_item.py` — `ExtraWorkItem` modell (részleteket lásd Dev Notes)
  - [x] Minden modell `Base`-t a `db.database`-ből importálja
- [x] `db/init_db.py` implementálása (AC: 2)
  - [x] Minden modulfájlt importál (hogy regisztrálódjanak a `Base`-be): `models.client`, `models.work_order`, `models.work_phase`, `models.extra_work_item`
  - [x] `init_db()` függvény: `Base.metadata.create_all(bind=engine)` hívás
- [x] `main.py` frissítése — `init_db()` integrálása (AC: 1, 2)
  - [x] `from db.init_db import init_db` import hozzáadása
  - [x] `init_db()` hívás a `main()` függvény legelején, az `ui.run()` előtt
- [x] Tesztelési alap kialakítása (AC: 6)
  - [x] Új `tests/test_db_connection.py` fájl — in-memory SQLite engine segítségével tesztel (izolált, nem ír fájlt)
  - [x] `test_all_tables_created()` teszt: ellenőrzi, hogy `client`, `work_order`, `work_phase`, `extra_work_item` táblák mind létrejönnek
  - [x] `test_get_session_basic_crud()` teszt: `get_session()` context managerrel Client rekord mentése és visszaolvasása
  - [x] Meglévő stub tesztfájlok (`test_capacity_service.py`, `test_work_order_service.py`, `test_date_utils.py`) frissítése: érvényes Python szintaxisú, futtatható, `pass` tartalmú placeholder tesztek (hogy `pytest` ne büntesse őket)
  - [x] `pytest tests/` futtatása az `asztalos_app/` könyvtárból — minden teszt zöld

### Review Findings

- [x] [Review][Defer] SQLite PRAGMA `foreign_keys` nincs engedélyezve — deferred, service réteg (Story 2.x) kezeli az integritást; engine-szintű PRAGMA jövőbeli housekeeping [database.py]
- [x] [Review][Defer] `declarative_base()` SQLAlchemy legacy API — deferred, jelenleg működik warning nélkül; `DeclarativeBase` osztályra migrálás jövőbeli karbantartási feladat [database.py]

## Dev Notes

### Hatókör — mit tartalmaz ez a story (és mit NEM)

**Ez a story KIZÁRÓLAG** a következőkre terjed ki:
- `db/database.py`: SQLite engine + `Base` + `SessionLocal` + `get_session()` context manager
- `db/init_db.py`: `init_db()` függvény tábla-létrehozáshoz
- Mind a 4 SQLAlchemy modell teljes schema-definíciója (Client, WorkOrder, WorkPhase, ExtraWorkItem)
- `main.py` minimális frissítése: `init_db()` hívás hozzáadása
- `requirements.txt`: pytest hozzáadása
- `pytest.ini`: pytest konfiguráció
- Alapvető DB-kapcsolat + tábla-létrehozás tesztek

**NEM TARTOZIK ide** (következő story-k hatásköre):
- Service implementációk (client_service, work_order_service stb.) → Story 2.x–4.x
- UI oldalak → Story 1.3+
- Kapacitás-számítási logika → Story 3.x
- date_utils.py implementáció → Story 3.1
- A DAILY_HOURS konstans ütközés capacity_service.py és date_utils.py között → Story 3.1 rendezi

### `db/database.py` — Kötelező implementációs minta

```python
import os
from contextlib import contextmanager
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Az adatbázis fájl az asztalos_app/ könyvtárban legyen (main.py mellett)
# database.py helye: asztalos_app/db/database.py → dirname(dirname(.)) = asztalos_app/
_APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(_APP_DIR, "asztalos.db")
DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # KÖTELEZŐ: NiceGUI többszálassághoz
    echo=False,  # True → SQL debug naplózás (fejlesztéshez)
)

Base = declarative_base()
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


@contextmanager
def get_session():
    """SQLAlchemy session context manager — commit/rollback/close automatikusan."""
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
```

> **Fontos:** `check_same_thread=False` KÖTELEZŐ — a NiceGUI event loop és a server thread
> különböző szálakon futhat. E nélkül `ProgrammingError: SQLite objects created in a thread
> can only be used in that same thread` hiba jelenik meg.

### `db/init_db.py` — Kötelező implementációs minta

```python
from db.database import engine, Base

# Minden modult importálni KELL, hogy a Base.metadata-ba regisztrálódjanak
# Az import sorrendnek nincs jelentősége, de mind a 4 szükséges
import models.client       # noqa: F401
import models.work_order   # noqa: F401
import models.work_phase   # noqa: F401
import models.extra_work_item  # noqa: F401


def init_db():
    """Létehoz minden táblát, ha még nem léteznek. Idempotens: többszöri hívás biztonságos."""
    Base.metadata.create_all(bind=engine)
```

> **Csapda:** Ha a modellek importját kihagyod, a `Base.metadata` nem tudja, milyen
> táblák kellenek, és `create_all()` üres hívás lesz (nem jelez hibát, de nem hoz létre
> táblát sem). Ez a leggyakoribb hiba ebben a mintában!

### `main.py` frissítése — Minimális módosítás

A jelenlegi `main.py` tartalmát nem kell megváltoztatni, csak **két sort** kell hozzáadni:

```python
from nicegui import ui
from db.init_db import init_db   # ← ÚJ


def main():
    """Asztalos Munkanyilvántartó alkalmazás belépési pontja."""
    init_db()  # ← ÚJ: táblák létrehozása indításkor
    # TODO (Story 1.3): Alapelrendezés és navigáció hozzáadása
    ui.label('Asztalos Munkanyilvántartó — alkalmazás indul...')
    ui.run(host='localhost', port=8080, title='Asztalos Munkanyilvántartó', show=True)


if __name__ in {'__main__', '__mp_main__'}:
    main()
```

### SQLAlchemy modell sémák (teljes specifikáció)

Az összes modell `Base`-t a `db.database`-ből importálja:
`from db.database import Base`

#### `models/client.py` — Client modell

| Oszlop | Típus | Constraint |
|---|---|---|
| `id` | Integer | PK, autoincrement |
| `name` | String(200) | not null |
| `contact_info` | String(500) | nullable |
| `created_at` | DateTime | default=datetime.utcnow |

Kapcsolatok: `work_orders` → `WorkOrder` (back_populates="client")

```python
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from db.database import Base

class Client(Base):
    __tablename__ = "client"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    contact_info = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    work_orders = relationship("WorkOrder", back_populates="client")
```

#### `models/work_order.py` — WorkOrder modell

| Oszlop | Típus | Constraint / Megjegyzés |
|---|---|---|
| `id` | Integer | PK, autoincrement |
| `client_id` | Integer | FK(client.id), not null |
| `description` | String(1000) | not null |
| `status` | String(50) | default="aktív" — értékek: "aktív", "felfüggesztett", "lezárt", "lemondott" |
| `current_phase` | String(50) | default="felmérés" — értékek: "felmérés", "tervezés", "anyagbeszerzés", "gyártás", "kiszállítás" |
| `created_at` | DateTime | default=datetime.utcnow |
| `closed_at` | DateTime | nullable — lezáráskor/lemondáskor kerül bele |
| `quote_material_cost` | Float | nullable — Epic 4, Story 4.2 |
| `quote_labor_cost` | Float | nullable — Epic 4, Story 4.2 |
| `quote_deadline` | String(20) | nullable — ISO 8601 dátum stringként, pl. "2026-04-15" |
| `quote_generated_at` | DateTime | nullable — Epic 4, Story 4.2 |

Kapcsolatok:
- `client` → `Client` (back_populates="work_orders")
- `phases` → `WorkPhase` (back_populates="work_order", cascade="all, delete-orphan")
- `extra_items` → `ExtraWorkItem` (back_populates="work_order", cascade="all, delete-orphan")

**Státusz konstansok** (a modell fájlban definiálandók):
```python
WORK_STATUS_AKTIV = "aktív"
WORK_STATUS_FELFUGGESZTETT = "felfüggesztett"
WORK_STATUS_LEZART = "lezárt"
WORK_STATUS_LEMONDOTT = "lemondott"
```

**Fázis konstansok** (a modell fájlban definiálandók):
```python
PHASE_FELMERES = "felmérés"
PHASE_TERVEZES = "tervezés"
PHASE_ANYAGBESZERZES = "anyagbeszerzés"
PHASE_GYARTAS = "gyártás"
PHASE_KISZALLITAS = "kiszállítás"
PHASE_ORDER = [PHASE_FELMERES, PHASE_TERVEZES, PHASE_ANYAGBESZERZES, PHASE_GYARTAS, PHASE_KISZALLITAS]
```

#### `models/work_phase.py` — WorkPhase modell

| Oszlop | Típus | Constraint / Megjegyzés |
|---|---|---|
| `id` | Integer | PK, autoincrement |
| `work_order_id` | Integer | FK(work_order.id), not null |
| `phase_name` | String(50) | not null — "felmérés", "tervezés", "anyagbeszerzés", "gyártás", "kiszállítás" |
| `sequence` | Integer | not null, 0–4 — sorrend (felmérés=0, kiszállítás=4) |
| `estimated_hours` | Float | default=0.0 — **ÓRA egységben** |
| `remaining_hours` | Float | default=0.0 — **ÓRA egységben** |
| `actual_hours` | Float | default=0.0 — **ÓRA egységben** |
| `planned_completion_date` | String(20) | nullable — ISO 8601 string, capacity_service számolja |
| `waiting_days` | Integer | default=0 — CSAK anyagbeszerzési fázishoz; átfolyási nap, nem vonja le a kapacitást |
| `is_complete` | Boolean | default=False |

Kapcsolat: `work_order` → `WorkOrder` (back_populates="phases")

> **Kritikus:** `estimated_hours`, `remaining_hours`, `actual_hours` MINDIG `Float` típus,
> MINDIG **óra** egységben tárolt érték. Percre/munkanapra konvertálás tilos a DB-ben.

#### `models/extra_work_item.py` — ExtraWorkItem modell

| Oszlop | Típus | Constraint / Megjegyzés |
|---|---|---|
| `id` | Integer | PK, autoincrement |
| `work_order_id` | Integer | FK(work_order.id), not null |
| `description` | String(500) | not null |
| `hours` | Float | not null — **ÓRA egységben** (pótmunka várható óraigénye) |
| `created_at` | DateTime | default=datetime.utcnow |

Kapcsolat: `work_order` → `WorkOrder` (back_populates="extra_items")

### Tesztelési stratégia — `tests/test_db_connection.py`

A teszteknek **in-memory SQLite engine**-t kell használniuk a fájlrendszer szennyezésének
elkerülése érdekében. A valódi `engine`-t (és `DB_PATH`-t) NEM szabad a tesztekben használni.

```python
# tests/test_db_connection.py
import pytest
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker
from db.database import Base
import models.client
import models.work_order
import models.work_phase
import models.extra_work_item  # noqa: F401 — Base regisztrációhoz szükséges


@pytest.fixture
def in_memory_engine():
    """In-memory SQLite engine — minden tesztnél friss, izolált adatbázis."""
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


def test_all_tables_created(in_memory_engine):
    """Ellenőrzi, hogy mind a 4 tábla létrejön init után."""
    inspector = inspect(in_memory_engine)
    tables = inspector.get_table_names()
    assert "client" in tables
    assert "work_order" in tables
    assert "work_phase" in tables
    assert "extra_work_item" in tables


def test_basic_client_crud(in_memory_engine):
    """get_session()-szerű CRUD teszt: Client mentése és visszaolvasása."""
    SessionTest = sessionmaker(bind=in_memory_engine)
    session = SessionTest()
    try:
        from models.client import Client
        client = Client(name="Tóth János", contact_info="06301234567")
        session.add(client)
        session.commit()
        result = session.query(Client).filter_by(name="Tóth János").first()
        assert result is not None
        assert result.contact_info == "06301234567"
    finally:
        session.close()


def test_time_values_are_float(in_memory_engine):
    """Ellenőrzi, hogy a WorkPhase időmezők float típusként menthetők."""
    from models.work_order import WorkOrder
    from models.work_phase import WorkPhase
    from models.client import Client
    SessionTest = sessionmaker(bind=in_memory_engine)
    session = SessionTest()
    try:
        client = Client(name="Teszt Ügyfél")
        session.add(client)
        session.flush()
        order = WorkOrder(client_id=client.id, description="Teszt munka")
        session.add(order)
        session.flush()
        phase = WorkPhase(
            work_order_id=order.id,
            phase_name="gyártás",
            sequence=3,
            estimated_hours=12.5,
            remaining_hours=12.5,
            actual_hours=0.0,
        )
        session.add(phase)
        session.commit()
        loaded = session.query(WorkPhase).filter_by(work_order_id=order.id).first()
        assert isinstance(loaded.estimated_hours, float)
        assert loaded.estimated_hours == 12.5
    finally:
        session.close()
```

### Meglévő stub tesztfájlok frissítése

A három meglévő stub tesztfájlt (`test_capacity_service.py`, `test_work_order_service.py`,
`test_date_utils.py`) érvényes pytest szintaxisra kell hozni. Minimalista tartalom elegendő:

```python
# tests/test_capacity_service.py  (és a másik kettő hasonlóan)
# TODO: Implementálandó — Story 3.2 (capacity_service implementáció)
import pytest

def test_placeholder():
    """Placeholder — tényleges tesztek Story 3.1/3.2-ben kerülnek ide."""
    pass
```

### `pytest.ini` konfiguráció

Az `asztalos_app/` könyvtárban kell létrehozni:

```ini
[pytest]
testpaths = tests
pythonpath = .
```

> **Fontos:** A `pythonpath = .` gondoskodik arról, hogy `from db.database import ...`
> típusú importok működjenek, amikor `pytest`-et az `asztalos_app/` könyvtárból futtatjuk.
> E nélkül `ModuleNotFoundError: No module named 'db'` hibát kapunk.

### `requirements.txt` frissítése

A meglévő sorokat NEM kell módosítani, csak `pytest` bejegyzést kell hozzáadni:

```
nicegui
sqlalchemy
pyinstaller
pytest
```

### Réteghatárok (TILOS megsérteni — minden story-ban érvényes!)

```
pages/  →  csak services/-t hívhat  →  soha nem érintkezik közvetlenül a DB-vel
services/  →  csak models/-t és db/-t használhatja
utils/  →  független, nincs rétegfüggőség
```

A tesztek közvetlenül a `db/` és `models/` réteghez nyúlhatnak — ez a tesztelési réteg kiváltsága.

### Service visszatérési minta (KÖTELEZŐ minden jövőbeli service metódusnál — AC: 4)

Ez a story ugyan nem implementál service-eket, de az alábbi mintának megfelelően **kell** minden
jövőbeli (Story 2.x–4.x) service metódust megírni:

```python
def create_client(name: str, contact_info: str | None) -> tuple[bool, str | None]:
    try:
        with get_session() as session:
            client = Client(name=name, contact_info=contact_info)
            session.add(client)
        return True, None
    except Exception as e:
        return False, str(e)
```

### Időegység szabály (NFR — MINDEN jövőbeli metódusban)

- Minden időértéket `float` típusú **óra** (hour) egységben kell tárolni, lekérdezni és visszaadni
- `remaining_hours = 2.5` → 2 óra 30 perc munka maradt
- `DAILY_HOURS = 6` → 6 óra munka naponta (hétfő–péntek)
- A konstans jelenleg `capacity_service.py` és `date_utils.py` mindkettőben definiált
  (Story 1.1 review deferred) — Story 3.1 fogja egyetlen helyre (`date_utils.py`) konsolidálni

### Adatbázis fájl elhelyezése

Az `asztalos.db` az `asztalos_app/` könyvtárban jön létre (a `main.py` mellett). Ez az
architektúra döntés alapján helyes: a DB a helyi alkalmazás könyvtárban él (FR29, NFR4).

A `database.py` fájlból a correct relative path:
```python
_APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# database.py: asztalos_app/db/database.py
# dirname(__file__)      → asztalos_app/db/
# dirname(dirname(...))  → asztalos_app/
DB_PATH = os.path.join(_APP_DIR, "asztalos.db")
```

### Ismert problémák (NEM fixálandó ebben a story-ban)

- **Duplikált `DAILY_HOURS` konstans**: `capacity_service.py`-ban és `date_utils.py`-ban is
  megvan. Story 3.1 fogja rendezni. Ebben a story-ban NE változtasd meg ezeket a fájlokat!
- **Nincs Python-verzió runtime ellenőrzés**: Python 3.10+ szükséges a `tuple[bool, str | None]`
  szintaxishoz. Ellenőrizd: `python --version` ≥ 3.10.

### Futtatási parancsok

```bash
# Függőségek telepítése (az asztalos_app/ könyvtárból)
pip install -r requirements.txt

# Tesztek futtatása
cd asztalos_app
pytest tests/

# Alkalmazás indítása (ellenőrzi, hogy init_db() lefut)
python main.py
```

### Project Structure Notes

- Ez a story a `db/` réteg implementációs alapja — minden jövőbeli service erre épít
- A modellek (Client, WorkOrder, WorkPhase, ExtraWorkItem) sémája **VÉGLEGES** — az összes
  jövőbeli story (2.x–4.x) erre a sémára épít; sémamódosítás post-MVP Alembic migrációt igényel
- A `db/` mappán belüli fájlok (database.py, init_db.py) közvetlen függőségei a service rétegnek
- A `tests/__init__.py` már létezik (Story 1.1 hozta létre) — NE töröld

### References

- [Source: _bmad-output/planning-artifacts/epics.md#Story 1.2]
- [Source: _bmad-output/planning-artifacts/architecture.md#Data Architecture]
- [Source: _bmad-output/planning-artifacts/architecture.md#Complete Project Directory Structure]
- [Source: _bmad-output/planning-artifacts/architecture.md#Format Patterns — Service visszatérési érték]
- [Source: _bmad-output/planning-artifacts/architecture.md#Enforcement Guidelines]
- [Source: _bmad-output/planning-artifacts/architecture.md#Architectural Boundaries]
- [Source: _bmad-output/planning-artifacts/prd.md#ARCH2 — SQLAlchemy session-alapú tranzakciókezelés]
- [Source: _bmad-output/planning-artifacts/prd.md#ARCH4 — Service visszatérési érték minta]
- [Source: _bmad-output/planning-artifacts/prd.md#ARCH6 — Időegység: óra (float)]
- [Source: _bmad-output/planning-artifacts/prd.md#ARCH8 — pytest egységtesztek]
- [Source: _bmad-output/planning-artifacts/prd.md#FR29 — SQLite helyi adatbázis]
- [Source: _bmad-output/planning-artifacts/prd.md#NFR4 — Tranzakcióbiztos mentés]
- [Source: _bmad-output/implementation-artifacts/1-1-projekt-alapvaz-es-futtathato-alkalmazas-letrehozasa.md#Completion Notes]
- [Source: _bmad-output/implementation-artifacts/deferred-work.md — pytest és DB konfiguráció Story 1.2 hatásköre]

## Dev Agent Record

### Agent Model Used

claude-sonnet-4-6 (GitHub Copilot) — dev-story workflow

### Debug Log References

- Python 3.14 `datetime.utcnow()` DeprecationWarning: javítva `datetime.now(timezone.utc)` lambda-ra mind a 3 érintett modellben (Client, WorkOrder, ExtraWorkItem)
- pytest nem volt a venv-ben telepítve: `install_python_packages` segítségével telepítve

### Completion Notes List

- `db/database.py` implementálva: SQLite engine (`asztalos.db` az `asztalos_app/` könyvtárban), `Base`, `SessionLocal`, `get_session()` context manager `commit/rollback/close` logikával
- `db/init_db.py` implementálva: `init_db()` idempotens tábla-létrehozással, mind a 4 modell importálva a `Base.metadata` regisztrációhoz
- `models/client.py`: `Client` modell (id, name, contact_info, created_at, work_orders relationship)
- `models/work_order.py`: `WorkOrder` modell státusz/fázis konstansokkal, összes jövőbeli mezővel (quote_*, closed_at)
- `models/work_phase.py`: `WorkPhase` modell — időmezők `Float` (óra), `waiting_days` anyagbeszerzési fázishoz
- `models/extra_work_item.py`: `ExtraWorkItem` modell — `hours` Float (óra)
- `main.py` frissítve: `init_db()` hívás a `main()` legelején
- `requirements.txt` frissítve: `pytest` hozzáadva
- `pytest.ini` létrehozva: `testpaths = tests`, `pythonpath = .`
- `tests/test_db_connection.py`: 5 új teszt (tábla-létrehozás, CRUD, float típus, kapcsolatok, idempotencia)
- 3 stub tesztfájl érvényes pytest szintaxisra hozva
- **8/8 teszt zöld, 0 warning** — `pytest-9.0.2`, `Python 3.14.0`

### File List

- `asztalos_app/requirements.txt` (módosítva — pytest hozzáadva)
- `asztalos_app/pytest.ini` (új)
- `asztalos_app/db/database.py` (implementálva)
- `asztalos_app/db/init_db.py` (implementálva)
- `asztalos_app/models/client.py` (implementálva)
- `asztalos_app/models/work_order.py` (implementálva)
- `asztalos_app/models/work_phase.py` (implementálva)
- `asztalos_app/models/extra_work_item.py` (implementálva)
- `asztalos_app/main.py` (módosítva — init_db() hívás hozzáadva)
- `asztalos_app/tests/test_db_connection.py` (új)
- `asztalos_app/tests/test_capacity_service.py` (frissítve — érvényes szintaxis)
- `asztalos_app/tests/test_work_order_service.py` (frissítve — érvényes szintaxis)
- `asztalos_app/tests/test_date_utils.py` (frissítve — érvényes szintaxis)

### Change Log

- 2026-03-26: Story 1.2 implementálva — SQLite adatbázisréteg és tesztelési alap. `db/database.py`, `db/init_db.py`, 4 SQLAlchemy modell (Client, WorkOrder, WorkPhase, ExtraWorkItem), `pytest.ini`, `tests/test_db_connection.py` elkészítve. 8/8 teszt zöld.
