# Story 1.1: Projekt alapváz és futtatható alkalmazás létrehozása

Status: done

## Story

Mint fejlesztő,
Szeretném a teljes projekt könyvtárstruktúrát és egy futtatható NiceGUI alkalmazást létrehozni,
Azért hogy az alkalmazás inkrementálisan, szilárd alapokon épülhessen fel.

## Acceptance Criteria

1. **Given** a projekt könyvtár létezik **When** `python main.py` parancsot futtatjuk **Then** a NiceGUI elindul a `localhost:8080`-on és a böngésző automatikusan megnyílik.
2. A könyvtárstruktúra létrejön a következő mappákkal: `db/`, `models/`, `services/`, `pages/`, `utils/`, `tests/` — minden könyvtárban `__init__.py` fájllal.
3. A fájlok közül jelen vannak: `main.py`, `requirements.txt`, `README.md`, `.gitignore`.
4. A `requirements.txt` tartalmazza: `nicegui`, `sqlalchemy`, `pyinstaller`.
5. A `main.py` tartalmaz egy `ui.run()` hívást.

## Tasks / Subtasks

- [x] Könyvtárstruktúra létrehozása (AC: 2)
  - [x] `db/`, `models/`, `services/`, `pages/`, `utils/`, `tests/` könyvtárak létrehozása
  - [x] Mindegyikbe `__init__.py` stub fájl elhelyezése
- [x] `requirements.txt` megírása (AC: 3, 4)
  - [x] `nicegui`, `sqlalchemy`, `pyinstaller` bejegyzések hozzáadása
- [x] `main.py` belépési pont megírása (AC: 1, 5)
  - [x] `from nicegui import ui` import
  - [x] `ui.run()` hívás implementálása (`host='localhost'`, `port=8080`)
  - [x] `if __name__ in {'__main__', '__mp_main__'}:` blokk a multiprocessing-safe indításhoz
- [x] `README.md` létrehozása minimális tartalommal (AC: 3)
- [x] `.gitignore` létrehozása Python projekthez (AC: 3)
- [x] Manuális ellenőrzés: `pip install -r requirements.txt` && `python main.py` → böngésző localhost:8080 (AC: 1)

### Review Findings

- [x] [Review][Defer] Hiányzó `asztalos_app/__init__.py` — deferred, a gyökérmappa nem Python package; későbbi story-ban újraértékelhető
- [x] [Review][Defer] Verzió-pinning hiányzik `requirements.txt`-ből — deferred, AC4 nem írja elő; a build stabilizálásnál lesz releváns
- [x] [Review][Patch] Böngésző auto-open nincs explicit engedélyezve — `ui.run()` hívásból hiányzik a `show=True` paraméter [main.py:8] ✔️ javítva
- [x] [Review][Patch] Duplikált `DAILY_HOURS` konstans — `capacity_service.py` és `date_utils.py` is definiálja, szinkronizálási kockázat [capacity_service.py:3, date_utils.py:3] ✔️ javítva
- [x] [Review][Defer] Hiányzó dev-függőségek (pytest) — deferred, Story 1.2 hatásköre
- [x] [Review][Defer] Nincs hibakezelés main.py-ban — deferred, NiceGUI belül kezeli
- [x] [Review][Defer] Nincs logging infrastruktúra — deferred, nem Story 1.1 scope
- [x] [Review][Defer] Nincs DB konfiguráció — deferred, Story 1.2 hatásköre
- [x] [Review][Defer] README hiányos Windows-környezetre — deferred, nem AC
- [x] [Review][Defer] Nincs Python-verzió ellenőrzés futásidőben — deferred, nem AC

## Dev Notes

### Hatókör — mit tartalmaz ez a story (és mit NEM)

**Ez a story KIZÁRÓLAG** a következőkre terjed ki:
- Teljes könyvtárstruktúra létrehozása (plazeholder `__init__.py` stub fájlokkal)
- `main.py` megírása `ui.run()` hívással (minimális, de futtatható)
- `requirements.txt`, `README.md`, `.gitignore` elkészítése

**NEM TARTOZIK ide** (következő story-k hatásköre):
- SQLite DB engine, `get_session()`, `init_db.py` → **Story 1.2**
- SQLAlchemy modellek (`Client`, `WorkOrder`, `WorkPhase`, stb.) → **Story 1.2**
- Service implementációk → **Story 1.2+**
- UI elrendezés, dizájnrendszer, színek, tipográfia → **Story 1.3**
- pytest tesztek → **Story 1.2** (tesztelési alap)

### Kötelező projektstruktúra (az architektúra dokumentum alapján)

Az alkalmazás gyökérmappájában az alábbi struktúra jön létre:

```
asztalos_app/
├── main.py                        # Belépési pont: ui.run()
├── requirements.txt               # nicegui, sqlalchemy, pyinstaller
├── README.md
├── .gitignore
│
├── db/
│   ├── __init__.py
│   ├── database.py                # STUB — Story 1.2 implementálja
│   └── init_db.py                 # STUB — Story 1.2 implementálja
│
├── models/
│   ├── __init__.py
│   ├── client.py                  # STUB — Story 2.1 implementálja
│   ├── work_order.py              # STUB — Story 2.2 implementálja
│   ├── work_phase.py              # STUB — Story 3.1 implementálja
│   └── extra_work_item.py         # STUB — Story 4.1 implementálja
│
├── services/
│   ├── __init__.py
│   ├── client_service.py          # STUB — Story 2.1 implementálja
│   ├── work_order_service.py      # STUB — Story 2.2 implementálja
│   ├── time_service.py            # STUB — Story 3.3 implementálja
│   ├── capacity_service.py        # STUB — Story 3.2 implementálja
│   └── quote_service.py           # STUB — Story 4.2 implementálja
│
├── pages/
│   ├── __init__.py
│   ├── dashboard_page.py          # STUB — Story 3.6 implementálja
│   ├── work_order_list_page.py    # STUB — Story 2.5 implementálja
│   ├── work_order_detail_page.py  # STUB — Story 2.3 implementálja
│   ├── client_list_page.py        # STUB — Story 2.1 implementálja
│   ├── client_detail_page.py      # STUB — Story 2.1 implementálja
│   ├── quote_page.py              # STUB — Story 4.2 implementálja
│   └── history_page.py            # STUB — Story 4.4 implementálja
│
├── utils/
│   ├── __init__.py
│   ├── backup.py                  # STUB — Story 4.5 implementálja
│   └── date_utils.py              # STUB — Story 3.1 implementálja
│
└── tests/
    ├── test_capacity_service.py   # STUB — Story 3.2 implementálja
    ├── test_work_order_service.py # STUB — Story 2.3 implementálja
    └── test_date_utils.py         # STUB — Story 3.1 implementálja
```

> **Fontos:** A `db/`, `models/`, `services/`, `pages/`, `utils/` alkönyvtárakban csak **stub fájlok** szükségesek (üres fájl vagy egy `# TODO` komment). Az `__init__.py`-ok üresek lehetnek. A valódi implementáció a következő story-kban történik.

### `main.py` implementációs minta

```python
from nicegui import ui

# Oldalak importálása (egyelőre üres — Story 1.3+)
# from pages import dashboard_page

def main():
    """Asztalos Munkanyilvántartó alkalmazás belépési pontja."""
    # TODO (Story 1.3): Alapelrendezés és navigáció hozzáadása
    ui.label('Asztalos Munkanyilvántartó — alkalmazás indul...')
    ui.run(host='localhost', port=8080, title='Asztalos Munkanyilvántartó')

if __name__ in {'__main__', '__mp_main__'}:
    main()
```

> **Megjegyzés:** A `if __name__ in {'__main__', '__mp_main__'}:` blokk kötelező NiceGUI böngészős módban, mert a NiceGUI többprocesszes módban indítja magát (`__mp_main__` neve a worker process belépési pontja).

### `requirements.txt` tartalma

```
nicegui
sqlalchemy
pyinstaller
```

Verziópinning nem szükséges az MVP-ben. Ha konfliktusos függőség jelentkezik, akkor adjon hozzá verzió-korlátot.

### Névadási konvenciók (PEP 8 — KÖTELEZŐ!)

| Kategória | Konvenció | Példa |
|---|---|---|
| Fájlok/modulok | `snake_case` | `capacity_service.py` |
| Osztályok | `PascalCase` | `WorkOrder`, `ClientService` |
| Függvények/változók | `snake_case` | `get_remaining_hours()` |
| Konstansok | `UPPER_SNAKE_CASE` | `DAILY_HOURS = 6` |
| DB táblák | `snake_case` egyes szám | `work_order`, `client` |
| FK oszlopok | `{tábla}_id` | `work_order_id`, `client_id` |

### Réteghatárok (TILOS megsérteni — minden következő story-ban is él!)

```
pages/  →  csak services/-t hívhat  →  soha nem érintkezik közvetlenül a DB-vel
services/  →  csak models/-t és db/-t használhat
utils/  →  független, nincs rétegfüggőség
```

### Service visszatérési minta (minden mutáló service metódusnál kötelező)

```python
def create_client(name: str, contact_info: str) -> tuple[bool, str | None]:
    try:
        # ... DB művelet ...
        return True, None
    except Exception as e:
        return False, str(e)
```

Ez a minta Story 1.1-ben még nem kerül implementálásra — de a stub fájlokban érdemes docstringként jelezni!

### Időegység (kritikus!)

Minden időértéket `float` típusú **óra** egységben kell tárolni.
- `remaining_hours: float` — nem perc, nem munkanap
- Konstans: `DAILY_HOURS = 6` (napi munkaóra)

### Technológiai stack

| Technológia | Verzió | Megjegyzés |
|---|---|---|
| Python | 3.10+ | `tuple[bool, str \| None]` szintaxis szükséges |
| NiceGUI | legújabb stabil | `pip install nicegui` |
| SQLAlchemy | legújabb stabil | `pip install sqlalchemy` |
| PyInstaller | legújabb stabil | `pip install pyinstaller` |
| pytest | legújabb stabil | Story 1.2-ben kerül konfigurálásra |

### Fejlesztési + tesztelési parancsok

```bash
# Függőségek telepítése
pip install -r requirements.txt

# Fejlesztői indítás
python main.py

# Böngésző automatikusan megnyílik: http://localhost:8080

# Csomagolás (Post-MVP)
pyinstaller --onefile main.py
```

### Tesztelés ebben a story-ban

Automatizált tesztek nem szükségesek — a pytest alap (Story 1.2 hatásköre).

**Manuális elfogadási teszt:**
1. `pip install -r requirements.txt` hibátlanul lefut
2. `python main.py` lefut hiba nélkül
3. Böngésző automatikusan megnyílik `http://localhost:8080`-on
4. Látható valamilyen NiceGUI tartalom (pl. az alkalmazás neve/indítási üzenet)

### Project Structure Notes

- Az architektúra dokumentum a teljes fájlstruktúrát már definiálja — **ne térj el tőle!**
- A gyökérmappa neve `asztalos_app/` — ez az architektúra dokumentum alapján meghatározott konvenció.
- Minden modulkönyvtárnak `__init__.py` fájlt kell tartalmaznia a Python importálhatóság érdekében.
- A `.gitignore`-ba kerüljön: `__pycache__/`, `*.pyc`, `*.db`, `dist/`, `build/`, `*.spec`, `.venv/`, `venv/`.

### References

- [Source: _bmad-output/planning-artifacts/architecture.md#Complete Project Directory Structure]
- [Source: _bmad-output/planning-artifacts/architecture.md#Selected Starter: NiceGUI — böngészős mód]
- [Source: _bmad-output/planning-artifacts/architecture.md#Naming Patterns]
- [Source: _bmad-output/planning-artifacts/architecture.md#Structure Patterns]
- [Source: _bmad-output/planning-artifacts/architecture.md#Enforcement Guidelines]
- [Source: _bmad-output/planning-artifacts/architecture.md#Architectural Boundaries]
- [Source: _bmad-output/planning-artifacts/epics.md#Story 1.1: Projekt alapváz és futtatható alkalmazás létrehozása]
- [Source: _bmad-output/planning-artifacts/prd.md#ARCH1]

## Dev Agent Record

### Agent Model Used

claude-sonnet-4-6 (GitHub Copilot)

### Debug Log References

### Completion Notes List

- Teljes `asztalos_app/` könyvtárstruktúra létrehozva az architektúra dokumentum szerint
- `db/`, `models/`, `services/`, `pages/`, `utils/`, `tests/` mappák `__init__.py` stub fájlokkal
- Stub fájlok elhelyezve minden modulkönyvtárban (Story megjegyzésekkel: melyik story implementálja)
- `main.py` megírva NiceGUI `ui.run()` hívással, multiprocessing-safe `__mp_main__` blokkkal
- `requirements.txt` tartalmazza: `nicegui`, `sqlalchemy`, `pyinstaller`
- `README.md` és `.gitignore` elkészítve
- Szintaxis ellenőrzés: OK (38 AST csomópont)
- Csomagok telepítve és importálhatók: nicegui 3.9.0, sqlalchemy 2.0.48, pyinstaller 6.19.0
- Automatizált tesztek nem szükségesek ebben a story-ban (AC: pytest setup a Story 1.2 hatásköre)

### File List

- `asztalos_app/main.py`
- `asztalos_app/requirements.txt`
- `asztalos_app/README.md`
- `asztalos_app/.gitignore`
- `asztalos_app/db/__init__.py`
- `asztalos_app/db/database.py`
- `asztalos_app/db/init_db.py`
- `asztalos_app/models/__init__.py`
- `asztalos_app/models/client.py`
- `asztalos_app/models/work_order.py`
- `asztalos_app/models/work_phase.py`
- `asztalos_app/models/extra_work_item.py`
- `asztalos_app/services/__init__.py`
- `asztalos_app/services/client_service.py`
- `asztalos_app/services/work_order_service.py`
- `asztalos_app/services/time_service.py`
- `asztalos_app/services/capacity_service.py`
- `asztalos_app/services/quote_service.py`
- `asztalos_app/pages/__init__.py`
- `asztalos_app/pages/dashboard_page.py`
- `asztalos_app/pages/work_order_list_page.py`
- `asztalos_app/pages/work_order_detail_page.py`
- `asztalos_app/pages/client_list_page.py`
- `asztalos_app/pages/client_detail_page.py`
- `asztalos_app/pages/quote_page.py`
- `asztalos_app/pages/history_page.py`
- `asztalos_app/utils/__init__.py`
- `asztalos_app/utils/backup.py`
- `asztalos_app/utils/date_utils.py`
- `asztalos_app/tests/__init__.py`
- `asztalos_app/tests/test_capacity_service.py`
- `asztalos_app/tests/test_work_order_service.py`
- `asztalos_app/tests/test_date_utils.py`

### Change Log

- 2026-03-26: Story 1.1 implementálva — Projekt alapváz és futtatható alkalmazás létrehozása. Teljes könyvtárstruktúra, main.py, requirements.txt, README.md, .gitignore elkészítve.
