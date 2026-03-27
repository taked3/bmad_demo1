# Story 2.5: Munkák listázása és szűrése státusz szerint

Status: review

## Story

Mint Edit,
Szeretném az összes munkámat — aktív, felfüggesztett, lezárt és lemondott — áttekinteni,
Azért hogy mindig teljes képem legyen a munkáimról és az előzményekről.

## Acceptance Criteria

1. **Given** az "Aktív munkák" szekción vagyok **When** a bal listát nézem **Then** csak az `aktív` és `felfüggesztett` státuszú munkák jelennek meg
2. **Given** a "Lezárt munkák" szekción vagyok **When** a bal listát nézem **Then** csak a `lezárt` és `lemondott` státuszú munkák jelennek meg
3. **Given** nincs aktív munka **When** az "Aktív munkák" szekción vagyok **Then** "Még nincs aktív munkád. Létre kell hozni egyet?" szöveg + "+ Új munka" gomb jelenik meg (`asz-empty` CSS)
4. **Given** nincs lezárt munka **When** a "Lezárt munkák" szekción vagyok **Then** "Még nincs lezárt munkád." szöveg jelenik meg (`asz-empty` CSS)
5. **Given** legalább egy aktív munka létezik **When** az "Aktív munkák" szekción vagyok **Then** minden MunkaListaSor megjeleníti: státusz-dot (színes kör), munka leírása + ügyfél neve, FázisBadge, határidő dátum (ha van)
6. **Given** egy `felfüggesztett` munka megjelenik az "Aktív munkák" listán **When** megnézem a sort **Then** `inactive` megjelenéssel látható: szürkített szöveg, szürke státusz-dot, "Felfüggesztve" FázisBadge
7. **Given** egy munkára kattintok az "Aktív munkák" listán **When** a sor kijelölődik **Then** a jobb panelen megjelenik a `work_order_detail_page` az adott munkával (Story 2.3 implementálta)
8. **Given** `work_order_service.py` implementálva **When** `get_active_orders()` metódust hívom **Then** visszaadja az összes `aktív` és `felfüggesztett` státuszú munkát, `created_at` szerint csökkenő sorrendben
9. **Given** `work_order_service.py` implementálva **When** `get_closed_orders()` metódust hívom **Then** visszaadja az összes `lezárt` és `lemondott` státuszú munkát, `closed_at` / `created_at` szerint csökkenő sorrendben
10. **Given** az "Aktív munkák" szekción vagyok és a fejlécben a "+ Új munka" gombra kattintok **When** a modál megnyílik **Then** ügyfél választó + leírás mező jelenik meg (az ügyfél nincs előre kitöltve — a felhasználónak kell választania)

## Tasks / Subtasks

- [x] Task 1: `work_order_service.py` — `get_active_orders()` és `get_closed_orders()` implementálása (AC: 8, 9)
  - [ ] `get_active_orders() -> list[WorkOrder]` — `aktív` és `felfüggesztett` státuszú munkák, `created_at` DESC rendben; eager load-olja a `client` relationship-et (`joinedload`)
  - [ ] `get_closed_orders() -> list[WorkOrder]` — `lezárt` és `lemondott` státuszú munkák, `closed_at` DESC (ha None, akkor `created_at` DESC) rendben; eager load-olja a `client` relationship-et
  - [ ] Mindkét metódus: üres lista ha nincs találat (nem ad vissza hibát)
- [x] Task 2: `work_order_list_page.py` — teljes implementáció (AC: 1, 2, 3, 4, 5, 6, 7)
  - [ ] `render_work_order_list(mode: str, on_select_work_order, on_new_work_order=None) -> dict` — `mode` értéke: `'aktiv'` vagy `'lezart'`
  - [ ] `mode='aktiv'`: `get_active_orders()` alapján jelenít meg, üres állapotnál "+ Új munka" gomb
  - [ ] `mode='lezart'`: `get_closed_orders()` alapján jelenít meg, üres állapotnál csak szöveg
  - [ ] MunkaListaSor komponens minden munkához:
    - Státusz-dot (8px kör): `aktív` → zöld (`#5A8A5A`), `felfüggesztett` → szürke (`#A89E95`), `lezárt` → semleges (`#A89E95`), `lemondott` → szürke
    - Munka leírása (bold, 14px, `TEXT_PRIMARY`) + ügyfél neve alatta (13px, `TEXT_SECONDARY`)
    - FázisBadge (Story 2.3-ban implementált `render_phase_badge()` — importáld és HASZNÁLD)
    - Határidő dátum (13px, `TEXT_SECONDARY`) — ha nincs, ne jelenjen meg üres hely
  - [ ] Sor állapotok: `normal` (fehér), `hover` (`#F8F4EF`), `selected` (`#F5EEE6` + bal 3px `#7C5C3E` csík), `inactive` (`asz-list-row-inactive` CSS — Story 2.4-ben hozzáadva)
  - [ ] Kattintásra `on_select_work_order(work_order_id)` callback hívása
  - [ ] `refresh()` / `refresh_list()` callback visszaadva a dict-ben a lista frissítéséhez
- [x] Task 3: `main.py` integráció — `aktiv_munkak` és `lezart_munkak` szekciók bekötése (AC: 1, 2, 7, 10)
  - [ ] Az `aktiv_munkak` szekció bal paneljeiben `_build_list_content('aktiv_munkak')` → lecserélni `render_work_order_list(mode='aktiv', ...)` hívásra
  - [ ] Az `aktiv_munkak` szekció jobb paneljében már bekötött `work_order_detail_page.render_work_order_detail()` — az `on_select_work_order` callback a `work_detail_ctrl['show_work_order']`-ra mutat
  - [ ] Az `lezart_munkak` szekció bal paneljében `_build_list_content('lezart_munkak')` → lecserélni `render_work_order_list(mode='lezart', ...)` hívásra
  - [ ] A `lezart_munkak` szekció jobb panelének `_build_detail_content('lezart_munkak')` → lecserélni egy olvasható nézetre (vagy `render_work_order_detail()` újra-renderelésre)
  - [ ] A fejléc "+ Új munka" gomb stubja → bekötni az `open_new_work_dialog()` függvényre
  - [ ] `_build_list_content()` és `_build_detail_content()` helper függvényeket NEM törölni (más szekciók még használhatják), de az `aktiv_munkak` / `lezart_munkak` ágakat ki lehet üresíteni
- [x] Task 4: Fejléc "+ Új munka" modális ablak — `main.py`-ban (AC: 10)
  - [ ] Új modál: Ügyfél választó (`ui.select()` az összes ügyféllel) + Leírás mező
  - [ ] `get_all_clients()` hívás a `client_service`-ből az ügyféllista feltöltéséhez
  - [ ] Mentés → `create_work_order()` hívás → `(ok, hiba)` kezelés → toast + lista frissítés
  - [ ] Ez a modál KÜLÖNBÖZIK a Story 2.2-es `client_detail_page`-beli modáltól: itt nincs előre kitöltött ügyfél
  - [ ] Ha nincs egyetlen ügyfél sem: "Először hozz létre egy ügyfelet!" hiba `ui.notify`-val, modál nem nyílik
- [x] Task 5: `tests/test_work_order_service.py` bővítése (AC: 8, 9)
  - [ ] `test_get_active_orders_returns_active_and_suspended` — `aktív` + `felfüggesztett` munkák megjelennek, `lezárt` NEM
  - [ ] `test_get_active_orders_empty` — ha nincs munka → üres lista
  - [ ] `test_get_closed_orders_returns_closed_and_cancelled` — `lezárt` + `lemondott` megjelennek, `aktív` NEM
  - [ ] `test_get_closed_orders_empty` — ha nincs lezárt munka → üres lista

## Dev Notes

### Hatókör — mit tartalmaz ez a story (és mit NEM)

**Ez a story KIZÁRÓLAG:**
- `services/work_order_service.py`: `get_active_orders()`, `get_closed_orders()` hozzáadása
- `pages/work_order_list_page.py`: teljes implementáció (stub-ból valódi)
- `main.py`: `aktiv_munkak` és `lezart_munkak` szekciók teljes bekötése; fejléc "+ Új munka" modál
- `tests/test_work_order_service.py`: listázási tesztek

**NEM TARTOZIK ide:**
- Kapacitásszámítás, határidő megjelenítés → **Story 3.x**
- Időnaplózás UI → **Story 3.3**
- Pótmunka → **Story 4.1**
- Árajánlat → **Story 4.2–4.3**

### Meglévő kódalap — amit HASZNÁLNI KELL (ne hozz létre újat!)

**`work_order_list_page.py` jelenlegi állapot:**
```python
# STUB — Story 2.5 implementálja
```
Ezt TELJESEN LE KELL CSERÉLNI.

**`work_order_service.py` JELENLEGI ÁLLAPOT (Story 2.4 után — bővítendő):**
- `create_work_order()`, `get_work_orders_by_client()`, `get_work_order_by_id()`, `advance_phase()`, `revert_phase()`, `suspend_work_order()`, `close_work_order()`, `cancel_work_order()`, `reactivate_work_order()` — mind implementálva
- Ehhez kell HOZZÁADNI: `get_active_orders()`, `get_closed_orders()`

**FázisBadge (Story 2.3-ban implementált):**
- `render_phase_badge(phase_name: str) -> ui.element` — importálható a `work_order_detail_page.py`-ból vagy saját helper modulból
- Fontos: ha a `render_phase_badge` a `work_order_detail_page.py`-ban van definiálva, akkor importálni kell: `from pages.work_order_detail_page import render_phase_badge`
- Alternatíva: ha az import ciklikus lenne, mozgasd a helper-t egy `utils/ui_helpers.py` fájlba

**`main.py` jelenlegi `aktiv_munkak` szekció struktúra:**
```python
for section_id, _ in SECTIONS:
    with ui.row(...) as panel:
        content_panels[section_id] = panel

        if section_id == 'ugyfelek':
            # ← ügyfelek implementálva
        else:
            with ui.element('div').classes('asz-list-col'):
                _build_list_content(section_id)   # ← EZT cserélni az aktiv/lezart esetén
            with ui.element('div').classes('asz-detail-col'):
                _build_detail_content(section_id) # ← EZT cserélni az aktiv/lezart esetén
```

Ezt az `else` ágat kell kibővíteni `aktiv_munkak` és `lezart_munkak` speciális kezelésre.

**`main.py` `_build_list_content` jelenlegi stub:**
```python
def _build_list_content(section_id: str) -> None:
    if section_id == 'aktiv_munkak':
        with ui.element('div').classes('asz-empty'):
            ui.label('Még nincs aktív munkád. Létre kell hozni egyet?')
            ui.button('+ Új munka', ...).classes('asz-btn-primary')
    elif section_id == 'lezart_munkak':
        with ui.element('div').classes('asz-empty'):
            ui.label('Még nincs lezárt munkád.')
    elif section_id == 'biztonsagi_mentes':
        ...
```
Az `aktiv_munkak` és `lezart_munkak` ágak kiváltandók a valódi implementációval — a `biztonsagi_mentes` ág maradhat.

**`asz-list-row-inactive` CSS — Story 2.4-ben hozzáadva:**
```css
.asz-list-row-inactive { color: #A89E95 !important; opacity: 0.75; }
.asz-status-dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; flex-shrink: 0; }
.asz-status-dot-active   { background-color: #5A8A5A; }
.asz-status-dot-inactive { background-color: #A89E95; }
```
Ezeket a CSS osztályokat HASZNÁLD — ne duplikáld.

**`client_service.get_all_clients()` — importálható a fejléc modálhoz:**
```python
from services.client_service import get_all_clients
```

### `get_active_orders()` implementáció — ajánlott minta

SQLAlchemy eager loading a `client` relationship-hez (elkerüli az N+1 query problémát):

```python
from sqlalchemy.orm import joinedload
from sqlalchemy import select, and_

def get_active_orders() -> list[WorkOrder]:
    with get_session() as session:
        stmt = (
            select(WorkOrder)
            .options(joinedload(WorkOrder.client))
            .where(WorkOrder.status.in_([WORK_STATUS_AKTIV, WORK_STATUS_FELFUGGESZTETT]))
            .order_by(WorkOrder.created_at.desc())
        )
        result = session.execute(stmt)
        return result.scalars().unique().all()
```

**FIGYELMEZTETÉS:** A `joinedload` után `.unique()` szükséges (SQLAlchemy 2.0 stílus) — nélküle duplikált sorok jelenhetnek meg.

### Fejléc "+ Új munka" modál — ügyfélválasztó

```python
with ui.dialog() as new_work_dialog_header, ui.card().style('min-width: 400px;'):
    ui.label('Új munka').style('font-size: 16px; font-weight: 600; ...')
    
    clients = get_all_clients()
    client_options = {c.id: c.name for c in clients}
    
    selected_client_id = {'value': None}
    client_select = ui.select(
        options=client_options,
        label='Ügyfél',
        on_change=lambda e: selected_client_id.update({'value': e.value})
    ).props('outlined').style('width: 100%;')
    
    desc_input = ui.input('Leírás').props('outlined').style('width: 100%;')
    
    def _save_new_work():
        if not selected_client_id['value']:
            ui.notify('Válassz ügyfelet', type='negative')
            return
        if not desc_input.value or not desc_input.value.strip():
            desc_input.props(add='error')
            return
        ok, err = create_work_order(selected_client_id['value'], desc_input.value.strip())
        if ok:
            new_work_dialog_header.close()
            ui.notify('Munka létrehozva', type='positive')
            # Lista frissítés szükséges
        else:
            ui.notify(err or 'Hiba', type='negative')
    
    with ui.row().style('justify-content: flex-end; gap: 8px;'):
        ui.button('Mégsem', on_click=new_work_dialog_header.close).props('flat no-caps')
        ui.button('Mentés', on_click=_save_new_work).classes('asz-btn-primary')
```

### MunkaListaSor implementáció — ajánlott minta

```python
def _render_work_order_row(wo, state, on_select):
    """Egyetlen MunkaListaSor renderelése."""
    is_selected = state['selected_id'] == wo.id
    is_inactive = wo.status in (WORK_STATUS_FELFUGGESZTETT, WORK_STATUS_LEZART, WORK_STATUS_LEMONDOTT)
    
    border_color = '#7C5C3E' if is_selected else 'transparent'
    bg_color = '#F5EEE6' if is_selected else '#FFFFFF'
    inactive_cls = 'asz-list-row-inactive' if is_inactive else ''
    
    with ui.element('div').style(
        f'border-left: 3px solid {border_color}; background: {bg_color}; '
        f'padding: 10px 12px; cursor: pointer; min-height: 48px; '
        f'border-bottom: 1px solid #E8E0D5;'
    ).classes(inactive_cls).on('click', lambda: on_select(wo.id)) as row:
        with ui.row().style('align-items: center; gap: 8px; flex-wrap: nowrap;'):
            # Státusz-dot
            dot_cls = 'asz-status-dot-inactive' if is_inactive else 'asz-status-dot-active'
            ui.element('span').classes(f'asz-status-dot {dot_cls}')
            # Szöveg oszlop
            with ui.element('div').style('flex: 1; min-width: 0;'):
                ui.label(wo.description[:60]).style(
                    'font-size: 14px; font-weight: 600; color: #2C2420; '
                    'white-space: nowrap; overflow: hidden; text-overflow: ellipsis;'
                )
                if wo.client:
                    ui.label(wo.client.name).style('font-size: 13px; color: #7A6B5E;')
            # FázisBadge
            render_phase_badge(wo.current_phase if wo.status != WORK_STATUS_FELFUGGESZTETT else 'felfüggesztve')
```

### Architekturális szabályok — KÖTELEZŐ betartani

1. **Service visszatérési minta:** `get_active_orders()` / `get_closed_orders()` listát adnak vissza, NEM `(bool, list)` tuple-t — ezek lekérdező metódusok, nem mutálók; hibánál üres listát adjanak vissza
2. **Réteghatárok:** A `work_order_list_page.py` CSAK `services/`-t hív (`work_order_service` + esetleg `client_service`)
3. **Eager loading:** `joinedload(WorkOrder.client)` kötelező a listában — ne okozz N+1 query-t
4. **FázisBadge újrafelhasználás:** NE implementálj új badge logikát — a Story 2.3-ban létrehozott `render_phase_badge()` helper-t importáld és használd
5. **CSS osztályok újrafelhasználás:** `asz-status-dot-*`, `asz-list-row-inactive` — Story 2.4-ben már hozzáadva a global CSS-hez, ne duplikáld

### UX követelmények — KÖTELEZŐ betartani

**MunkaListaSor:**
- Minimum sor magasság: 48px (kattintható terület)
- Hover állapot: `#F8F4EF` háttér (JavaScript mouseover NiceGUI `.on('mouseover', ...)` helyett inkább CSS `:hover` — de NiceGUI-ban ez limitált; elfogadható ha csak click+display)
- Kijelölt sor: `#F5EEE6` háttér + bal 3px `#7C5C3E` csík
- Hosszú leírások: truncate `text-overflow: ellipsis` — ne törjön sortördelésre

**Üres állapot szövegek (AC: 3, 4) — PONTOS szöveg kötelező:**
- Aktív: "Még nincs aktív munkád. Létre kell hozni egyet?" + "+ Új munka" gomb
- Lezárt: "Még nincs lezárt munkád."

**Státusz-dot WCAG:**
- A státusz NEM CSAK a dot színével közölt — a FázisBadge szövege is megadja a státuszt
- `asz-status-dot` elemnek `aria-hidden="true"` prop-ot adni `.props('aria-hidden=true')`

### Previous Story Intelligence (Story 2.4)

**Story 2.4 learningek:**
- `asz-list-row-inactive` és `asz-status-dot-*` CSS osztályok már hozzáadva a `main.py` globális CSS-be — HASZNÁLD, ne add hozzá újra
- A `work_order_detail_page.py` `on_work_updated` callback pontosan a lista frissítéséhez való — az `aktiv_munkak` szekció bekötésénél ezt a callback-et a `work_order_list_page` `refresh()` metódusára irányítsd
- `WORK_STATUS_FELFUGGESZTETT` munkák az `aktiv` listán jelennek meg (`inactive` stílussal), a listából kattintva a részlet panel megnyílik és mutatja az "Aktivál" / "Lezár" / "Lemondott" gombokat

**Deferred work figyelembe vétele:**
- `4 teljes DOM panel visibility toggle mintával — Story 2.x-nél újraértékelendő` — ez a story a legalkalmasabb pont átgondolni, de ha az implementáció bonyolultságát növeli, halasszuk Story 3-ra. A meglévő `content_panels` dict / `set_visibility` minta MEGTARTHATÓ.

### Project Structure Notes

```
asztalos_app/
├── main.py                         # ← BŐVÍTENDŐ: aktiv_munkak + lezart_munkak bekötése, fejléc modál
├── services/work_order_service.py  # ← BŐVÍTENDŐ: get_active_orders, get_closed_orders
├── pages/work_order_list_page.py   # ← IMPLEMENTÁLANDÓ (stub-ból valódi)
└── tests/test_work_order_service.py # ← BŐVÍTENDŐ: listázási tesztek
```

**Fájlok amelyeket NE ÉRINTSD:**
- `models/` — nem változik
- `db/database.py` — nem változik (hacsak a Story 2.4 deferred: FK pragma nem kerül be most)
- `pages/client_list_page.py`, `pages/client_detail_page.py` — nem változik
- `pages/work_order_detail_page.py` — csak ha import szükséges `render_phase_badge`-hez

### References

- [Source: _bmad-output/planning-artifacts/epics.md — Epic 2, Story 2.5]
- [Source: _bmad-output/planning-artifacts/architecture.md — Service visszatérési minta, Eager loading, Réteghatárok]
- [Source: _bmad-output/planning-artifacts/ux-design-specification.md — MunkaListaSor állapotok, Üres állapot szövegek, Státusz-dot]
- [Source: asztalos_app/models/work_order.py — WORK_STATUS_* konstansok, WorkOrder.client relationship]
- [Source: asztalos_app/services/work_order_service.py — jelenlegi implementáció (bővítendő)]
- [Source: asztalos_app/pages/work_order_list_page.py — jelenleg stub]
- [Source: asztalos_app/pages/work_order_detail_page.py — render_phase_badge importálása]
- [Source: asztalos_app/main.py — _build_list_content, content_panels, fejléc gomb]
- [Source: asztalos_app/services/client_service.py — get_all_clients() a fejléc modálhoz]

## Dev Agent Record

### Agent Model Used

Claude Sonnet 4.6

### Debug Log References

### Completion Notes List

- `render_phase_badge()` import a `work_order_detail_page.py`-ból (nem kellett `utils/ui_helpers.py` külön modul)
- `get_closed_orders()` rendezése: `nullslast(closed_at.desc()), created_at.desc()`
- Fejléc `_open_new_work_dialog_header()` Python late-binding closures-szal hivatkozik a NiceGUI dialógusra

### File List

- `asztalos_app/services/work_order_service.py` (bővítve: `get_active_orders`, `get_closed_orders`)
- `asztalos_app/pages/work_order_list_page.py` (stub → teljes implementáció)
- `asztalos_app/main.py` (aktiv_munkak + lezart_munkak teljes bekötés; fejléc + Új munka modál)
- `asztalos_app/tests/test_work_order_service.py` (4 új teszt: TestListOrders)
