# Story 3.5: Anyagbeszerzési fázis várakozási idő kezelése

Status: done

## Story

Mint Edit,
Szeretném az anyagbeszerzési fázishoz várakozási napokat megadni,
Azért hogy a rendszer reálisan számoljon az anyag megérkezéséig eltelt idővel, és ne vonja le azt a napi munkakapacitásomból.

## Acceptance Criteria

1. **Given** egy munka anyagbeszerzés fázisban van **When** a részlet panelen vagyok **Then** megjelenik egy "Várakozási napok" mező a jelenlegi `waiting_days` értékkel
2. **Given** módosítom a "Várakozási napok" mező értékét **When** a módosítás elmentődik **Then** a `waiting_days` érték elmentődik a `WorkPhase` modellben
3. **Given** a `waiting_days` módosulása után **When** a kapacitáslogika lefut **Then** a kapacitáskalkulátor a `waiting_days`-t átfolyási időként kezeli: annyi munkanappal tolja a soron következő fázis kezdetét, de nem von le napi 6 órás kapacitást
4. **Given** a `waiting_days` módosulása után **When** a befejezési dátumot nézem **Then** azonnal frissül
5. **Given** a `waiting_days` módosulása után **When** a dominófrissítés lefut **Then** az összes többi munkára is lefut

## Tasks / Subtasks

- [x] Task 1: `services/time_service.py` — `update_waiting_days()` metódus hozzáadása (AC: 2, 5)
  - [x] `update_waiting_days(work_order_id: int, waiting_days: int) -> tuple[bool, str | None]`
    - Validálja: `waiting_days >= 0`
    - Megkeresi a `WorkPhase` rekordot: `work_order_id` + `phase_name == PHASE_ANYAGBESZERZES`
    - Frissíti: `phase.waiting_days = waiting_days`
    - A tranzakció commit után: `capacity_service.recalculate_all()` hívás
  - [x] Ha a munka nem az anyagbeszerzés fázisban van → a mező akkor is szerkeszthető (előre beállítható), mert a kalkulátor mindig figyelembe veszi
- [x] Task 2: `pages/work_order_detail_page.py` — Várakozási napok mező hozzáadása (AC: 1, 4)
  - [x] Az IdőNaplóPanel szekcióban (Story 3.3 hozta létre), az aktuális fázis infó alá, ha a munkának van anyagbeszerzési fázisa:
    - `ui.number("Várakozási napok")` — `min=0`, `step=1`, `value=current_waiting_days`, `props('outlined dense')`
    - Módosításra (`on_change`): `update_waiting_days()` hívás
    - Feltétel: **mindig megjelenik** ha a munka aktív, nem csak ha éppen anyagbeszerzés fázisban van (előre tervezhető)
  - [x] A mező alatt rövid magyarázó szöveg: "Anyag megérkezéséig várt napok (nem von le munkakapacitást)"
    - `style: font-size: 12px; color: {TEXT_SECONDARY}; margin-top: 2px;`
  - [x] Sikeres módosítás után: befejezési dátum mező azonnal frissül + `on_work_updated()` callback
- [x] Task 3: A `capacity_service.recalculate_all()` anyagbeszerzési kezelés ellenőrzése (AC: 3)
  - [x] **ELLENŐRIZD** hogy a Story 3.2-ben implementált `recalculate_all()` helyesen kezeli a `waiting_days`-t:
    - Az anyagbeszerzési fázis `waiting_days` napjai munkanapokként tolják a befejezési dátumot
    - Ez az idő NEM fogyasztja a napi 6 órás kapacitást
    - Ha nem kezeli helyesen → javítani
  - [x] Ha javítás szükséges: a munka szekvenciális feldolgozásnál az anyagbeszerzési fázis `waiting_days`-ét kihagyja a kapacitás órákból, de ráadja a befejezési dátumra

## Dev Notes

### Hatókör — mit tartalmaz ez a story (és mit NEM)

**Ez a story KIZÁRÓLAG:**
- `services/time_service.py`: `update_waiting_days()` metódus hozzáadása
- `pages/work_order_detail_page.py`: Várakozási napok mező hozzáadása az IdőNaplóPanel szekcióhoz
- `capacity_service.py` anyagbeszerzési kezelés ellenőrzése és szükség esetén javítása

**NEM TARTOZIK ide:**
- Kapacitáskalkulátor alapimplementáció → **Story 3.2** (KÉSZ kell legyen!)
- Időnaplózás → **Story 3.3** (KÉSZ kell legyen! — az IdőNaplóPanel UI-t ez hozta létre)
- Dashboard → **Story 3.6**

### Függőségek

- **Story 3.2 KÉSZ kell legyen** — `recalculate_all()` metódus, anyagbeszerzési waiting_days kezelés benne kell legyen
- **Story 3.3 KÉSZ kell legyen** — az IdőNaplóPanel szekciót ez hozta létre a `work_order_detail_page.py`-ban

### Meglévő kódalap — amit HASZNÁLNI KELL

**`models/work_phase.py` — WorkPhase modell (NEM változik):**
```python
waiting_days = Column(Integer, default=0)  # Csak anyagbeszerzési fázishoz
```

**`models/work_order.py` — konstansok:**
```python
PHASE_ANYAGBESZERZES = "anyagbeszerzés"
```

**Anyagbeszerzési fázis elérése:**
```python
from models.work_order import PHASE_ANYAGBESZERZES

anyag_phase = next(
    (p for p in wo.phases if p.phase_name == PHASE_ANYAGBESZERZES), None
)
if anyag_phase:
    current_waiting = anyag_phase.waiting_days
```

**`pages/work_order_detail_page.py` — IdőNaplóPanel elhelyezés:**
A Story 3.3 által létrehozott IdőNaplóPanel szekción belül, az aktuális fázis infó után kell elhelyezni a "Várakozási napok" mezőt.

### Átfolyási idő logika (kapacitás hatás)

Az anyagbeszerzési fázis `waiting_days` értéke speciális:
- **NEM** von le napi 6 órás munkakapacitást
- **IGEN** tolja a befejezési dátumot annyi munkanappal
- Példa: egy munka 30 óra összesen + 5 waiting_days = 5 munkanap + 5 munkanap = 10 munkanap a befejezésig

A `capacity_service.recalculate_all()` már kell hogy kezelje ezt a logikát (Story 3.2 scope). Ha nem kezeli → javítani kell ebben a story-ban.

### Project Structure Notes

- `services/time_service.py` — `update_waiting_days()` metódus HOZZÁADÁSA (a meglévő `log_time` és `update_remaining_estimate` mellé)
- `pages/work_order_detail_page.py` — bővítés a meglévő IdőNaplóPanel szekcióban
- `services/capacity_service.py` — ellenőrzés, szükség esetén javítás
- NEM kell új fájlt létrehozni

### References

- [Source: _bmad-output/planning-artifacts/epics.md — Story 3.5 acceptance criteria]
- [Source: _bmad-output/planning-artifacts/architecture.md — ARCH3: capacity_service a kapacitáslogika egyetlen helye]
- [Source: _bmad-output/planning-artifacts/prd.md — FR17: várakozási idő; FR18: átfolyási idő kezelés]
- [Source: asztalos_app/models/work_phase.py — waiting_days mező]
- [Source: asztalos_app/models/work_order.py — PHASE_ANYAGBESZERZES konstans]

### Korábbi story tanulságok

- **Session lezárulás → recalculate:** a `update_waiting_days()` tranzakciója ELŐBB lezárul, UTÁNA hívódik a `recalculate_all()` — ugyanaz a minta mint a `time_service.log_time()`-ban
- **Eager loading:** a `work_order_detail_page` `get_work_order_by_id()` hívása Story 3.3-ban bővült a `phases` eager loading-gal — ez itt is elérhető

## Dev Agent Record

### Agent Model Used

Claude Sonnet 4.5

### Debug Log References

### Completion Notes List

- time_service.py: update_waiting_days() hozzaadva; validacio, PHASE_ANYAGBESZERZES keresese, recalculate_all()
- work_order_detail_page.py: Varakozasi napok mezo az IdoNaploPanelbe; on_change -> update_waiting_days + end_date frissite
- capacity_service.recalculate_all() waiting_days kezelese ellenorizve: OK (Story 3.2)
- 88/88 teszt atment

### File List

- asztalos_app/services/time_service.py
- asztalos_app/pages/work_order_detail_page.py
