# Story 2.1: Ügyfél létrehozása és szerkesztése

Status: done

## Story

Mint Edit,
Szeretném új ügyfeleket rögzíteni és meglévőket szerkeszteni,
Azért hogy a munkáimat mindig névhez és elérhetőséghez tudjam rendelni.

## Acceptance Criteria

1. **Given** az "Ügyfelek" szekción vagyok **When** az üres állapotban vagyok **Then** a "Még nincs ügyfél rögzítve." szöveg és egy "+ Új ügyfél" gomb jelenik meg
2. **Given** az "Ügyfelek" szekción vagyok **When** a "+ Új ügyfél" gombra kattintok **Then** egy modális ablak nyílik: név és elérhetőség mezőkkel
3. **Given** az új ügyfél modál nyitva van **When** kitöltöm a név és elérhetőség mezőket és Mentésre kattintok **Then** az ügyfél megjelenik az ügyfélistában
4. **Given** az ügyféllista látható **When** egy meglévő ügyfélre kattintok **Then** a jobb részlet panelen szerkeszthető a név és elérhetőség
5. **Given** a részlet panelen szerkesztek **When** módosítom a nevet vagy elérhetőséget és Mentésre kattintok **Then** a változás elmentődik és a bal lista is frissül
6. **Given** az új ügyfél modál nyitva van **When** a névmezőt üresen hagyom és Mentésre kattintok **Then** piros keret jelenik meg a névmezőn + szöveges hibaüzenet: "A név megadása kötelező" és az ügyfél NEM jön létre
7. **Given** a `client_service.py` implementálva van **When** a `create_client()` vagy `update_client()` metódust hívom **Then** `(bool, str | None)` tuple-t ad vissza

## Tasks / Subtasks

- [x] Task 1: `client_service.py` implementálása (AC: 3, 5, 7)
  - [x] `create_client(name, contact_info)` — validáció, DB mentés, `(bool, str | None)` visszatérés
  - [x] `update_client(client_id, name, contact_info)` — validáció, DB frissítés, `(bool, str | None)` visszatérés
  - [x] `get_all_clients()` — összes ügyfél lekérése, `created_at` szerint rendezve (legfrissebb elöl)
  - [x] `get_client_by_id(client_id)` — egyetlen ügyfél lekérése
- [x] Task 2: `client_list_page.py` implementálása — ügyféllista a bal oszlopban (AC: 1, 3, 5)
  - [x] Üres állapot: "Még nincs ügyfél rögzítve." + "+ Új ügyfél" gomb (az `asz-empty` CSS-sel)
  - [x] Ügyféllista megjelenítés: sor-elemek (név, elérhetőség adat), kattintásra kijelölési állapot (bal 3px `#7C5C3E` csík + `#F5EEE6` háttér)
  - [x] A lista automatikusan frissül ügyfél létrehozása / szerkesztése után
- [x] Task 3: `client_detail_page.py` implementálása — ügyfél szerkesztése a jobb panelen (AC: 4, 5, 6)
  - [x] Ügyfél adatai megjelenítés (név, elérhetőség, létrehozás dátuma)
  - [x] Szerkeszthető név és elérhetőség mezők inline szerkesztéssel vagy edit gombbal
  - [x] "Mentés" gomb + "✓ Mentve" visszajelzés (2mp eltűnik)
  - [x] Validáció: üres névmezőnél piros keret + "A név megadása kötelező" szöveges hiba
- [x] Task 4: Új ügyfél modális ablak (AC: 2, 3, 6)
  - [x] Modál megnyitás a "+ Új ügyfél" gombokról (fejléc + lista üres állapot)
  - [x] Mezők: Név (kötelező), Elérhetőség (opcionális)
  - [x] Mentés + Mégsem gombok; Escape bezárja a modált
  - [x] Validáció: üres névmezőnél piros keret + hibaüzenet, modál NEM záródik
  - [x] Sikeres mentés után a modál bezáródik, a lista frissül, toast visszajelzés
- [x] Task 5: `main.py` integráció (AC: 1–5)
  - [x] Az "Ügyfelek" szekció lista oszlopát és részlet panelét a `client_list_page` és `client_detail_page` modulok töltik ki
  - [x] A `_build_list_content('ugyfelek')` és `_build_detail_content('ugyfelek')` placeholder-öket a tényleges implementáció váltja fel
  - [x] A fejléc "+ Új munka" mellé NEM kell "+ Új ügyfél" gombot tenni — az csak az Ügyfelek szekción belülről érhető el
- [x] Task 6: Tesztelés (AC: 7)
  - [x] `tests/test_client_service.py` — unit tesztek: create (sikeres + üres név), update (sikeres + nem létező id), get_all, get_by_id

## Dev Notes

### Hatókör — mit tartalmaz ez a story (és mit NEM)

**Ez a story KIZÁRÓLAG:**
- `services/client_service.py` teljes implementáció (create, update, get_all, get_by_id)
- `pages/client_list_page.py` — ügyféllista komponens a bal oszlopba
- `pages/client_detail_page.py` — ügyfél részletek/szerkesztés a jobb panelbe
- Új ügyfél modális ablak (NiceGUI `ui.dialog`)
- `main.py` integráció: az "Ügyfelek" szekció placeholder-ök cseréje valódi tartalomra
- `tests/test_client_service.py` — unit tesztek a service réteghez

**NEM TARTOZIK ide:**
- Ügyfél munkáinak megjelenítése → **Story 2.2**
- Munka létrehozás → **Story 2.2**
- Munka fázis-léptetés → **Story 2.3**
- Ügyfél törlése — jelenleg NINCS ilyen FR a PRD-ben

### Meglévő kódalap — amit HASZNÁLNI KELL (ne hozz létre újat!)

**Modellek (MÁR LÉTEZIK — NE MÓDOSÍTSD):**
- `models/client.py` — `Client` SQLAlchemy modell: `id`, `name`, `contact_info`, `created_at`, `work_orders` relationship
- NE adj hozzá új oszlopokat a `Client` modellhez, hacsak nincs rá explicit AC

**Adatbázis (MÁR LÉTEZIK — NE MÓDOSÍTSD):**
- `db/database.py` — `get_session()` context manager, `Base`, `engine`
- `db/init_db.py` — tábla létrehozás (már tartalmazza a Client táblát)
- Session használat MINDIG `with get_session() as session:` mintával

**Dizájnrendszer (MÁR LÉTEZIK — HASZNÁLD):**
- `main.py` teteje: Design Tokenek (`NAV_BG`, `ACCENT`, `BG`, `SURFACE`, `BORDER`, `TEXT_PRIMARY`, `TEXT_SECONDARY`)
- CSS osztályok: `asz-empty`, `asz-btn-primary`, `asz-nav-btn`, `asz-list-col`, `asz-detail-col`
- A dizájn tokenek importálhatók vagy a CSS osztályok használhatók közvetlenül

**Stub fájlok (EZEKET KELL IMPLEMENTÁLNI):**
- `services/client_service.py` — jelenleg stub `NotImplementedError`-ral
- `pages/client_list_page.py` — jelenleg `# STUB — Story 2.1 implementálja`
- `pages/client_detail_page.py` — jelenleg `# STUB — Story 2.1 implementálja`

### Architekturális szabályok — KÖTELEZŐ betartani

1. **Service visszatérési minta:** Minden mutáló service metódus `(bool, str | None)` tuple-t ad vissza
   ```python
   def create_client(name: str, contact_info: str) -> tuple[bool, str | None]:
       try:
           ...
           return True, None
       except Exception as e:
           return False, str(e)
   ```

2. **Réteghatárok:**
   - `pages/` → CSAK `services/`-t hív, SOHA nem importálja `models/`-t vagy `db/`-t közvetlenül
   - `services/` → `models/` és `db/` használata
   - Kivételek NEM buborékolnak a pages rétegig — a service kapja el

3. **Session kezelés:** Mindig `with get_session() as session:` — soha ne hozz létre session-t kézzel

4. **Névadás:** PEP 8 — `snake_case` fájlok/változók/függvények, `PascalCase` osztályok

5. **NiceGUI pattern:** Event handler → service metódus hívás → `(ok, hiba)` alapján `ui.notify()` visszajelzés

### UX követelmények — KÖTELEZŐ betartani

**Modális ablak (Új ügyfél):**
- Max. 1 modál egyszerre — NEM nyílik modálból modál
- Escape bezárja a modált
- Mezők: Név (kötelező), Elérhetőség (opcionális)
- Mentés gomb (`asz-btn-primary`) + Mégsem gomb (másodlagos, transparent)
- Validáció: üres névnél piros keret az input mezőn + szöveges magyarázat

**Ügyféllista (bal oszlop):**
- Sor tartalom: ügyfél neve (elsődleges szöveg szín `#2C2420`), alatta elérhetőség (másodlagos `#7A6B5E`, 13px)
- Hover állapot: sor háttere `#F0EAE1`
- Kijelölt állapot: bal oldali 3px `#7C5C3E` csík + `#F5EEE6` háttér
- Sorok közti elválasztó: `#E8E0D5` 1px border-bottom
- Minimum kattintható terület: 32px magasság soronként

**Részlet panel (jobb oldal):**
- Ügyfél neve fejlécként: 16px félkövér `#2C2420`
- Elérhetőség megjelenítés: 14px `#7A6B5E`
- Szerkesztési lehetőség: "Szerkesztés" gomb vagy inline szerkesztés
- Mentés gomb + "✓ Mentve" zöld visszajelzés (2 másodperc, eltűnik)
- Ha nincs ügyfél kijelölve: "Válassz egy ügyfelet a listából" placeholder szöveg

**Visszajelzési minták:**
- Sikeres mentés: `ui.notify('Ügyfél mentve', type='positive')` VAGY inline "✓ Mentve" szöveg
- Hiba: `ui.notify(hiba_uzenet, type='negative')` — DE validációs hiba (üres név) inline jelzés a mezőn, NEM toast

**Akadálymentesség:**
- 4.5:1 kontraszt arány minden szöveg/háttér kombinációnál
- Tab navigáció a modál mezői között
- Enter = mentés a modálban
- Escape = modál bezárás
- Fókuszjelzés: `#7C5C3E` 2px keret fókuszált elemeknél

### Implementációs minta — `main.py` integráció

A jelenlegi `main.py` struktúra `_build_list_content()` és `_build_detail_content()` helper függvényeket használ szekciónként. Az "Ügyfelek" szekciónál ezek placeholder-öket tartalmaznak. A megközelítés:

1. A `client_list_page.py` és `client_detail_page.py` modulok EXPORTÁLJANAK egy-egy függvényt (pl. `render_client_list()`, `render_client_detail()`) amelyet a `main.py` hív meg
2. VAGY a `main.py` `_build_list_content('ugyfelek')` és `_build_detail_content('ugyfelek')` blokkjait cseréld ki a page modulokból importált hívásokra
3. A kommunikáció a lista és részlet panel között: NiceGUI reaktív binding (`ui.state`) vagy callback pattern — a lista kijelölése frissíti a jobb panelt

**NiceGUI modál minta:**
```python
with ui.dialog() as dialog, ui.card():
    ui.label('Új ügyfél').style('font-size: 16px; font-weight: 600;')
    name_input = ui.input('Név').props('outlined')
    contact_input = ui.input('Elérhetőség').props('outlined')
    with ui.row():
        ui.button('Mentés', on_click=lambda: save_client()).classes('asz-btn-primary')
        ui.button('Mégsem', on_click=dialog.close).props('flat no-caps')
```

### Previous Story Intelligence

**Story 1.3 (előző story) tanulságai:**
- A `main.py` SPA jellegű szekció-váltást használ: `switch_section()` függvény, `nav_buttons` és `content_panels` dict-ek
- A layout 4 panelből áll (szekciónként), mindegyik `ui.row()`-ban készül lista + részlet oszloppal
- A dizájn tokenek Python konstansokként élnek a `main.py` tetején — importálj onnan, vagy használd közvetlenül a CSS osztályokat
- Review finding: `left_drawer` width prop `.props(':width="200"')` formátumban adandó át (number, nem string)
- Review finding: `calc(100vh - 56px)` magasság a teljes content areara

**Git info (utolsó commit):**
- `feat: alkalmazas alapelrendezes es dizajnrendszer, sprint frissites` — a teljes layout és dizájnrendszer készen áll

### Project Structure Notes

```
asztalos_app/
├── main.py                    # Layout, szekció váltás — IDE KELL az integrációt írni
├── db/database.py            # get_session() — HASZNÁLD, NE módosítsd
├── models/client.py          # Client modell — HASZNÁLD, NE módosítsd
├── services/client_service.py # ← IMPLEMENTÁLANDÓ (jelenleg stub)
├── pages/client_list_page.py  # ← IMPLEMENTÁLANDÓ (jelenleg stub)
├── pages/client_detail_page.py # ← IMPLEMENTÁLANDÓ (jelenleg stub)
└── tests/                     # ← test_client_service.py LÉTREHOZANDÓ
```

### References

- [Source: _bmad-output/planning-artifacts/epics.md — Epic 2, Story 2.1]
- [Source: _bmad-output/planning-artifacts/architecture.md — Service visszatérési minta, Réteghatárok, Naming Patterns]
- [Source: _bmad-output/planning-artifacts/ux-design-specification.md — Modális Ablakok, Visszajelzési Minták, Üres Állapotok, Akadálymentesség]
- [Source: _bmad-output/planning-artifacts/prd.md — FR1 (ügyfél létrehozás), FR2 (ügyfél szerkesztés)]
- [Source: asztalos_app/main.py — jelenlegi layout implementáció, dizájn tokenek]
- [Source: asztalos_app/models/client.py — Client SQLAlchemy modell definíció]
- [Source: asztalos_app/db/database.py — get_session() context manager, session pattern]

## Dev Agent Record

### Agent Model Used

Claude Opus 4.6 (GitHub Copilot)

### Debug Log References

- SQLAlchemy 2.0 `session.query().get()` deprecated → migrated to `session.get(Client, id)`
- 14/14 client_service unit tests GREEN on first implementation
- 22/22 full suite passed — zero regressions

### Completion Notes List

- ✅ `client_service.py`: 4 metódus (create, update, get_all, get_by_id), `(bool, str|None)` minta, validáció service rétegben
- ✅ `client_list_page.py`: Ügyféllista komponens — üres állapot, lista sorok hover/selected állapottal, callback-alapú kommunikáció
- ✅ `client_detail_page.py`: Ügyfél részlet panel — inline szerkesztés, validáció, "✓ Mentve" 2mp feedback
- ✅ Új ügyfél modál: `ui.dialog` a `main.py`-ban, Escape bezár, validáció, lista frissítés mentés után
- ✅ `main.py` integráció: Ügyfelek szekció placeholder-ök lecserélve valódi komponensekre
- ✅ `test_client_service.py`: 14 unit teszt — create, update, get_all, get_by_id, validáció, edge case-ek
- ✅ Réteghatárok betartva: pages → services, soha nem models/db közvetlenül
- ✅ UX: dizájn tokenek, WCAG kontraszt, Tab navigáció, 32px min kattintható terület

### Change Log

- 2026-03-27: Story 2.1 implementálva — Ügyfél CRUD (service + UI + tesztek)

### File List

- `asztalos_app/services/client_service.py` (MODIFIED — stub → full implementation)
- `asztalos_app/pages/client_list_page.py` (MODIFIED — stub → full implementation)
- `asztalos_app/pages/client_detail_page.py` (MODIFIED — stub → full implementation)
- `asztalos_app/main.py` (MODIFIED — Ügyfelek szekció integráció, Új ügyfél modál)
- `asztalos_app/tests/test_client_service.py` (NEW — 14 unit tests)

### Review Findings

- [ ] [Review][Patch] Kijelölési állapot elvész lista frissítés után — `refresh_list()` `on_select_client` callbacket ad a soroknak a `select_and_refresh` helyett; kattintás után `state['selected_id']` nem frissül, a bal 3px csík és a háttérszín eltűnik [pages/client_list_page.py]
- [ ] [Review][Patch] `feedback_label` rossz NiceGUI kontextusban jön létre — a label a `container` div-ben kerül elhelyezésre, a `with ui.row()` blokkon kívül; a `feedback_label` hivatkozás a `ui.row()` belsejében nem helyezi át az elemet, így a "✓ Mentve" szöveg a Mentés gomb felett jelenik meg ahelyett, hogy mellette lenne [pages/client_detail_page.py]
- [ ] [Review][Patch] `style()` nem létező `key` paraméterrel hívva — `error_label.style(replace='...', key='display')` – a NiceGUI `style()` metódusa nem fogad `key` paramétert; ez potenciálisan `TypeError`-t dob, megakadályozva a hibajelzés törlését érvényes mentés után [pages/client_detail_page.py, main.py]
- [ ] [Review][Patch] AsyncIO race condition — `save_client()` `await asyncio.sleep(2)` után `feedback_label.set_visibility(False)`-t hív; ha a 2 mp alatt _más_ ügyfelet választ ki a felhasználó, `container.clear()` megsemmisíti a `feedback_label`-t, és a folytatás kivételt dob a halott elemre [pages/client_detail_page.py]
- [ ] [Review][Patch] `refresh_fn` unused paraméter a `_render_client_row` függvényben — deklarálva, de soha nem hivatkozott a törzsben; megtévesztő és halott kód [pages/client_list_page.py]
- [x] [Review][Defer] `get_all_clients()` örökölt SQLAlchemy 1.x lekérdezési API-t használ — `session.query(Client)` a régi stílus, míg máshol `session.get()` az SQLAlchemy 2.0 stílust alkalmazza; funkcionálisan helyes, konzisztencia-refaktor a jövőre halasztva [services/client_service.py] — deferred, pre-existing
