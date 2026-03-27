# Story 2.2: Ügyfél munkáinak megtekintése és munka létrehozása

Status: review

## Story

Mint Edit,
Szeretném egy ügyfélhez új munkát létrehozni és az ügyfél összes munkáját egy helyen látni,
Azért hogy átlássam, melyik ügyfélnél mi folyik éppen.

## Acceptance Criteria

1. **Given** egy ügyfél ki van jelölve **When** a jobb részlet panelen vagyok **Then** látom az ügyfélhez tartozó összes munka listáját (aktív, felfüggesztett, lezárt, lemondott)
2. **Given** egy ügyfél ki van jelölve **When** a "+ Új munka" gombra kattintok **Then** egy modális ablak nyílik: ügyfél neve (előre kitöltve, csak olvasható), munka leírása (szövegmező, kötelező)
3. **Given** az új munka modál ki van töltve **When** Mentésre kattintok **Then** a munka megjelenik a `client_detail_page` munka listájában "felmérés" kezdő fázissal
4. **Given** `work_order_service.py` implementálva **When** `create_work_order()` metódust hívom **Then** `(bool, str | None)` tuple-t ad vissza, és minden 5 fázishoz létrejön egy `WorkPhase` rekord (0–4 sequence-szel, 0.0 estimated/remaining hours-szal)
5. **Given** `WorkOrder` modell **When** új munka jön létre **Then** `id`, `client_id`, `description`, `status='aktív'`, `current_phase='felmérés'`, `created_at` mezők kitöltve
6. **Given** az ügyfél részlet panel munka listáján vagyok **When** egy munkára kattintok **Then** a `work_order_detail_page` megjelenik a jobb panelen (Story 2.3 implementálja teljesen — ebben a story-ban csak a kijelölési callback szükséges)
7. **Given** az új munka modál nyitva van **When** a leírást üresen hagyom és Mentésre kattintok **Then** piros keret jelenik meg a leírás mezőn + "A leírás megadása kötelező" szöveges hiba, a munka NEM jön létre

## Tasks / Subtasks

- [x] Task 1: `work_order_service.py` — `create_work_order()` és `get_work_orders_by_client()` implementálása (AC: 4, 5)
  - [x] `create_work_order(client_id: int, description: str) -> tuple[bool, str | None]` — validáció, WorkOrder DB mentés, 5 WorkPhase rekord létrehozása (sequence 0–4, minden fázishoz 0.0 hours), `(bool, str | None)` visszatérés
  - [x] `get_work_orders_by_client(client_id: int) -> list[WorkOrder]` — adott ügyfél összes munkája, `created_at` szerint csökkenő sorrendben
  - [x] Validáció: üres leírás → `(False, "A leírás megadása kötelező")`
  - [x] Üres `work_order_service.py` — jelenleg csak stub `create_work_order`-rel; `raise NotImplementedError`-eket TÖRÖLNI kell
- [x] Task 2: `client_detail_page.py` bővítése — ügyfél munkáinak listázása (AC: 1, 3, 6)
  - [x] Az ügyfél adatai (név, elérhetőség) alatt megjelenik a munkalista szekció
  - [x] "Munkák" szekciócím + "+ Új munka" gomb (az ügyfélhez kötve)
  - [x] Minden munka sor: munka neve/leírása (bold), aktuális fázis (egyszerű szöveg — FázisBadge a Story 2.3-ban lesz teljes), státusz badge (szöveg), `created_at` dátum
  - [x] Üres állapot: "Még nincs munka ehhez az ügyfélhez." szöveg
  - [x] Munkára kattintva `on_select_work_order(work_order_id)` callback hívódik
  - [x] `on_client_updated` callback után a munkalista is frissül
- [x] Task 3: Új munka modális ablak (AC: 2, 3, 7)
  - [x] Modál megnyitható a `client_detail_page`-en belüli "+ Új munka" gombról
  - [x] Mezők: Ügyfél neve (csak olvasható label, NEM input), Leírás (kötelező `ui.textarea` vagy `ui.input`)
  - [x] Mentés + Mégsem gombok; Escape bezárja a modált
  - [x] Validáció: üres leírásra piros keret + szöveges hiba, modál NEM záródik be
  - [x] Sikeres mentés: modál bezáródik, a `client_detail_page` munka listája frissül, `ui.notify('Munka létrehozva', type='positive')`
- [x] Task 4: `main.py` integráció — `on_select_work_order` callback bekötése (AC: 6)
  - [x] A `client_detail_page.render_client_detail()` függvényt bővíteni kell `on_select_work_order` paraméterre
  - [x] A `main.py` `_on_select_client` → `_on_select_work_order` callback lánc: amikor a jobb panelen egy munkára kattintanak, az `aktiv_munkak` szekció jobb panelére navigálna — **DE ez a story 2.3/2.5 hatásköre**; itt csak a callback helye kerüljön be (placeholder `lambda work_id: None`)
  - [x] A fejléc "+ Új munka" gombja most is placeholder marad — az megmarad stub-ként Story 2.5-ig
- [x] Task 5: `tests/test_work_order_service.py` — unit tesztek (AC: 4, 5)
  - [x] `test_create_work_order_success` — érvényes client_id, leírás → success, WorkOrder a DB-ben, 5 WorkPhase rekord
  - [x] `test_create_work_order_empty_description` — üres leírás → `(False, ...)` visszatérés, semmi sem kerül a DB-be
  - [x] `test_create_work_order_invalid_client` — nem létező client_id → `(False, ...)` visszatérés
  - [x] `test_get_work_orders_by_client` — 2 munka létrehozása, lekérés → mind megjelenik
  - [x] `test_get_work_orders_by_client_empty` — nincs munka → üres lista

## Dev Notes

### Hatókör — mit tartalmaz ez a story (és mit NEM)

**Ez a story KIZÁRÓLAG:**
- `services/work_order_service.py`: `create_work_order()` + `get_work_orders_by_client()` implementáció
- `pages/client_detail_page.py` bővítése: munkalista szekció + új munka modál
- `main.py` minimális változtatás: `on_select_work_order` callback helye (placeholder)
- `tests/test_work_order_service.py`: create és get tesztek

**NEM TARTOZIK ide:**
- Fázis-léptetés UI → **Story 2.3**
- FázisBadge teljes implementáció → **Story 2.3**
- Munka felfüggesztés/lezárás/lemondás → **Story 2.4**
- Munkák listázása az Aktív/Lezárt szekciókban → **Story 2.5**
- Kapacitásszámítás → **Story 3.x**
- `work_order_list_page.py` és `work_order_detail_page.py` — ezek más story-ban készülnek

### Meglévő kódalap — amit HASZNÁLNI KELL (ne hozz létre újat!)

**Modellek (MÁR LÉTEZIK — NE MÓDOSÍTSD):**
- `models/work_order.py` — `WorkOrder` modell státusz konstansokkal és fázis konstansokkal
  - Státusz konstansok: `WORK_STATUS_AKTIV = "aktív"`, `WORK_STATUS_FELFUGGESZTETT = "felfüggesztett"`, `WORK_STATUS_LEZART = "lezárt"`, `WORK_STATUS_LEMONDOTT = "lemondott"`
  - Fázis konstansok: `PHASE_FELMERES`, `PHASE_TERVEZES`, `PHASE_ANYAGBESZERZES`, `PHASE_GYARTAS`, `PHASE_KISZALLITAS`, `PHASE_ORDER` (sorrend lista)
  - Mezők: `id`, `client_id`, `description`, `status`, `current_phase`, `created_at`, `closed_at`, `quote_*` mezők, relationships: `client`, `phases`, `extra_items`
- `models/work_phase.py` — `WorkPhase` modell: `id`, `work_order_id`, `phase_name`, `sequence`, `estimated_hours`, `remaining_hours`, `actual_hours`, `planned_completion_date`, `waiting_days`, `is_complete`
- `models/client.py` — `Client` modell: `id`, `name`, `contact_info`, `created_at`, `work_orders` relationship
- `db/database.py` — `get_session()` context manager — **KÖTELEZŐ** `with get_session() as session:` mintával

**Meglévő `work_order_service.py`:**
```python
# STUB — Story 2.2 implementálja
def create_work_order(client_id: int, description: str) -> tuple[bool, str | None]:
    raise NotImplementedError
```
Ezt TELJESEN LE KELL CSERÉLNI — a STUB kommentet is törölni kell, és implementálni kell.

**Meglévő `client_detail_page.py`:**
- `render_client_detail(on_client_updated=None) -> dict` — visszaad egy `{'show_client': fn}` dict-et
- `show_client(client_id)` — átrendeli a jobb panelt az ügyfél adataival
- A `_render_edit_form(client, state, on_client_updated)` függvényt NE TÖRÖLNI — csak a munkalista szekciót kell hozzáadni
- Az `on_client_updated` callback még mindig szükséges (lista frissítés után)

**Dizájnrendszer (MÁR LÉTEZIK — HASZNÁLD):**
- CSS osztályok: `asz-empty`, `asz-btn-primary`, `asz-list-col`, `asz-detail-col`
- Tokenek: `ACCENT = '#7C5C3E'`, `TEXT_PRIMARY = '#2C2420'`, `TEXT_SECONDARY = '#7A6B5E'`, `BORDER = '#E8E0D5'`
- Ezek a `client_detail_page.py`-ban már importálva vannak konstansként

**`main.py` jelenlegi struktúra:**
- `content_panels['ugyfelek']` tartalmazza a `render_client_list` + `render_client_detail` hívást
- `client_controls['refresh_list']` callback a lista frissítéséhez
- A `_on_select_client(client_id)` → `detail_ctrl['show_client'](client_id)` pattern — ebből kiindulva kell az `on_select_work_order` callbacket felépíteni

### WorkPhase létrehozás — kritikus logika

`create_work_order` létrehozásakor **mind az 5 fázishoz** létre kell hozni egy-egy `WorkPhase` rekordot:

```python
from models.work_order import PHASE_ORDER, WorkOrder, WORK_STATUS_AKTIV, PHASE_FELMERES
from models.work_phase import WorkPhase

def create_work_order(client_id: int, description: str) -> tuple[bool, str | None]:
    if not description or not description.strip():
        return False, "A leírás megadása kötelező"
    try:
        with get_session() as session:
            # Ellenőrizd, hogy az ügyfél létezik
            client = session.get(Client, client_id)
            if client is None:
                return False, "Az ügyfél nem található"
            wo = WorkOrder(
                client_id=client_id,
                description=description.strip(),
                status=WORK_STATUS_AKTIV,
                current_phase=PHASE_FELMERES,
            )
            session.add(wo)
            session.flush()  # wo.id-t megkapjuk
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
            return True, None
    except Exception as e:
        return False, str(e)
```

**FONTOS:** a `Client` importot a `models.client`-ból kell importálni: `from models.client import Client`

### Architekturális szabályok — KÖTELEZŐ betartani

1. **Service visszatérési minta:** Minden mutáló service metódus `(bool, str | None)` tuple-t ad vissza
2. **Réteghatárok:** `pages/` CSAK `services/`-t hív, SOHA nem importálja közvetlenül `models/`-t vagy `db/`-t
3. **Session kezelés:** MINDIG `with get_session() as session:` — soha ne hozz létre session-t manuálisan
4. **NiceGUI pattern:** Event handler → service metódus hívás → `(ok, hiba)` alapján `ui.notify()` visszajelzés
5. **Kivételkezelés:** a service réteg kap el minden kivételt — a `pages/` réteg NEM kap nyers Exception-t

### UX követelmények — KÖTELEZŐ betartani

**Új munka modál:**
- Max. 1 modál egyszerre — NiceGUI `ui.dialog()` + `ui.card()` minta (lásd: `main.py` `new_client_dialog`)
- Escape bezárja a modált
- Ügyfél neve: csak olvasható label (NEM input mező), pl. `ui.label(client.name)`
- Leírás mező: `ui.input('Leírás')` vagy `ui.textarea('Leírás')`, `.props('outlined')`
- Mentés gomb (`.classes('asz-btn-primary')`) + Mégsem gomb (`.props('flat no-caps')`)
- Validáció: üres leírásnál `input.props(add='error')` + szöveges hibaüzenet label, modál NEM záródik

**Ügyfél részlet panel — munkalista szekció:**
- "Munkák" szekciócím: 14px félfélkövér, `#2C2420` szín, `BORDER` alatti elválasztó
- "+ Új munka" gomb a szekciócím mellett (jobb oldalt igazítva), másodlagos stílus (nem `asz-btn-primary`)
- Munkasor: leírás szöveg (bold, 14px), aktuális fázis (szürke szöveg, 13px), `created_at` (szürke, 13px)
- Üres állapot: "Még nincs munka ehhez az ügyfélhez." (`asz-empty` CSS)
- Minimum kattintható terület: 32px soronként

**Sikeres munka létrehozás visszajelzése:**
- `ui.notify('Munka létrehozva', type='positive')` toast
- A munkalista automatikusan frissül

### Implementációs minta — `client_detail_page.py` bővítés

A `_render_edit_form()` végén a meglévő Mentés gomb logika után add hozzá a munkalista szekciót:

```python
def _render_work_list_section(client_id, on_select_work_order=None, on_work_created=None):
    """Munkalista szekció a detail panelben."""
    from services.work_order_service import get_work_orders_by_client
    
    with ui.element('div').style('margin-top: 24px; width: 100%;'):
        with ui.row().style('align-items: center; justify-content: space-between; margin-bottom: 8px;'):
            ui.label('Munkák').style('font-size: 14px; font-weight: 600; color: #2C2420;')
            ui.button('+ Új munka', on_click=lambda: _open_new_work_dialog(client_id, on_work_created)).props('flat no-caps').style('color: #7C5C3E; font-size: 13px;')
        
        work_orders = get_work_orders_by_client(client_id)
        if not work_orders:
            ui.label('Még nincs munka ehhez az ügyfélhez.').style('color: #7A6B5E; font-size: 14px; padding: 16px 0;')
        else:
            for wo in work_orders:
                _render_work_row(wo, on_select_work_order)
```

### Previous Story Intelligence (Story 2.1)

**Figyelmeztetés — Story 2.1 learningek:**
- A `client_detail_page.py` `render_client_detail()` már visszaad egy `{'show_client': fn}` dict-et; ezt NE változtasd meg, csak ADD HOZZÁ az `on_select_work_order` paramétert és a `show_work` key-t ha szükséges
- A `main.py`-ban a `detail_ctrl` változóhoz kötött `show_client` callback — nem töröd el, ha a dict más key-t is kap
- `client_controls` dict: `refresh_list` key már foglalt — ne ütközz ide
- A `new_client_dialog` pattern (`ui.dialog()` + `ui.card()`) a `main.py`-ban implementálva van — UGYANEZT a mintát kövesd az új munka modálhoz is
- **Ismert deferred:** `session.query()` API örökölt stílusban van egyes service-ekben — a `work_order_service.py`-ban `session.execute(select(...))` (SQLAlchemy 2.0 stílus) preferált de `session.query()` is elfogadható

**Git context:**
- Utolsó commit: `feat: ugyfel letrehozasa es szerkesztese (story 2.1)` — client_service + client_list_page + client_detail_page implementálva, tesztek zöldek

### Project Structure Notes

```
asztalos_app/
├── main.py                         # Minimális változtatás: on_select_work_order callback helye
├── models/work_order.py            # MÁR LÉTEZIK — NE MÓDOSÍTSD
├── models/work_phase.py            # MÁR LÉTEZIK — NE MÓDOSÍTSD
├── services/work_order_service.py  # ← IMPLEMENTÁLANDÓ (stub-ból valódi)
├── pages/client_detail_page.py     # ← BŐVÍTENDŐ (munkalista szekció + modál)
└── tests/test_work_order_service.py # ← LÉTREHOZANDÓ (már van fájl stub-ként)
```

**Fájlok amelyeket NE ÉRINTSD:**
- `models/` (összes modell) — nem változik
- `db/database.py` — nem változik
- `pages/client_list_page.py` — nem változik
- `pages/work_order_list_page.py` — Story 2.5 hatásköre
- `pages/work_order_detail_page.py` — Story 2.3 hatásköre

### References

- [Source: _bmad-output/planning-artifacts/epics.md — Epic 2, Story 2.2]
- [Source: _bmad-output/planning-artifacts/architecture.md — Service visszatérési minta, Réteghatárok, Naming Patterns, WorkPhase modell]
- [Source: _bmad-output/planning-artifacts/ux-design-specification.md — Modal ablakok, Visszajelzési minták, Üres állapotok]
- [Source: asztalos_app/models/work_order.py — WorkOrder, státusz/fázis konstansok]
- [Source: asztalos_app/models/work_phase.py — WorkPhase mezők]
- [Source: asztalos_app/services/work_order_service.py — jelenlegi stub]
- [Source: asztalos_app/pages/client_detail_page.py — jelenlegi implementáció (bővítendő)]
- [Source: asztalos_app/main.py — dialog minta, callback pattern, client_controls]

## Dev Agent Record

### Agent Model Used

Claude Sonnet 4.6

### Debug Log References

### Completion Notes List

- ✅ `services/work_order_service.py` — teljesen implementálva: `create_work_order()` (WorkOrder + 5 WorkPhase rekord) és `get_work_orders_by_client()`. Minden `NotImplementedError` stub eltávolítva.
- ✅ `pages/client_detail_page.py` — bővítve: `on_select_work_order` paraméter hozzáadva, munkalista szekció elválasztóval, "Munkák" fejléc + "+ Új munka" gomb, üres állapot szöveg, munkasorok (leírás, fázis, státusz, dátum), kattintásra callback.
- ✅ Új munka modál — `_open_new_work_dialog()`: ügyfél neve csak olvasható label, leírás input kötelező validációval (piros keret + szöveg), Mentés + Mégsem gombok, sikeres mentés után lista frissítés + toast.
- ✅ `main.py` — `render_client_detail()` hívás frissítve: `on_select_work_order=lambda work_id: None` placeholder (Story 2.3/2.5 köti be teljesen).
- ✅ `tests/test_work_order_service.py` — 11 unit teszt, mind zöld: create_work_order (6 teszt), get_work_orders_by_client (5 teszt). 32/32 teljes tesztcsomag zöld.

### File List

- `asztalos_app/services/work_order_service.py` — módosítva (stub → implementáció)
- `asztalos_app/pages/client_detail_page.py` — módosítva (munkalista szekció + modál hozzáadva)
- `asztalos_app/main.py` — módosítva (on_select_work_order placeholder)
- `asztalos_app/tests/test_work_order_service.py` — módosítva (11 unit teszt)
