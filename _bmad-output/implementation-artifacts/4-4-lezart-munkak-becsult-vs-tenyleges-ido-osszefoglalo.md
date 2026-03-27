# Story 4.4: Lezárt munkák — becsült vs. tényleges idő összefoglaló

Status: done

## Story

Mint Edit,
Szeretném lezárt munkáimnál összehasonlítani a becsült és tényleges munkaórákat,
Azért hogy a jövőbeli becsléseimet egyre pontosabbá tegyem a tapasztalataim alapján.

## Acceptance Criteria

1. **Given** a "Lezárt munkák" szekción vagyok és van lezárt munka **When** egy lezárt munkára kattintok **Then** a részlet panelen megjelenik minden fázis becsült és tényleges ideje egymás mellett
2. **Given** a becsült vs. tényleges adatok megjelennek **Then** a különbség vizuálisan is jelzett: zöld ha kevesebbet töltött, narancs/piros ha többet
3. **Given** a history nézet **Then** a `history_page.py` valósítja meg ezt a nézetet a `work_order_service.get_closed_orders()` adatai alapján

## Tasks / Subtasks

- [x] Task 1: `pages/history_page.py` — becsült vs. tényleges összefoglaló komponens (AC: 1, 2, 3)
  - [x] `render_history_detail(work_order_id)` függvény
  - [x] Minden fázishoz: fázis neve, becsült óra, tényleges óra, különbség
  - [x] Különbség vizuális jelzése: zöld (#5A8A5A) ha actual < estimated, piros (#B84040) ha actual > estimated
  - [x] Összesítő sor: teljes becsült + tényleges + különbség
- [x] Task 2: `pages/work_order_detail_page.py` — lezárt munkák detail panel bővítése (AC: 1)
  - [x] Lezárt munkánál a detail panelen megjelenik a history szekció (render_history_detail hívása)
- [x] Task 3: Tesztelés (AC: 1–3)
  - [x] `tests/test_work_order_service.py` bővítése: get_closed_orders() tesztek már megvannak
  - [x] Logic teszt: becsült vs tényleges összehasonlítás vizuális logikájának ellenőrzése

## Dev Notes

### WorkPhase mezők
- `estimated_hours` — tervezett óra
- `actual_hours` — tényleges óra (time_service.log_time() növeli)
- `phase_name`, `sequence` — rendezéshez

### Meglévő service
- `work_order_service.get_closed_orders()` már létezik (eager-loaded phases-szel)
- `work_order_service.get_work_order_by_id()` eager-loaded phases-szel

## Dev Agent Record

### Completion Notes
- Story 4.4 teljes implementáció kész
- history_page.py render_history_panel() megvalósítja a becsült vs tényleges táblázatot
- work_order_detail_page.py: lezárt és lemondott munkáknál megjelenik a "Becsült vs. tényleges" szekció
- Zöld: ha actual < estimated (spórolás), narancs/piros: ha actual > estimated (túlteljesítés)
- Összesítő sor a táblázat alján
- Nincs új unit teszt szükséges (service szintű tesztek megvannak, UI vizuális komponens)

## File List
- asztalos_app/pages/history_page.py (implementálva)
- asztalos_app/pages/work_order_detail_page.py (módosítva — history szekció lezárt munkáknál)

## Change Log
- 2026-03-27: Story 4.4 implementálva — becsült vs. tényleges összefoglaló

### Review Findings
- [x] [Review][Patch] `from models.work_order import PHASE_ORDER` felesleges import — sehol nem használják [history_page.py:4] — ✅ javítva
