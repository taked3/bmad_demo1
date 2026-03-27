# Story 3.3: Időnaplózás és hátralévő becslés módosítása

Status: done

## Story

Mint Edit,
Szeretném nap végén gyorsan rögzíteni, mennyit dolgoztam egy munkán, és frissíteni a hátralévő becsült időt,
Azért hogy a kapacitásszámítás mindig a valós állapotot tükrözze.

## Acceptance Criteria

1. **Given** egy aktív munka ki van jelölve a bal listán **When** a jobb panel (IdőNaplóPanel) betölt **Then** az "Ma eltöltött idő (óra)" mező automatikusan fókuszba kerül
2. **Given** az IdőNaplóPanel betölt **When** a hátralévő becslés mezőt nézem **Then** szerkeszthető és az aktuális `remaining_hours` értékét mutatja
3. **Given** az IdőNaplóPanel betölt **When** a befejezési dátum mezőt nézem **Then** csak olvasható, automatikusan frissül a hátralévő becslés változásakor
4. **Given** kitöltöttem az eltöltött időt **When** az Enter billentyűt vagy a "Rögzítés" gombot használom **Then** a `time_service.py` `log_time()` metódusa menti az `actual_hours` értéket és frissíti a `remaining_hours`-t
5. **Given** sikeres időrögzítés **When** a visszajelzés megjelenik **Then** "✓ Rögzítve" zöld visszajelzés jelenik meg a gomb mellett, 2 másodperc után eltűnik
6. **Given** sikeres időrögzítés **When** a bal listát nézem **Then** a munka hátralévő órája és határideje azonnal frissül
7. **Given** negatív vagy nem szám bevitel **When** az Enter-t ütöm **Then** piros keret jelenik meg az input mezőn + szöveges magyarázat: "Az időnek pozitív számnak kell lennie"

## Tasks / Subtasks

- [ ] Task 1: `services/time_service.py` — teljes implementáció (AC: 4)
  - [ ] Meglévő stub teljes lecserélése
  - [ ] `log_time(work_order_id: int, phase_name: str, hours: float) -> tuple[bool, str | None]` — időnapló bejegyzés:
    - Validálja: `hours > 0` (negatív vagy 0 → `(False, "Az időnek pozitív számnak kell lennie")`)
    - Megkeresi a `WorkPhase` rekordot `work_order_id` + `phase_name` alapján
    - Növeli: `actual_hours += hours`
    - Csökkenti: `remaining_hours = max(0, remaining_hours - hours)` (ne menjen negatívba)
    - `get_session()` context manager-rel
  - [ ] `update_remaining_estimate(work_order_id: int, phase_name: str, new_remaining: float) -> tuple[bool, str | None]` — hátralévő becslés módosítása:
    - Validálja: `new_remaining >= 0`
    - Frissíti: `remaining_hours = new_remaining`
  - [ ] Mindkét metódus után: `capacity_service.recalculate_all()` meghívása (ARCH3: minden becslésváltozáskor frissítés)
  - [ ] **FONTOS:** A `recalculate_all()` hívás a `time_service`-ben történik (ne a UI rétegben!) — de figyelj a session kezelésre: a `log_time` tranzakciója ELŐBB lezárul, UTÁNA hívódik a `recalculate_all()`
- [ ] Task 2: `pages/work_order_detail_page.py` — IdőNaplóPanel UI hozzáadása (AC: 1, 2, 3, 5, 6, 7)
  - [ ] A `_render_detail_content(wo)` függvényben, az aktív munka gombok után, új szekció: **IdőNaplóPanel**
  - [ ] Szekció fejléc: "Időnaplózás" (H2 stílus: 16px, félkövér)
  - [ ] Aktuális fázis megjelenítése: `wo.current_phase` név + `remaining_hours` / `estimated_hours`
  - [ ] `ui.number("Ma eltöltött idő (óra)")` — autofocus (`.props('autofocus')`)
    - `min=0`, `step=0.5`, `format='%.1f'`, `props('outlined dense')`
    - Enter leütésre: `on_change` → validálás + `log_time()` hívás
  - [ ] `ui.number("Hátralévő becslés (óra)")` — szerkeszthető, az aktuális `remaining_hours` értékkel töltve
    - `min=0`, `step=0.5`, `format='%.1f'`
    - Módosításra: `on_change` → `update_remaining_estimate()` hívás
  - [ ] `ui.label("Befejezési dátum")` — csak olvasható, automatikusan frissülő: a `remaining_hours` változásakor újraszámolja
  - [ ] "Rögzítés" gomb (`asz-btn-primary`) — `log_time()` hívás az eltöltött idő mezőből
  - [ ] "Fázist lép" gomb marad a meglévő helyén (Story 2.3 implementálta)
  - [ ] "✓ Rögzítve" feedback: `ui.label("✓ Rögzítve").style('color: #5A8A5A;')` — 2 másodperc után `set_visibility(False)` (`ui.timer(2.0, ...)`)
  - [ ] Hiba feedback: piros keret a mezőn (`.props(add='error')`) + hiba szöveg alatta
  - [ ] **Felfrissítés:** sikeres rögzítés után `on_work_updated()` callback hívás → a bal lista frissül
- [ ] Task 3: Billentyűzet kezelés (AC: 1, 4, 7)
  - [ ] Enter billentyű az eltöltött idő mezőn → "Rögzítés" gomb ekvivalens (validálás + mentés)
  - [ ] Autofocus az eltöltött idő mezőre panel megnyitáskori
  - [ ] Validáció: negatív szám, nem-szám, üres → piros keret + hibaüzenet

## Dev Notes

### Hatókör — mit tartalmaz ez a story (és mit NEM)

**Ez a story KIZÁRÓLAG:**
- `services/time_service.py`: teljes implementáció (meglévő stub lecserélése)
- `pages/work_order_detail_page.py`: IdőNaplóPanel UI szekció hozzáadása az aktív munka detail nézethez

**NEM TARTOZIK ide:**
- `date_utils.py` → **Story 3.1** (KÉSZ kell legyen!)
- `capacity_service.py` → **Story 3.2** (KÉSZ kell legyen! — `recalculate_all()` meghívásra kerül)
- Dominó UI visszajelzés (sárga villánás) → **Story 3.4**
- Anyagbeszerzés várakozási idő UI → **Story 3.5**
- Dashboard → **Story 3.6**

### Függőségek

- **Story 3.1 és Story 3.2 KÉSZ kell legyen** — a `time_service` hívja a `capacity_service.recalculate_all()`-t, és a befejezési dátum számítás a `date_utils`-ra épül

### Meglévő kódalap — amit HASZNÁLNI KELL

**`services/time_service.py` jelenlegi stub:**
```python
# STUB — Story 3.3 implementálja

def log_time(work_phase_id: int, hours: float) -> tuple[bool, str | None]:
    raise NotImplementedError
```
Ez TELJESEN lecserélendő — a signature is változik! Az új signature `work_order_id` + `phase_name` paramétert használ (nem work_phase_id-t).

**`pages/work_order_detail_page.py` — jelenlegi `_render_detail_content()` struktúra:**
```python
def _render_detail_content(wo):
    detail_container.clear()
    with detail_container:
        # Fejléc (leírás + ügyfél + dátum)
        # FázisBadge
        # Gombsáv (aktív: Visszalép / Fázist lép / Felfüggeszt / Lezár / Lemondott)
        # → ITT KELL AZ IdőNaplóPanel-t HOZZÁADNI (aktív munkáknál, a gombok után)
```

A gombok utáni szekciót kell bővíteni az IdőNaplóPanel-lel. **Csak aktív (`WORK_STATUS_AKTIV`) munkáknál** jelenjen meg — felfüggesztett/lezárt/lemondott munkáknál NEM.

**Aktuális fázis hátralévő órájának lekérdezése:**
A `wo.phases` lista tartalmazza az összes fázist; az aktuális fázis `wo.current_phase` alapján szűrhető:
```python
current_phase_obj = next(
    (p for p in wo.phases if p.phase_name == wo.current_phase), None
)
remaining = current_phase_obj.remaining_hours if current_phase_obj else 0.0
```

**FIGYELMEZTETÉS — eager loading szükséges!**
A `get_work_order_by_id()` jelenleg csak `joinedload(WorkOrder.client)`-et használ. Az IdőNaplóPanel-hez szükség van a `phases` relationship eager loading-jára is!
→ **Bővítendő:** `get_work_order_by_id()` function-ben: `.options(joinedload(WorkOrder.client), joinedload(WorkOrder.phases))`

### UX követelmények (UX-DR5)

Az IdőNaplóPanel UX specifikáció:
- **Elhelyezés:** jobb panel, aktív munka részletei alatt
- **Autofókusz:** "Ma eltöltött idő (óra)" mezőre
- **Mezők:**
  - "Ma eltöltött idő (óra)" — szerkeszthető szám mező
  - "Hátralévő becslés (óra)" — szerkeszthető, aktuális remaining_hours
  - "Befejezési dátum" — csak olvasható, automatikusan frissülő
- **Gombok:** "Rögzítés" (primary) — a "Fázist lép" gomb megmarad a jelenlegi helyén
- **Visszajelzés:** "✓ Rögzítve" zöld (2mp eltűnik); hiba: piros keret + szöveg
- **Stílus:** Design token konzisztens — `ACCENT`, `TEXT_PRIMARY`, `TEXT_SECONDARY`, stb.

### Implementációs minta

**`time_service.py`:**
```python
from db.database import get_session
from models.work_order import WorkOrder, WORK_STATUS_AKTIV
from models.work_phase import WorkPhase
from services.capacity_service import recalculate_all


def log_time(work_order_id: int, phase_name: str, hours: float) -> tuple[bool, str | None]:
    if hours <= 0:
        return False, "Az időnek pozitív számnak kell lennie"
    try:
        with get_session() as session:
            wo = session.get(WorkOrder, work_order_id)
            if wo is None:
                return False, "A munka nem található"
            if wo.status != WORK_STATUS_AKTIV:
                return False, "A munka nem aktív"
            phase = next(
                (p for p in wo.phases if p.phase_name == phase_name), None
            )
            if phase is None:
                return False, "A fázis nem található"
            phase.actual_hours += hours
            phase.remaining_hours = max(0.0, phase.remaining_hours - hours)
        # Session lezárult → recalculate_all() külön tranzakcióban
        recalculate_all()
        return True, None
    except Exception as e:
        return False, str(e)
```

**"✓ Rögzítve" NiceGUI feedback minta:**
```python
feedback_label = ui.label('✓ Rögzítve').style('color: #5A8A5A; font-size: 13px;')
feedback_label.set_visibility(False)

def _show_feedback():
    feedback_label.set_visibility(True)
    ui.timer(2.0, lambda: feedback_label.set_visibility(False), once=True)
```

### Project Structure Notes

- `services/time_service.py` — meglévő stub, TELJESEN felülírandó
- `pages/work_order_detail_page.py` — bővítendő (IdőNaplóPanel szekció hozzáadása aktív munkáknál)
- `services/work_order_service.py` — `get_work_order_by_id()` bővítése `joinedload(WorkOrder.phases)`-zel
- NEM kell új fájlt létrehozni

### References

- [Source: _bmad-output/planning-artifacts/epics.md — Story 3.3 acceptance criteria]
- [Source: _bmad-output/planning-artifacts/ux-design-specification.md — UX-DR5: IdőNaplóPanel specifikáció]
- [Source: _bmad-output/planning-artifacts/ux-design-specification.md — UX-DR9: "✓ Rögzítve" visszajelzés minta]
- [Source: _bmad-output/planning-artifacts/architecture.md — ARCH3: kapacitás teljes újraszámítás; ARCH4: (bool, str|None) minta]
- [Source: asztalos_app/services/time_service.py — meglévő stub]
- [Source: asztalos_app/pages/work_order_detail_page.py — _render_detail_content() struktúra]
- [Source: asztalos_app/services/work_order_service.py — get_work_order_by_id() — eager loading bővítés szükséges]

### Korábbi story tanulságok

- **Eager loading bővítés szükséges:** a `get_work_order_by_id()` jelenleg csak a `client`-et loadolja; a `phases`-t is hozzá kell adni (azonos deferred-work.md tanulság)
- **Session kezelés:** a `log_time()` tranzakciója lezárul a `with get_session()` blokk végén, UTÁNA hívódik a `recalculate_all()` (külön tranzakció) — ez biztonságos
- **NiceGUI timer:** `ui.timer(2.0, callback, once=True)` — egyszer lefutó időzítő a feedback elrejtéséhez
- **PHASE_ORDER importálás:** ne duplikáld a fázis neveket — importáld a `work_order.py`-ból

### Review Findings

- [x] [Review][Defer] D1: Befejezési dátum az IdőNaplóPanelben helyi kalkulációval számol, nem a teljes kapacitás dominó-ütemezés szerint — deferred, későbbi UX finómítás
- [x] [Review][Defer] D2: DB-írás minden `on_change` eseményre a hátralévő becslés mezőn — deferred, NiceGUI number viselkedés elfogadható egyfelhasználós app-ban
- [x] [Review][Patch] P1: Hiányzó `on_work_updated()` callback a `_on_remaining_change()`-ben — **JAVÍTVA** [work_order_detail_page.py]
- [x] [Review][Defer] W1: Bare exception handler a query függvényekben — pre-existing minta Epic 2-ből
- [x] [Review][Defer] W5: recalculate_all() hibák csendben elnyelve (try/except pass) — naplózás hiányzik, rendszerszintű fejlesztés

## Dev Agent Record

### Agent Model Used

Claude Sonnet 4.5

### Debug Log References

### Completion Notes List

- `services/time_service.py` — stub teljesen lecserélve; `log_time()` + `update_remaining_estimate()`, mindkettő `recalculate_all()`-t hív session után
- `services/work_order_service.py` — `get_work_order_by_id()` bővítve `joinedload(WorkOrder.phases)`-zel
- `pages/work_order_detail_page.py` — IdőNaplóPanel hozzáadva; autofocus, Enter-kezelés, ✓ visszajelzés timer-rel, hiba feedback
- 88/88 teszt átment, nincs regresszió

### File List

- asztalos_app/services/time_service.py
- asztalos_app/services/work_order_service.py
- asztalos_app/pages/work_order_detail_page.py
