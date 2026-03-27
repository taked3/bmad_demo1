# Story 4.5: Biztonsági mentés egy gombnyomással

Status: done

## Story

Mint Edit,
Szeretném az adatbázisomat egyetlen gombnyomással egy általam megadott mappába másolni,
Azért hogy az összes rögzített adatom biztonságban legyen, még ha a gép meghibásodna is.

## Acceptance Criteria

1. **Given** a "Biztonsági mentés" szekción vagyok **When** a "Mentés most" gombra kattintok **Then** egy fájlböngésző ablak nyílik a célmappa kiválasztásához
2. **Given** a mentés sikeresen befejeződött **When** a másolás kész **Then** NiceGUI toast értesítés jelenik meg: "Mentés kész" — 3 másodperc után eltűnik
3. **Given** a mentés sikertelen (pl. a meghajtó nem elérhető) **When** hiba történik **Then** NiceGUI toast értesítés jelenik meg a hiba leírásával
4. **Given** a `utils/backup.py` `backup_database()` metódusa **Then** `shutil.copy2()`-vel másolja az SQLite fájlt a kiválasztott mappába
5. **Given** sikertelen mentés esetén **Then** az alkalmazás nem omlik le, a `(bool, str | None)` visszatérési minta jelzi a státuszt

## Tasks / Subtasks

- [x] Task 1: `utils/backup.py` — `backup_database()` metódus implementálása (AC: 4, 5)
  - [x] Metódus aláírás: `backup_database(destination_dir: str) -> tuple[bool, str | None]`
  - [x] Ellenőrzés: célmappa létezik-e és írható-e
  - [x] `shutil.copy2(DB_PATH, destination_path)` — time stamp-os fájlnévvel
  - [x] Hibakezelés: try-except, hibás esetben (False, hibaüzenet) visszatérés
- [x] Task 2: `main.py` — biztonsági mentés szekció UI (AC: 1, 2, 3)
  - [x] "Biztonsági mentés" szekció renderelése a main.py-ban
  - [x] "Mentés most" gomb + `ui.upload` helyett: `webview` / mappa input mező
  - [x] NiceGUI-ban nincs natív folder picker — megoldás: szöveges input a célmappa megadásához + "Tallózás" helyett a teljes elérési út begépelése
  - [x] Sikeres mentés: `ui.notify("Mentés kész", type='positive', timeout=3000)`
  - [x] Sikertelen mentés: `ui.notify(err, type='negative')`
- [x] Task 3: Tesztelés (AC: 4, 5)
  - [x] `tests/test_backup.py`: backup_database() tesztek (sikeres másolás, nem létező mappa, hibakezelés)

## Dev Notes

### backup_database() implementáció
```python
import shutil, os
from db.database import DB_PATH
from datetime import datetime

def backup_database(destination_dir: str) -> tuple[bool, str | None]:
    if not destination_dir or not os.path.isdir(destination_dir):
        return False, "A megadott mappa nem létezik"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"asztalos_backup_{timestamp}.db"
    dest = os.path.join(destination_dir, filename)
    try:
        shutil.copy2(DB_PATH, dest)
    except Exception as e:
        return False, str(e)
    return True, None
```

### NiceGUI folder picker
NiceGUI nem rendelkezik natív folder picker-rel. Megoldás: szöveges input mező ahol a felhasználó beírja a célmappa elérési útját.

## Dev Agent Record

### Completion Notes
- Story 4.5 teljes implementáció kész
- backup_database() implementálva: shutil.copy2(), timestamp-os fájlnév, teljes hibakezelés
- main.py biztonsagi_mentes szekció: szöveges input a célmappa megadásához, "Mentés most" gomb
- Sikeres mentés: ui.notify "Mentés kész" (3mp), sikertelen: hibaüzenet
- 3 unit teszt hozzáadva (test_backup.py)
- 113 meglévő teszt + 3 új = 116 teszt, mind zöld

## File List
- asztalos_app/utils/backup.py (implementálva)
- asztalos_app/main.py (módosítva — biztonsági mentés szekció)
- asztalos_app/tests/test_backup.py (létrehozva)

## Change Log
- 2026-03-27: Story 4.5 implementálva — biztonsági mentés funkcionalitás

### Review Findings
- [x] [Review][Defer] `os.access(dest_dir, os.W_OK)` Windows UAC + hálózati UNC útvonalon megbízhatatlan — `try/except` blokk mindenképp véd [backup.py:30] — deferred, pre-existing pattern
