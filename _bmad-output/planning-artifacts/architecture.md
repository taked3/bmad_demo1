---
stepsCompleted: [1, 2, 3, 4, 5, 6, 7, 8]
lastStep: 8
status: 'complete'
completedAt: '2026-03-26'
inputDocuments:
  - "_bmad-output/planning-artifacts/product-brief-bmad_demo1.md"
  - "_bmad-output/planning-artifacts/prd.md"
workflowType: 'architecture'
project_name: 'bmad_demo1'
user_name: 'Edit'
date: '2026-03-26'
---

# Architecture Decision Document

_This document builds collaboratively through step-by-step discovery. Sections are appended as we work through each architectural decision together._

## Project Context Analysis

### Requirements Overview

**Functional Requirements:**
30 FR, 8 kategóriában. A legkritikusabb architekturális terület az idő- és kapacitáskezelés (FR11–FR16): összesített hátralévő idő számítása, napi 6 munkaóra alapú határidő-javaslat párhuzamos munkák esetén, és automatikus dominófrissítés bármely becslésváltozáskor. Az anyagbeszerzési fázis eltérő kezelést igényel: várakozási idő, nem munkaóra-alapú kapacitás.

**Non-Functional Requirements:**
- Kapacitásszámítás: ≤1 mp reagálási idő
- Alkalmazás hidegindítás: ≤3 mp
- Tranzakcióbiztos adatmentés (crash-safe)
- Portable futtatás lehetősége, admin jog nélkül
- Csak Windows 10+

**Scale & Complexity:**
- Komplexitás: közepes-magas
- Elsődleges domain: Windows asztali, üzleti logika-centrikus
- Becsült architekturális komponensek: ~5–7 (UI réteg, üzleti logika réteg, kapacitáskalkulátor, adathozzáférési réteg, dokumentumgenerátor, biztonsági mentés modul, adatbázis)

### Technical Constraints & Dependencies

- Windows 10+ (only), offline, no cloud, no auth
- SQLite helyi adatbázis
- PDF/nyomtatás: Windows nyomtatórendszer vagy helyi PDF-könyvtár
- Telepítő: MSIX vagy Inno Setup

### Cross-Cutting Concerns Identified

- **Kapacitáskalkulátor:** minden becslésváltozásra lefut, érinti a teljes munka-listát
- **Tranzakciókezelés:** SQLite tranzakciók minden írási műveletnél
- **Időkezelés:** munkanapok számítása (hétfő–péntek, 6 óra/nap, anyagbeszerzés átfolyási ideje külön kezelve)
- **Dokumentumgenerálás:** árajánlat PDF/nyomtatás

## Starter Template Evaluation

### Primary Technology Domain

Windows asztali alkalmazás — Python, offline, SQLite, böngészős web UI (localhost alapú, nem natív ablak)

### Starter Options Considered

| Opció | UI Alap | Packaging | Tapasztalat igény |
|---|---|---|---|
| NiceGUI (böngészős) | Vue/Quasar (web) | PyInstaller + launcher | Alacsony-Közepes |
| NiceGUI (natív ablak) | Vue/Quasar (web) | PyInstaller + WebView2 | Közepes |
| Flet | Flutter | flet pack | Alacsony-Közepes |

### Selected Starter: NiceGUI — böngészős mód

**Rationale for Selection:**
Python-only fejlesztés, web-alapú komponenskönyvtár (Vue/Quasar), böngészőben fut (localhost), legegyszerűbb fejlesztési élmény, nyomtatás/PDF a böngésző natív Ctrl+P funkciójával — nincs külön nyomtató-integráció szükséges.

**Initialization Command:**

```bash
pip install nicegui sqlalchemy pyinstaller
```

**Architectural Decisions Provided by Starter:**

**Language & Runtime:**
Python 3.10+, nincs fordítás, nincs Dart/JS tudás szükséges

**UI Framework:**
NiceGUI — Vue/Quasar komponensek, `ui.run()` → localhost:8080, böngészőben nyílik automatikusan

**Styling Solution:**
Tailwind CSS osztályok Pythonból (`.classes('...')`), Material Design téma

**Build Tooling:**
PyInstaller → standalone `.exe` (backend) + autostart böngésző megnyitás

**Testing Framework:**
pytest + NiceGUI beépített tesztelési keretrendszer

**Code Organization:**

```
asztalos_app/
├── main.py              # belépési pont, ui.run()
├── models/              # SQLAlchemy modellek
├── services/            # üzleti logika (kapacitáskalkulátor)
├── pages/               # NiceGUI oldalak/nézetek
├── db/                  # adatbázis inicializálás, migrációk
└── utils/               # biztonsági mentés
```

**Printing / PDF:**
Böngésző natív Ctrl+P / "Mentés PDF-ként" — nincs külön könyvtár

**Note:** Projekt inicializálás az első implementációs story legyen.

## Core Architectural Decisions

### Decision Priority Analysis

**Kritikus döntések (implementációt blokkolják):**
- SQLAlchemy ORM — adatmodell alapja
- Kapacitáskalkulátor stratégia — a projekt magjának megközelítése

**Fontos döntések (architektúrát befolyásolják):**
- Biztonsági mentés mechanizmus

**Halasztott döntések (Post-MVP):**
- Adatbázis migráció (Alembic) — csak ha v2-ben sémamódosítás szükséges

### Data Architecture

- **ORM:** SQLAlchemy ORM (nyers sqlite3 helyett) — biztonságos lekérdezések, Python objektumok, nincs SQL injection kockázat
- **Migráció:** Alembic nélkül MVP-ben; ha v2-ben sémamódosítás kell, akkor kerül be
- **Tranzakciók:** SQLAlchemy session-alapú tranzakciókezelés minden írási műveletnél — crash-safe adatmentés

### Authentication & Security

Nincs — offline, egyfelhasználós alkalmazás, nincs hálózati hozzáférés, nincs bejelentkezés szükséges.

### API & Communication Patterns

Nincs külső API. Belső kommunikáció: NiceGUI event handlers → service réteg → SQLAlchemy ORM → SQLite. Nincs REST, nincs hálózati réteg.

### Frontend Architecture

- **UI Framework:** NiceGUI, böngészős mód (localhost:8080)
- **State:** NiceGUI reaktív binding (`ui.state`, `.bind_*` metódusok) — nincs külön state management könyvtár
- **Routing:** NiceGUI `ui.navigate` + `@ui.page` dekorátorok
- **Nyomtatás/PDF:** Böngésző natív Ctrl+P — nincs külön könyvtár

### Infrastructure & Deployment

- **Packaging:** PyInstaller → standalone `.exe`
- **Telepítő:** Inno Setup (opcionális, ha installer kell)
- **Biztonsági mentés:** `shutil.copy2()` — SQLite fájl másolása felhasználó által megadott mappába; siker/hiba NiceGUI notifikációval jelezve
- **Auto-update:** nincs — manuális frissítés

### Kapacitáskalkulátor Stratégia

- **Megközelítés:** Teljes újraszámítás minden becslés- vagy fázisváltozáskor
- **Indoklás:** Max. ~20 aktív munka, a számítás ms-ok alatt elvégezhető, egyszerű és megbízható — nincs inkrementális frissítés komplexitása
- **Triggerek:** Hátralévő idő módosítása (FR13), fázis előrelépés (FR5), pótmunka hozzáadása (FR19–21), munka felfüggesztése/lezárása (FR7–9)

### Decision Impact Analysis

**Implementációs sorrend:**
1. SQLAlchemy modellek + SQLite inicializálás
2. Kapacitáskalkulátor service (izoláltan tesztelhető)
3. NiceGUI oldalak (dashboard, munka részletek, árajánlat)
4. Biztonsági mentés util
5. PyInstaller packaging

**Cross-Component függőségek:**
- Minden NiceGUI oldal a service rétegtől függ
- A service réteg az ORM modellektől függ
- A kapacitáskalkulátor az összes aktív munka service-beli összesítésétől függ

## Implementation Patterns & Consistency Rules

### Pattern Categories Defined

**Kritikus konfliktuspontok azonosítva:** 3 terület ahol az AI ügynökök eltérő döntéseket hozhatnának — névadás, hibakezelés, betöltési állapot

### Naming Patterns

**Adatbázis Névadási Konvenciók:**
- Táblák: `snake_case` egyes számban (`work_order`, `client`, `work_phase`)
- Oszlopok: `snake_case` (`remaining_hours`, `estimated_hours`, `created_at`)
- Idegen kulcsok: `{tábla_neve}_id` (`work_order_id`, `client_id`)
- Példa: `work_order.remaining_hours`, nem `WorkOrder.remainingHours`

**Kód Névadási Konvenciók (Python PEP 8):**
- Fájlok/modulok: `snake_case` (`capacity_service.py`, `work_order_page.py`)
- Osztályok: `PascalCase` (`WorkOrder`, `CapacityCalculator`, `ClientService`)
- Függvények és változók: `snake_case` (`get_remaining_hours()`, `work_order_id`)
- Konstansok: `UPPER_SNAKE_CASE` (`DAILY_HOURS = 6`, `WORK_DAYS = [0,1,2,3,4]`)

### Structure Patterns

**Projekt Szervezés:**

```
asztalos_app/
├── main.py              # ui.run() belépési pont
├── models/              # SQLAlchemy modellek (WorkOrder, Client, WorkPhase)
├── services/            # üzleti logika (CapacityCalculator, WorkOrderService)
├── pages/               # NiceGUI @ui.page oldalak (dashboard, munka, árajánlat)
├── db/                  # adatbázis inicializálás, session factory
└── utils/               # backup.py (shutil.copy2)
```

**Fájlstrukturális Szabályok:**
- Minden service osztály saját fájlban: `services/capacity_service.py`
- Minden NiceGUI oldal saját fájlban: `pages/dashboard_page.py`
- SQLAlchemy modellek: `models/work_order.py`, `models/client.py`

### Format Patterns

**Service Visszatérési Érték:**
Minden service metódus, amely DB-t módosít, `(bool, str | None)` tuple-t ad vissza:

```python
# Helyes
def update_remaining_hours(work_id, hours) -> tuple[bool, str | None]:
    try:
        ...
        return True, None
    except Exception as e:
        return False, str(e)
```

**Dátum/Idő Formátum:**
- Adatbázisban: ISO 8601 string (`"2026-03-26"`)
- Python objektumban: `datetime.date` típus
- Megjelenítésben: `"2026. március 26."` (magyar formátum)

**Időegység:**
- Minden időértéket **óra** (float) egységben tárolunk (`remaining_hours: float`)
- Nem perc, nem munkanap — mindig óra

### Communication Patterns

**NiceGUI Event → Service → DB minta:**

```
NiceGUI event handler
  → service metódus hívás
    → SQLAlchemy ORM művelet
      → (ok, hiba) visszatérés
        → ui.notify()/ui.update() a UI-ban
```

Soha nem hív a NiceGUI oldal közvetlenül adatbázis-műveletet — mindig a service rétegen keresztül.

### Process Patterns

**Hibakezelési Minta:**
- A service réteg kap el minden kivételt
- A UI réteg `(ok, hiba_uzenet)` alapján dönt:
  - `ok=True`: `ui.notify('Sikeres mentés', type='positive')`
  - `ok=False`: `ui.notify(hiba_uzenet, type='negative')`
- Soha nem buborékolnak kivételek a NiceGUI oldalig

**Betöltési Állapot:**
- MVP-ben nincs külön loading spinner — műveletek szinkronok
- Lassú műveleteknél (backup): `ui.notify('Mentés folyamatban...')` előre, majd eredmény

### Enforcement Guidelines

**Minden AI ügynök KÖTELES:**
- `snake_case`-t használni fájl/függvény/változó/DB névadáshoz
- `PascalCase`-t használni osztályneveknél
- Minden DB műveletet service rétegen keresztül végezni
- `(bool, str | None)` mintát visszaadni mutáló service metódusoknál
- Időt **óra** (float) egységben tárolni

**Anti-Patternek (TILOS):**
- NiceGUI oldalon közvetlen SQLAlchemy query
- `camelCase` változónevek Pythonban
- Kivételek kezelés nélkül buborékolnak a UI-ig
- Percben vagy napban tárolt időértékek a DB-ben

## Project Structure & Boundaries

### Complete Project Directory Structure

```
asztalos_app/
├── main.py                        # Belépési pont: ui.run(), oldalak importálása
├── requirements.txt               # pip függőségek (nicegui, sqlalchemy, pyinstaller)
├── README.md
├── .gitignore
│
├── db/
│   ├── __init__.py
│   ├── database.py                # SQLite engine, session factory (get_session)
│   └── init_db.py                 # Tábla létrehozás induláskor
│
├── models/
│   ├── __init__.py
│   ├── client.py                  # Client SQLAlchemy modell
│   ├── work_order.py              # WorkOrder SQLAlchemy modell
│   ├── work_phase.py              # WorkPhase SQLAlchemy modell
│   └── extra_work_item.py         # ExtraWorkItem SQLAlchemy modell
│
├── services/
│   ├── __init__.py
│   ├── client_service.py          # FR1–FR3: ügyfél CRUD
│   ├── work_order_service.py      # FR4–FR10: munka életciklus
│   ├── time_service.py            # FR11–FR16: időnaplózás, becslés
│   ├── capacity_service.py        # FR14–FR16: kapacitáskalkulátor
│   └── quote_service.py           # FR22–FR25: árajánlat adatok
│
├── pages/
│   ├── __init__.py
│   ├── dashboard_page.py          # FR26–FR27: főnézet, dashboard
│   ├── work_order_list_page.py    # FR10: munkalista nézet
│   ├── work_order_detail_page.py  # FR4–FR9, FR11–FR13, FR17–FR18: munka részletek
│   ├── client_list_page.py        # FR1–FR3: ügyféllista
│   ├── client_detail_page.py      # FR1–FR3: ügyfél részletek
│   ├── quote_page.py              # FR22–FR25: árajánlat generálás/nyomtatás
│   └── history_page.py            # FR28: lezárt munkák, becsült vs tényleges
│
├── utils/
│   ├── __init__.py
│   ├── backup.py                  # FR30: shutil.copy2 alapú biztonsági mentés
│   └── date_utils.py              # Munkanap számítás (hétfő–péntek, 6h/nap)
│
└── tests/
    ├── test_capacity_service.py   # Kapacitáskalkulátor unit tesztek
    ├── test_work_order_service.py # Munka életciklus tesztek
    └── test_date_utils.py         # Munkanap számítás tesztek
```

### Architectural Boundaries

**Réteghatárok:**
- `pages/` → csak `services/`-t hív, soha nem `models/`-t közvetlenül
- `services/` → csak `models/`-t és `db/`-t használ
- `utils/` → független, nincs függőség a többi rétegen

**Kapacitáskalkulátor határa:**
`capacity_service.py` az egyetlen fájl, amely a határidő-javaslatot számolja.
Minden más service, amely időbecslést módosít, meghívja a `capacity_service`-t
a frissítéshez — nincs más helyen kapacitáslogika.

**Adatbázis határ:**
Csak a `db/database.py` hoz létre session-t. Minden service `get_session()`-t kap
dependency injection-ként — nincs más helyen SQLite kapcsolat.

### Requirements to Structure Mapping

| FR kategória | Service | Page |
|---|---|---|
| FR1–FR3 Ügyfélkezelés | `client_service.py` | `client_list_page.py`, `client_detail_page.py` |
| FR4–FR10 Munka életciklus | `work_order_service.py` | `work_order_detail_page.py`, `work_order_list_page.py` |
| FR11–FR16 Kapacitáskezelés | `time_service.py`, `capacity_service.py` | `dashboard_page.py`, `work_order_detail_page.py` |
| FR17–FR18 Anyagbeszerzés | `work_order_service.py` | `work_order_detail_page.py` |
| FR19–FR21 Pótmunkák | `work_order_service.py` | `work_order_detail_page.py` |
| FR22–FR25 Árajánlat | `quote_service.py` | `quote_page.py` |
| FR26–FR28 Dashboard | `capacity_service.py` | `dashboard_page.py`, `history_page.py` |
| FR29–FR30 Adat/Backup | `db/database.py`, `utils/backup.py` | — |

### Integration Points

**Belső kommunikáció (adatfolyam):**

```
dashboard_page.py
  → capacity_service.get_dashboard_data()
    → work_order_service.get_active_orders()
      → WorkOrder model (SQLAlchemy)
    → capacity_service.calculate_earliest_start()
      → date_utils.get_next_workday()
```

**Külső integráció:**
- Nyomtatás: böngésző natív Ctrl+P (nincs Python kód)
- Biztonsági mentés: `shutil.copy2()` → fájlrendszer

### Development Workflow

**Fejlesztési indítás:**

```bash
python main.py   # localhost:8080 automatikusan megnyílik
```

**Tesztelés:**

```bash
pytest tests/
```

**Packaging:**

```bash
pyinstaller --onefile main.py
```

## Architecture Validation Results

### Coherence Validation ✅

**Decision Compatibility:**
Python 3.10+ + NiceGUI + SQLAlchemy + PyInstaller — teljesen kompatibilis stack, nincs verziókonfliktus. Böngészős offline mód: NiceGUI localhost Python processként fut, internet nem szükséges.

**Pattern Consistency:**
Service réteg `(bool, str | None)` visszatérési minta + NiceGUI notify → konzisztens hibakezelés. `snake_case` PEP 8 → nincs névkonfliktus lehetőség.

**Structure Alignment:**
Minden FR kategória leképezve dedikált service + page fájlra. Kapacitáskalkulátor egyetlen helyen (`capacity_service.py`) — nincs duplikált logika lehetősége.

### Requirements Coverage Validation ✅

**Functional Requirements Coverage:**
Mind a 30 FR architekturálisan lefedett — minden FR kategóriához meghatározott service és page fájl tartozik.

**Non-Functional Requirements Coverage:**
- Kapacitásszámítás ≤1 mp: teljes újraszámítás ~20 munkán ms alatt ✅
- Hidegindítás ≤3 mp: helyi SQLite, nincs hálózat ✅
- Tranzakcióbiztos mentés: SQLAlchemy session tranzakciók ✅
- Admin jog nélkül: PyInstaller portable mód ✅

### Implementation Readiness Validation ✅

**Decision Completeness:** Minden kritikus döntés dokumentálva verzióval együtt
**Structure Completeness:** Teljes könyvtárstruktúra minden fájllal meghatározva
**Pattern Completeness:** Névadás, réteghatárok, hibakezelés, időegységek definiálva

### Gap Analysis Results

**Kisebb rés (nem blokkoló):**
- Árajánlat nyomtatási layout részletei nem specifikáltak — UI implementációs döntés, nem architekturális szintű

**Nincs kritikus rés.**

### Architecture Completeness Checklist

**✅ Requirements Analysis**
- [x] Projekt kontextus elemezve
- [x] Komplexitás felmérve (közepes-magas)
- [x] Technikai korlátok azonosítva
- [x] Cross-cutting concerns feltérképezve

**✅ Architectural Decisions**
- [x] Kritikus döntések dokumentálva
- [x] Technológiai stack specifikálva (Python, NiceGUI, SQLAlchemy, SQLite)
- [x] Integrációs minták definiálva
- [x] Teljesítményi szempontok kezelve

**✅ Implementation Patterns**
- [x] Névadási konvenciók meghatározva (PEP 8)
- [x] Struktúra minták definiálva
- [x] Kommunikációs minták specifikálva
- [x] Folyamat minták dokumentálva (hibakezelés, backup)

**✅ Project Structure**
- [x] Teljes könyvtárstruktúra meghatározva
- [x] Komponens határvonalak felállítva
- [x] Integrációs pontok feltérképezve
- [x] FR → struktúra leképezés kész

### Architecture Readiness Assessment

**Általános státusz:** IMPLEMENTÁCIÓRA KÉSZ

**Megbízhatósági szint:** Magas

**Főbb erősségek:**
- Egyszerű, rétegelt architektúra alacsony komplexitással
- A kapacitáskalkulátor egyetlen, izolált helyen él — könnyű tesztelni
- Nincs felesleges függőség (nincs cloud, nincs auth, nincs REST)
- Böngészős Ctrl+P nyomtatás — nulla extra fejlesztési munka

**Jövőbeli fejlesztési területek (Post-MVP):**
- Alembic DB migráció ha sémamódosítás kell
- Tanulási logika (becslés-javaslat korábbi munkák alapján)
- Automatikus ütemezett biztonsági mentés

### Implementation Handoff

**AI ügynök irányelvek:**
- Minden architekturális döntést pontosan kövessen a dokumentum alapján
- Réteghatárokat tartsa be: pages → services → models
- `(bool, str | None)` mintát használjon minden mutáló service metódusnál
- Időt mindig órában (float) tárolja

**Első implementációs prioritás:**

```bash
pip install nicegui sqlalchemy pyinstaller
```

Majd: `db/database.py` + modellek → `capacity_service.py` → dashboard oldal
