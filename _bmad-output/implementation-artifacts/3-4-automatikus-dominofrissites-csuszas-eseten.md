# Story 3.4: Automatikus dominófrissítés csúszás esetén

Status: done

## Story

Mint Edit,
Szeretném hogy ha egy munka becsült ideje megváltozik, a rendszer automatikusan frissítse az összes többi munka tervezett befejezési dátumát,
Azért hogy időben értesíthessem az ügyfeleket, ha valamelyik határidő veszélybe kerül.

## Acceptance Criteria

1. **Given** legalább két aktív munka létezik **When** bármely munka `remaining_hours`-a megváltozik (időnaplózás, becslés módosítás, fázisléptetés) **Then** a `capacity_service.recalculate_all()` automatikusan meghívódik
2. **Given** a `recalculate_all()` lefutott **When** az összes aktív munka tervezett befejezési dátumát nézem **Then** újraszámolódnak ≤1 másodpercen belül
3. **Given** egy munka befejezési dátuma megváltozott **When** a listát nézem **Then** az érintett munkák sárga bal csíkkal és sárga státusz-dot-tal jelennek meg (warning állapot)
4. **Given** egy munka befejezési dátuma a korábban ígért határidő utánra kerül **When** a listát nézem **Then** piros bal csík és piros "⚠️" badge jelenik meg a soron (danger állapot)
5. **Given** a dominófrissítés befejeződött **When** az érintett sorok renderelődnek **Then** sárga villánás animáció látható az érintett sorokon

## Tasks / Subtasks

- [x] Task 1: `recalculate_all()` trigger bekötése minden `remaining_hours` módosításba (AC: 1)
  - [x] `work_order_service.advance_phase()` — fázis előreléptetésnél hívja `capacity_service.recalculate_all()`-t
  - [x] `work_order_service.revert_phase()` — fázis visszaléptetésnél hívja `capacity_service.recalculate_all()`-t
  - [x] `work_order_service.suspend_work_order()` — felfüggesztésnél hívja `recalculate_all()`-t (munka kikerül kapacitásból)
  - [x] `work_order_service.reactivate_work_order()` — visszaaktiválásnál hívja `recalculate_all()`-t (munka visszakerül kapacitásba)
  - [x] `work_order_service.close_work_order()` — lezárásnál hívja `recalculate_all()`-t
  - [x] `work_order_service.cancel_work_order()` — lemondásnál hívja `recalculate_all()`-t
  - [x] **Megjegyzés:** `time_service.log_time()` és `time_service.update_remaining_estimate()` már hívja `recalculate_all()`-t (Story 3.3)
- [x] Task 2: `pages/work_order_list_page.py` — warning/danger állapot megjelenítése (AC: 3, 4)
  - [x] A `_render_work_order_row()` bővítése: `planned_completion_date` és `quote_deadline` összehasonlítás
  - [x] **Warning állapot (sárga):** ha a `planned_completion_date` megváltozott az utolsó render óta
    - Bal csík: `border-left: 3px solid #C4873A`
    - Státusz-dot: `asz-status-dot-warning` CSS osztály (`#C4873A`)
  - [x] **Danger állapot (piros):** ha `planned_completion_date > quote_deadline` (ha van quote_deadline)
    - Bal csík: `border-left: 3px solid #B84040`
    - Státusz-dot: `asz-status-dot-danger` CSS osztály (`#B84040`)
    - Piros "⚠️" badge mellé a boundary dátum
  - [x] A `planned_completion_date` a munka utolsó nem-befejezett fázisának `planned_completion_date` mezőjéből jön — a `WorkPhase` modelltől
  - [x] A határidő megjelenítése: `13px`, `TEXT_SECONDARY` szín; danger esetén piros szín
  - [x] **FONTOS:** Eager loading szükséges a `phases` relationship-re is! → `get_active_orders()` és `get_closed_orders()` bővítése `joinedload(WorkOrder.phases)`-zel
- [x] Task 3: Sárga villánás animáció (AC: 5)
  - [x] CSS animáció hozzáadása `main.py` `_inject_global_styles()`-ban:
    ```css
    @keyframes asz-flash-warning {
      0% { background-color: rgba(196, 135, 58, 0.25); }
      100% { background-color: transparent; }
    }
    .asz-flash-warning { animation: asz-flash-warning 1.5s ease-out; }
    ```
  - [x] A `_render_work_order_row()` hozzáadja az `asz-flash-warning` CSS osztályt az érintett sorokhoz
  - [x] **Implementációs megközelítés:** a `recalculate_all()` visszaadja a módosított munka ID-kat; a UI réteg összehasonlítja a korábbi és új dátumokat, és a megváltozott sorokra alkalmazza az animációt
  - [x] Alternatíva (egyszerűbb): a `work_order_list_page` `_fill_list()` minden frissítésnél összehasonlítja a korábbi dátumokat az újakkal — a `state` dict-ben tárolt korábbi planned_dates alapján
- [x] Task 4: `services/work_order_service.py` — eagerly load phases (AC: 3, 4)
  - [x] `get_active_orders()` bővítése: `.options(joinedload(WorkOrder.client), joinedload(WorkOrder.phases))`
  - [x] `get_closed_orders()` bővítése: `.options(joinedload(WorkOrder.client), joinedload(WorkOrder.phases))`

## Dev Notes

### Hatókör — mit tartalmaz ez a story (és mit NEM)

**Ez a story KIZÁRÓLAG:**
- `services/work_order_service.py`: `recalculate_all()` trigger hívás hozzáadása minden státusz/fázis módosító metódushoz + `phases` eager loading hozzáadása a query-khez
- `pages/work_order_list_page.py`: warning/danger állapot UI megjelenítés + sárga villánás animáció
- `main.py`: CSS animáció hozzáadása (`asz-flash-warning` keyframes)

**NEM TARTOZIK ide:**
- `capacity_service.recalculate_all()` maga → **Story 3.2** (KÉSZ kell legyen!)
- `time_service.log_time()` trigger → **Story 3.3** (KÉSZ kell legyen!)
- Anyagbeszerzés UI → **Story 3.5**
- Dashboard → **Story 3.6**

### Függőségek

- **Story 3.2 KÉSZ kell legyen** — a `recalculate_all()` metódus
- **Story 3.3 KÉSZ kell legyen** — a `log_time()` és `update_remaining_estimate()` metódusok, IdőNaplóPanel

### Meglévő kódalap — amit HASZNÁLNI KELL

**`services/work_order_service.py` — bővítendő metódusok:**
```python
def advance_phase(work_order_id: int) -> tuple[bool, str | None]:
    try:
        with get_session() as session:
            # ... meglévő logika ...
            wo.current_phase = PHASE_ORDER[current_idx + 1]
            # → ITT: session commit után recalculate_all() hívás
        # ↓ Session lezárult, UTÁNA:
        from services.capacity_service import recalculate_all
        recalculate_all()
        return True, None
    except Exception as e:
        return False, str(e)
```
Hasonlóan: `revert_phase()`, `suspend_work_order()`, `close_work_order()`, `cancel_work_order()`, `reactivate_work_order()`.

**`pages/work_order_list_page.py` — `_render_work_order_row()` bővítendő:**
A jelenlegi implementáció nem mutatja a `planned_completion_date`-t és nem kezeli a warning/danger állapotot. Bővítendő:
```python
def _render_work_order_row(wo, state: dict, on_select):
    is_selected = state['selected_id'] == wo.id
    is_inactive = wo.status not in (WORK_STATUS_AKTIV,)

    # ÚJ: warning/danger állapot detekció
    planned_date = _get_latest_planned_date(wo)
    is_danger = _is_danger(wo, planned_date)
    is_warning = _is_warning(wo, state, planned_date) and not is_danger

    # Bal csík szín meghatározás
    if is_selected:
        border_color = ACCENT
    elif is_danger:
        border_color = '#B84040'
    elif is_warning:
        border_color = '#C4873A'
    else:
        border_color = 'transparent'
    # ...
```

**`work_order_list_page.py` — korábbi dátumok nyilvántartása:**
A `state` dict kiterjesztése: `{ 'selected_id': None, 'prev_dates': {} }` — ahol `prev_dates` a munka_id → planned_date mapping a legutóbbi renderelésből. Így detektálható a változás (warning állapot).

**CSS osztályok (már léteznek `main.py`-ban):**
- `asz-status-dot-warning` → `background-color: #C4873A;`
- `asz-status-dot-danger` → `background-color: #B84040;`
Ezek már definiálva vannak — HASZNÁLD, ne duplikáld!

### Warning vs. Danger logika

- **Warning (sárga):** A munka `planned_completion_date` megváltozott az előző renderelés óta (dátum eltérés). Ez bármely irányba elmozdulhat.
- **Danger (piros):** A munka `planned_completion_date` > `quote_deadline`. Ha nincs `quote_deadline`, NEM lehet danger.
- **Prioritás:** danger > warning > normal. Ha danger, ne mutass warning stílust.

### `_get_latest_planned_date()` helper

```python
def _get_latest_planned_date(wo) -> str | None:
    """Az utolsó nem-befejezett fázis planned_completion_date értéke."""
    if not hasattr(wo, 'phases') or not wo.phases:
        return None
    incomplete_phases = [p for p in wo.phases if not p.is_complete]
    if not incomplete_phases:
        return None
    last_phase = max(incomplete_phases, key=lambda p: p.sequence)
    return last_phase.planned_completion_date
```

### Project Structure Notes

- `services/work_order_service.py` — 6 metódus bővítése `recalculate_all()` hívással + eager loading
- `pages/work_order_list_page.py` — `_render_work_order_row()` bővítése warning/danger + animáció
- `main.py` — CSS animáció hozzáadása
- NEM kell új fájlt létrehozni

### References

- [Source: _bmad-output/planning-artifacts/epics.md — Story 3.4 acceptance criteria]
- [Source: _bmad-output/planning-artifacts/ux-design-specification.md — UX-DR9: dominófrissítés sárga villánás, danger piros csík]
- [Source: _bmad-output/planning-artifacts/ux-design-specification.md — UX-DR3: MunkaListaSor állapotok: warning/danger]
- [Source: _bmad-output/planning-artifacts/architecture.md — ARCH3: teljes újraszámítás minden becslésváltozáskor]
- [Source: asztalos_app/services/work_order_service.py — advance_phase(), revert_phase() stb.]
- [Source: asztalos_app/pages/work_order_list_page.py — _render_work_order_row() jelenlegi implementáció]

### Korábbi story tanulságok

- **Circular import kerülés:** `from services.capacity_service import recalculate_all` — a `work_order_service.py`-ban lazy import szükséges lehet (a függvényen belül), ha a `capacity_service` importálja a `work_order_service`-t
- **Session kezelés:** a `recalculate_all()` hívás MINDIG a `with get_session()` blokk UTÁN történjen (saját tranzakcióban)
- **Eager loading `.unique()`:** bővítésnél a `joinedload` után `.unique()` kötelező (SQLAlchemy 2.0)

### Review Findings

- [x] [Review][Patch] P2: Hiányzó `recalculate_all()` a `create_work_order()` után — **JAVÍTVA** [work_order_service.py]
- [x] [Review][Defer] W2: Race condition a recalculate_all-ban — egyfelhasználós desktop app, alacsony kockázat
- [x] [Review][Defer] W3: quote_deadline mező sosem kap értéket a kódból — Epic 4 scope (4-2 árajánlat)
- [x] [Review][Defer] W6: get_work_orders_by_client() hiányzó phases eager loading — Epic 2 pre-existing

## Dev Agent Record

### Agent Model Used

Claude Sonnet 4.5

### Debug Log References

### Completion Notes List

- work_order_service.py: recalculate_all() bekotve advance/revert/suspend/close/cancel/reactivate utan
- get_active_orders/get_closed_orders: joinedload(phases) hozzaadva
- work_order_list_page.py: _get_latest_planned_date() helper, warning/danger allapot, flash animacio
- main.py: @keyframes asz-flash-warning CSS animacio
- 88/88 teszt atment

### File List

- asztalos_app/services/work_order_service.py
- asztalos_app/pages/work_order_list_page.py
- asztalos_app/main.py
