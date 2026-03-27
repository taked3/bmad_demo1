# Story 5.1: PyInstaller .exe csomagolás

Status: done

## Story

Mint Edit,
Szeretném az alkalmazást egyetlen `.exe` fájlként futtatni telepítés nélkül,
Azért hogy az asztalosnak átadhassam az alkalmazást anélkül, hogy Python vagy bármilyen fejlesztői eszköz telepítése szükséges legyen.

## Acceptance Criteria

1. **Given** a projekt gyökérkönyvtárában vagyok **When** futtatom a `build.bat` (vagy `build.ps1`) szkriptet **Then** a `dist/` mappában létrejön egy önálló `AsztalosApp.exe` fájl
2. **Given** az `AsztalosApp.exe` létezik **When** elindítom (admin jog nélkül) **Then** az alkalmazás megnyílik a böngészőben (`localhost:8080`), az összes funkció működik
3. **Given** a csomagolt `.exe` fut **When** az alkalmazás adatbázist hoz létre vagy olvas **Then** az `asztalos.db` nem az `.exe`-n belül, hanem a `.exe` melletti könyvtárban jön létre/olvasódik (felhasználói adatok megőrzése frissítések között)
4. **Given** a `dist/` mappában lévő `.exe`-t egy új, üres könyvtárba másolom **When** elindítom **Then** az alkalmazás elinduláskor automatikusan létrehozza az `asztalos.db`-t és az összes táblát
5. **Given** a build lefut **When** a folyamat sikeres **Then** nincs build-idejű Python vagy encoding hiba — a konzol csak `INFO`/sikeres üzeneteket tartalmaz

## Tasks / Subtasks

- [x] Task 1: `db/database.py` — PyInstaller-biztos DB útvonal (AC: 3, 4)
  - [x] `sys.frozen` / `sys._MEIPASS` detektálás: ha frozen, az `.exe` melletti könyvtárba mutasson a DB_PATH
  - [x] Ha nem frozen (fejlesztői mód), a jelenlegi `_APP_DIR` logika marad változatlanul
  - [x] Teszt: fejlesztői módban a DB_PATH változatlan marad (meglévő tesztek zölden futnak)

- [x] Task 2: Build szkript létrehozása (AC: 1, 5)
  - [x] `build.bat` (Windows) a projekt gyökérben, amely futtatja a PyInstaller parancsot a megfelelő paraméterekkel
  - [x] Naziv: `AsztalosApp`, onedir mód (NiceGUI-hoz optimalizált)
  - [x] NiceGUI statikus fájlok melléklet: `--collect-all nicegui` és `--add-data`
  - [x] Encoding: konzol mód (hibakereséshez), `--noconfirm` automatikus felülíráshoz

- [x] Task 3: `main.py` — native/browser mód kezelés (AC: 2)
  - [x] `sys.frozen` detektálás: csomagolt módban `reload=False` (dev reloader kikapcsolva)
  - [x] `multiprocessing.freeze_support()` a Windows `.exe` multiprocessing támogatáshoz
  - [x] Fejlesztői módban a jelenlegi viselkedés változatlan

- [x] Task 4: Manuális tesztelés — build és futtatás ellenőrzése (AC: 1–5)
  - [x] `build.bat` futtatása, `dist/AsztalosApp/AsztalosApp.exe` keletkezik ✅
  - [ ] `.exe` indítása: böngésző megnyílik, dashboard betölt (Edit által kézzel tesztelendő)
  - [ ] Ügyfél létrehozása, munka létrehozása → adatok megmaradnak újraindítás után (Edit által kézzel tesztelendő)
  - [ ] `.exe` új mappába másolva → `asztalos.db` automatikusan létrejön (Edit által kézzel tesztelendő)

### Review Findings

- [x] [Review][Decision] AC1/AC4: `--onedir` vs "önálló fájl" — halasztva; felhasználói tesztelés után döntés --onefile vagy AC átfogalmazás mellett
- [x] [Review][Patch] `build.bat`: PyInstaller telepítettségének ellenőrzése hozzáadva [build.bat:16]
- [x] [Review][Defer] DB mappa írhatósága Program Files-ból való futtatáskor [database.py:12] — deferred, pre-existing (portable app feltételezés)
- [x] [Review][Defer] Korrupt DB fájl induláskor nincs kezelve [init_db.py] — deferred, pre-existing
- [x] [Review][Defer] init_db() hívás írhatóság-ellenőrzés nélkül [main.py:170] — deferred, pre-existing

## Dev Notes

### Kritikus: NiceGUI + PyInstaller kompatibilitás

A NiceGUI PyInstaller csomagolásnál **kötelező** a statikus web fájlok explicit hozzáadása. Az egyszerű `--onefile` parancs NiceGUI nélkül meghiúsul mert a NiceGUI belső web szervere fájlrendszerin keresi a statikus fájlokat.

**Ajánlott build parancs:**
```bat
pyinstaller --onefile ^
  --name AsztalosApp ^
  --add-data ".venv/Lib/site-packages/nicegui;nicegui" ^
  --hidden-import nicegui ^
  --hidden-import nicegui.elements ^
  asztalos_app/main.py
```

> **Megjegyzés:** A `--add-data` útvonala a `.venv` elérési útjától függ. A build szkript automatikusan derítse fel a nicegui csomag helyét:
> ```bat
> for /f "tokens=*" %%i in ('python -c "import nicegui; import os; print(os.path.dirname(nicegui.__file__))"') do set NICEGUI_PATH=%%i
> ```

**Alternatív: `--onedir` mód** (javasolt NiceGUI-hoz)
A `--onefile` indításkor egy ideiglenes mappába csomagolja ki magát (lassabb), a `--onedir` egy mappát hoz létre (gyorsabb indítás). Ha `--onefile` problémás, váltani kell `--onedir`-re:
```bat
pyinstaller --onedir --name AsztalosApp ...
```

### DB_PATH kezelés frozen módban

A jelenlegi `database.py`:
```python
_APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(_APP_DIR, "asztalos.db")
```

Frozen módban `__file__` az ideiglenes `_MEIPASS` könyvtárra mutat — a DB ott jönne létre, ami az `.exe` újraindításakor elveszne! A javítás:

```python
import sys

def _get_app_dir() -> str:
    """Fejlesztői és csomagolt módban egyaránt az .exe/.py melletti mappát adja vissza."""
    if getattr(sys, 'frozen', False):
        # PyInstaller csomagolt futtatás: az .exe könyvtára
        return os.path.dirname(sys.executable)
    else:
        # Fejlesztői futtatás: asztalos_app/
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

_APP_DIR = _get_app_dir()
DB_PATH = os.path.join(_APP_DIR, "asztalos.db")
```

**KRITIKUS:** Ez a változtatás a meglévő fejlesztői teszteket NEM töri meg, mert `frozen=False` esetén az eredeti logika fut.

### Projekt struktúra — érintett fájlok

```
bmad_demo1/              ← projekt gyökér (itt fut a build)
├── build.bat            ← ÚJ: build szkript
├── asztalos_app/
│   ├── main.py          ← MÓDOSÍTANDÓ: frozen detektálás ui.run()-ban (opcionális)
│   ├── db/
│   │   └── database.py  ← MÓDOSÍTANDÓ: sys.frozen DB útvonal
│   └── ...
└── dist/
    └── AsztalosApp.exe  ← BUILD OUTPUT (ne commitolni)
```

### `.gitignore` frissítés

A `dist/` és `build/` és `*.spec` fájlok ne kerüljenek a git-be. Ellenőrizni kell a `asztalos_app/.gitignore`-t vagy a gyökér `.gitignore`-t.

### `main.py` `ui.run()` paraméterei

Jelenlegi (fejlesztői mód): `ui.run(host='127.0.0.1', port=8080, ...)`
Frozen módban nincs különleges változtatás szükséges — a NiceGUI automatikusan kezeli. Ha mégis szeretnénk bezáráskor leállítani a szervert, `native=True` mód vizsgálható, de ez WebView2-t igényel és kívül esik a jelen story scope-ján.

### Tesztelési stratégia

A PyInstaller build **manuális tesztelést** igényel — automatizált pytest tesztek nem tudják az `.exe` futtatást ellenőrizni. Az AC-k kézi ellenőrzéssel verifikalhatók:
- Build log: hibák nélküli kimenet
- Indítás: böngésző megnyílik
- Adatok: létrehozás → újraindítás → adatok megmaradnak

A `database.py` változtatás (frozen-detektálás) **automatikusan tesztelhető** a meglévő `test_database.py` / `test_*` tesztek futtatásával (ezeknek zöldnek kell maradniuk).

### Architektúra referencia

- [Source: architecture.md#Packaging] — `pyinstaller --onefile main.py`
- [Source: architecture.md#NFR] — NFR7: telepítő nélkül futtatható, NFR8: admin jog nélkül
- [Source: architecture.md#ARCH7] — PyInstaller standalone `.exe` packaging
- [Source: epics.md#Requirements] — ARCH7: PyInstaller standalone `.exe` packaging a disztribúcióhoz

## Dev Agent Record

### Agent Model Used

claude-sonnet-4-6

### Debug Log References

- `build.bat` első verziójában `for /f` idézőjel-konfliktus → megoldva: `python -c ... > %TEMP%\nicegui_path.tmp` + `set /p` pattern

### Completion Notes List

- `db/database.py`: `_get_app_dir()` függvény — `sys.frozen` detektálással frozen módban `sys.executable` könyvtárát adja vissza, fejlesztői módban az eredeti logika fut. 117/117 teszt zöld maradt.
- `build.bat`: NiceGUI path dinamikus felderítés (`nicegui_path.tmp` köztes fájl), `--onedir --collect-all nicegui` paraméterezéssel. Build sikeres, nincs hiba a logban.
- `main.py`: `sys` import hozzáadva, `reload=not _is_frozen` csomagolt módban kikapcsolt dev reloader, `multiprocessing.freeze_support()` Windows `.exe` multiprocessinghez.
- AC2, AC3, AC4 kézi verifikáció szükséges (Edit által): `.exe` indítás, adatok megmaradása, üres mappás teszt.

### File List

- `asztalos_app/db/database.py` — módosítva: `sys.frozen` DB útvonal detektálás
- `asztalos_app/main.py` — módosítva: `sys` import, `reload=not _is_frozen`, `freeze_support()`
- `build.bat` — új fájl: PyInstaller build szkript
- `dist/AsztalosApp/AsztalosApp.exe` — build kimenet (gitignore-ban)
- `AsztalosApp.spec` — PyInstaller spec fájl (gitignore-ban)
