# Story 4.1: Pótmunka hozzáadása meglévő munkához

Status: done

## Story

Mint Edit,
Szeretném meglévő munkához pótmunka-tételeket hozzáadni,
Azért hogy az előre nem látott extra munkák bekerüljenek a kapacitásszámításba és ne csússzon el a többi munka határideje észrevétlenül.

## Acceptance Criteria

1. **Given** egy aktív munka részlet panelje nyitva van **When** a "+ Pótmunka" gombra kattintok **Then** egy beviteli mező jelenik meg: pótmunka leírása és becsült ideje (óra, float)
2. **Given** a pótmunka beviteli mezőt kitöltöttem **When** mentés után **Then** a pótmunka megjelenik a munka részletei között tételként (leírás + becsült óra + létrehozás dátuma)
3. **Given** a pótmunka mentésre került **When** a `work_order_service.py` `add_extra_work_item()` metódusa lefut **Then** az `ExtraWorkItem` SQLAlchemy modell rekordja mentésre kerül és az adott munka kapacitás-összesítése növekszik
4. **Given** a pótmunka mentése sikeres **When** a dominófrissítés (`capacity_service.recalculate_all()`) automatikusan lefut **Then** az összes aktív munka tervezett befejezési dátuma újraszámolódik
5. **Given** a pótmunka mentése és dominófrissítés megtörtént **When** a bal listát nézem **Then** a munka hátralévő órája és határideje azonnal frissül
6. **Given** üres leírást vagy nem-pozitív órát adtam meg **When** mentést kísérlek meg **Then** hibajelzés jelenik meg (piros keret + szöveges magyarázat), a pótmunka nem mentődik

## Tasks / Subtasks

- [ ] Task 1: `work_order_service.py` — `add_extra_work_item()` metódus implementálása (AC: 3, 4, 6)
  - [ ] Metódus aláírás: `add_extra_work_item(work_order_id: int, description: str, hours: float) -> tuple[bool, str | None]`
  - [ ] Validáció: munka létezik-e, munka aktív státuszú-e, leírás nem üres, óra pozitív (>0)
  - [ ] `ExtraWorkItem` rekord létrehozása és mentése session-ben
  - [ ] `recalculate_all()` hívása sikeres mentés után (meglévő minta: try-except blokk)
  - [ ] Import: `from models.extra_work_item import ExtraWorkItem`
- [ ] Task 2: `capacity_service.py` — pótmunkák bevonása a kapacitásszámításba (AC: 4)
  - [ ] `_get_active_works_with_phases()` bővítése: `joinedload(WorkOrder.extra_items)` hozzáadása
  - [ ] `recalculate_all()` bővítése: `wo_remaining` kiszámításánál az `extra_items` óráinak hozzáadása
  - [ ] `get_total_remaining_hours()` bővítése: `extra_items` órák hozzáadása az összeghez
  - [ ] `calculate_earliest_start()` bővítése: `extra_items` órák hozzáadása a `total_hours`-höz
- [ ] Task 3: `pages/work_order_detail_page.py` — Pótmunka szekció az aktív munka jobb panelén (AC: 1, 2, 5, 6)
  - [ ] A `_render_detail_content()` bővítése az IdőNaplóPanel UTÁN, de a gombok felett: "Pótmunkák" szekció
  - [ ] Meglévő pótmunkák listázása: leírás, becsült óra, létrehozás dátuma soronként
  - [ ] "+ Pótmunka" gomb, kattintásra inline beviteli mezők jelennek meg (leírás + óra)
  - [ ] Validáció a UI-ban: üres leírás → piros keret + "A leírás megadása kötelező"; nem-pozitív óra → piros keret + "Az időnek pozitív számnak kell lennie"
  - [ ] Sikeres mentés: "✓ Rögzítve" visszajelzés (2mp), mezők ürülnek, pótmunka lista frissül
  - [ ] `on_work_updated()` callback hívása a bal lista és dashboard frissítéséhez
- [ ] Task 4: `get_work_order_by_id()` bővítése extra_items eager loadinggal (AC: 2)
  - [ ] `work_order_service.py` `get_work_order_by_id()`: `joinedload(WorkOrder.extra_items)` hozzáadása az options-höz
- [ ] Task 5: Tesztelés — unit teszt és manuális validáció (AC: 1–6)
  - [ ] `tests/test_work_order_service.py` bővítése: `add_extra_work_item()` tesztek (sikeres hozzáadás, validációs hibák, nem létező munka, nem aktív munka)
  - [ ] `tests/test_capacity_service.py` bővítése: pótmunkás kapacitásszámítás tesztelése
  - [ ] Manuális teszt: bal lista hátralévő óra megjelenítés frissülése pótmunka hozzáadása után
  - [ ] Regresszió: meglévő 88 teszt zöld marad

## Dev Notes

### Hatókör — mit tartalmaz ez a story (és mit NEM)

**Ez a story KIZÁRÓLAG:**
- `services/work_order_service.py`: új `add_extra_work_item()` metódus + `get_work_order_by_id()` bővítése
- `services/capacity_service.py`: pótmunka órák beépítése a kapacitásszámításba (recalculate_all, get_total_remaining_hours, calculate_earliest_start)
- `pages/work_order_detail_page.py`: pótmunka szekció az aktív munka részlet panelén

**NEM TARTOZIK ide:**
- ExtraWorkItem modell létrehozása → **KÉSZ** (Epic 1.2 létrehozta, `models/extra_work_item.py` már létezik)
- WorkOrder.extra_items relationship → **KÉSZ** (`models/work_order.py` már tartalmazza)
- Árajánlat → **Story 4.2**
- Dashboard KapacitásBanner → **Story 3.6** (KÉSZ — automatikusan frissül az `on_work_updated` callbacken keresztül)

### Meglévő kódalap — amit HASZNÁLNI KELL (NE hozz létre újat!)

**`models/extra_work_item.py` — MÁR LÉTEZIK:**
```python
class ExtraWorkItem(Base):
    __tablename__ = "extra_work_item"
    id = Column(Integer, primary_key=True, autoincrement=True)
    work_order_id = Column(Integer, ForeignKey("work_order.id"), nullable=False)
    description = Column(String(500), nullable=False)
    hours = Column(Float, nullable=False)  # ÓRA egységben
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    work_order = relationship("WorkOrder", back_populates="extra_items")
```
**FONTOS:** A mező neve `hours` (nem `estimated_hours`). Használj `hours`-t mindenhol.

**`models/work_order.py` — relationship MÁR LÉTEZIK:**
```python
extra_items = relationship(
    "ExtraWorkItem", back_populates="work_order", cascade="all, delete-orphan"
)
```

**Service minta — kövesd pontosan:**
```python
def add_extra_work_item(work_order_id: int, description: str, hours: float) -> tuple[bool, str | None]:
    if not description or not description.strip():
        return False, "A leírás megadása kötelező"
    if hours is None or hours <= 0:
        return False, "Az időnek pozitív számnak kell lennie"
    try:
        with get_session() as session:
            wo = session.get(WorkOrder, work_order_id)
            if wo is None:
                return False, "A munka nem található"
            if wo.status != WORK_STATUS_AKTIV:
                return False, "A munka nem aktív"
            item = ExtraWorkItem(
                work_order_id=work_order_id,
                description=description.strip(),
                hours=float(hours),
            )
            session.add(item)
    except Exception as e:
        return False, str(e)
    try:
        recalculate_all()
    except Exception:
        pass
    return True, None
```

**Kapacitás service bővítés — `recalculate_all()`:**
A jelenlegi logika csak a fázisok `remaining_hours`-t összesíti. A pótmunkák óráit is hozzá kell adni a `wo_remaining` értékhez:
```python
# A jelenlegi sor UTÁN:
#   wo_remaining += phase.remaining_hours or 0.0
# Hozzáadandó a fázis-ciklus UTÁN:
for item in wo.extra_items:
    wo_remaining += item.hours or 0.0
```
**KRITIKUS:** Ugyanezt a mintát kell alkalmazni a `get_total_remaining_hours()` és `calculate_earliest_start()` függvényekben is! Mindhárom helyen az `extra_items` órákat hozzá kell adni.

**`_get_active_works_with_phases()` bővítése — extra_items eager loading:**
```python
stmt = (
    select(WorkOrder)
    .options(joinedload(WorkOrder.phases), joinedload(WorkOrder.extra_items))
    .where(WorkOrder.status == WORK_STATUS_AKTIV)
    .order_by(WorkOrder.created_at.asc())
)
```

**`get_work_order_by_id()` bővítése — extra_items eager loading:**
```python
stmt = (
    select(WorkOrder)
    .options(
        joinedload(WorkOrder.client),
        joinedload(WorkOrder.phases),
        joinedload(WorkOrder.extra_items),
    )
    .where(WorkOrder.id == work_order_id)
)
```

### UI implementáció — Pótmunka szekció a detail panelen

A `_render_detail_content()` metódusban, az aktív munka IdőNaplóPanel UTÁN, új szekció:

**Elhelyezés:** A `WORK_STATUS_AKTIV` blokkban, az IdőNaplóPanel (Időnaplózás szekció) alatt, de a felfüggeszt/lezár/lemondott gombok felett.

**Vizuális specifikáció:**
- Szekció fejléc: "Pótmunkák" — `font-size: 16px; font-weight: 700; color: {TEXT_PRIMARY};`
- Elválasztó: `border-top: 1px solid {BORDER}; padding-top: 16px; margin-top: 16px;`
- Meglévő pótmunkák listája: soronként leírás + óra + dátum
  - Leírás: `font-size: 14px; color: {TEXT_PRIMARY};`
  - Óra: `font-size: 13px; color: {TEXT_SECONDARY};` formátum: `X.X óra`
  - Dátum: `font-size: 13px; color: {TEXT_SECONDARY};` formátum: `YYYY. MM. DD.`
- Ha nincs pótmunka: "Még nincs pótmunka rögzítve." szöveg, `#7A6B5E`
- "+ Pótmunka" gomb: másodlagos stílus (outline, barna keret)
- Beviteli mezők (kattintásra megjelennek):
  - Leírás: `ui.input('Pótmunka leírása').props('outlined dense')` — max-width: 100%
  - Becsült idő: `ui.number('Becsült idő (óra)', min=0, step=0.5, format='%.1f').props('outlined dense')` — max-width: 240px
  - Mentés gomb: "Hozzáadás" — elsődleges stílus
  - Mégsem gomb: "Mégsem" — flat stílus
- Validáció: meglévő minta — piros keret az input-on + szöveges hibaüzenet label
- Sikeres mentés visszajelzés: "✓ Rögzítve" zöld szöveg, 2mp után eltűnik (meglévő minta)

**Callback lánc:**
Sikeres mentés után:
1. Pótmunka szekció újrarenderelése (a teljes detail panel `_refresh()` hívásával)
2. `on_work_updated()` callback hívása → bal lista frissül + dashboard frissül

### Design tokenek (használd a meglévőeket!)

```python
ACCENT = '#7C5C3E'
SURFACE = '#FFFFFF'
BORDER = '#E8E0D5'
TEXT_PRIMARY = '#2C2420'
TEXT_SECONDARY = '#7A6B5E'
```

### Architektúra szabályok — KÖTELEZŐ

- **ARCH2:** SQLAlchemy ORM session-alapú tranzakciókezelés — `with get_session() as session:`
- **ARCH3:** Kapacitáslogika KIZÁRÓLAG `capacity_service.py`-ban él — a `work_order_service` csak hívja a `recalculate_all()`-t
- **ARCH4:** Service visszatérési érték: `(bool, str | None)` minden mutáló metódusnál
- **ARCH6:** Időértékek óra (float) egységben
- **ARCH8:** Unit tesztek bővítése

### Tesztelési útmutató

**`tests/test_work_order_service.py` bővítési minta:**
```python
def test_add_extra_work_item_success():
    # Előfeltétel: ügyfél + aktív munka létrehozása
    ok, err = add_extra_work_item(work_order_id, "Extra polcolás", 3.5)
    assert ok is True
    assert err is None

def test_add_extra_work_item_empty_description():
    ok, err = add_extra_work_item(work_order_id, "", 2.0)
    assert ok is False
    assert err is not None

def test_add_extra_work_item_negative_hours():
    ok, err = add_extra_work_item(work_order_id, "Leírás", -1.0)
    assert ok is False

def test_add_extra_work_item_nonexistent_work():
    ok, err = add_extra_work_item(99999, "Leírás", 2.0)
    assert ok is False

def test_add_extra_work_item_non_active_work():
    # Előfeltétel: munka felfüggesztése
    ok, err = add_extra_work_item(suspended_work_id, "Leírás", 2.0)
    assert ok is False
```

**`tests/test_capacity_service.py` bővítési minta:**
```python
def test_recalculate_with_extra_items():
    # Létrehozás: aktív munka + pótmunka hozzáadása
    # Ellenőrzés: a kapacitásszámítás figyelembe veszi a pótmunka óráit
    # A remaining_hours + extra_items.hours összege adja a teljes kapacitást
```

### Project Structure Notes

- `services/work_order_service.py` — meglévő fájl, új metódus hozzáadása + import bővítés
- `services/capacity_service.py` — meglévő fájl, 3 függvény bővítése + eager loading kiegészítés
- `pages/work_order_detail_page.py` — meglévő fájl, `_render_detail_content()` bővítése
- NEM kell új fájlt létrehozni — minden érintett modul már létezik

### References

- [Source: _bmad-output/planning-artifacts/epics.md — Story 4.1 acceptance criteria]
- [Source: _bmad-output/planning-artifacts/prd.md — FR19: pótmunka hozzáadása; FR20: kapacitás növekedés; FR21: dominófrissítés]
- [Source: _bmad-output/planning-artifacts/architecture.md — ARCH2: session kezelés; ARCH3: capacity_service egyedüli kapacitáslogika; ARCH4: (bool, str) visszatérés; ARCH6: óra egység]
- [Source: _bmad-output/planning-artifacts/ux-design-specification.md — UX visszajelzési minták: "✓ Rögzítve" 2mp; piros keret hibajelzés]
- [Source: asztalos_app/models/extra_work_item.py — ExtraWorkItem modell (MÁR LÉTEZIK)]
- [Source: asztalos_app/models/work_order.py — WorkOrder.extra_items relationship (MÁR LÉTEZIK)]
- [Source: asztalos_app/services/work_order_service.py — meglévő service minták és recalculate_all() hívás]
- [Source: asztalos_app/services/capacity_service.py — recalculate_all(), get_total_remaining_hours(), calculate_earliest_start()]
- [Source: asztalos_app/pages/work_order_detail_page.py — IdőNaplóPanel és _render_detail_content() struktúra]
- [Source: _bmad-output/implementation-artifacts/3-6-dashboard-fonezet-kapacitasbanner-es-csuszasjelzes.md — korábbi story tanulságok: callback chain, eager loading]

### Korábbi story tanulságok (Story 3.6-ból)

- **Callback chain:** Minden módosítás utáni `on_work_updated()` hívás KÖTELEZŐ — ez frissíti a bal listát ÉS a dashboardot egyszerre
- **Eager loading:** A `get_work_order_by_id()` és `_get_active_works_with_phases()` eager loadingjai fontosak — session-ön kívüli hozzáférés lazy load nélkül hibát okoz
- **`_refresh()` használata:** A detail panel frissítéséhez a `_refresh()` belső függvényt kell hívni, ami újrahívja a `_show_work_order()`-t — ez biztosítja a teljes újrarenderelést
- **Visibility toggle:** A `set_visibility(True/False)` minta a pótmunka beviteli mezők megjelenítésére/elrejtésére is használható

## Dev Agent Record

### Review Findings

- [x] [Review][Patch] "✓ Rögzítve" feedback láthatatlan — az `extra_feedback_label` az `add_form_container`-en belül van, ami mentés után `set_visibility(False)`-ra állítódik; a label kikerl a rejtett konténerbe [work_order_detail_page.py:434,462]
- [x] [Review][Patch] Feedback label nem tisztul a form újranyitásakor — `_toggle_add_form()` nem hívja `extra_feedback_label.set_visibility(False)`-t [work_order_detail_page.py:437]
- [x] [Review][Patch] Teszt magic string `"függőén"` a `WORK_STATUS_FELFUGGESZTETT` konstans helyett [test_work_order_service.py:508]
- [x] [Review][Defer] `recalculate_all()` hiba csendben elnyelve — meglévő try/except/pass minta [work_order_service.py:363-365] — deferred, pre-existing
- [x] [Review][Defer] `str(e)` nyers kivétel-szöveget szivárogtat UI-ba — 13+ előfordulás a service rétegben [work_order_service.py:362] — deferred, pre-existing

### Agent Model Used

Claude Sonnet 4.6

### Debug Log References

### Completion Notes List

- **Task 1 + 4:** `work_order_service.py` — `from models.extra_work_item import ExtraWorkItem` import hozzáadva; `add_extra_work_item()` metódus implementálva (validáció: üres leírás, nem-pozitív óra, nem létező munka, nem aktív státusz); `get_work_order_by_id()` bővítve `joinedload(WorkOrder.extra_items)`-szel
- **Task 2:** `capacity_service.py` — `_get_active_works_with_phases()` eager-loadolása kiegészítve `joinedload(WorkOrder.extra_items)`-szel; `get_total_remaining_hours()`, `calculate_earliest_start()`, `recalculate_all()` mind bővítve a pótmunkák óráinak hozzászámításával
- **Task 3:** `work_order_detail_page.py` — `add_extra_work_item` import hozzáadva; Pótmunkák szekció implementálva az aktív munka detail panelén az IdőNaplóPanel után: meglévő pótmunkák listája, üres állapot, "+ Pótmunka" gomb, inline bevíteli űrlap validációval, "Hozzáadás"/"Mégsem" gombokkal, "✓ Rögzítve" visszajelzéssel
- **Task 5:** 11 új teszt a `TestAddExtraWorkItem` osztályban (`test_work_order_service.py`); 5 új teszt a `TestExtraItemsInCapacity` osztályban (`test_capacity_service.py`); összesen 104/104 teszt átment (88 régi + 16 új)

### File List

- asztalos_app/services/work_order_service.py
- asztalos_app/services/capacity_service.py
- asztalos_app/pages/work_order_detail_page.py
- asztalos_app/tests/test_work_order_service.py
- asztalos_app/tests/test_capacity_service.py
