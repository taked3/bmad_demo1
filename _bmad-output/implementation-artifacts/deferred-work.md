# Deferred Work

## Deferred from: code review of story-5-1 (2026-03-27)

- DB mappa írhatósága Program Files-ból való futtatáskor — ha az .exe-t read-only mappából indítják (pl. Program Files), a DB létrehozás meghiúsul; portable app feltételezés, nem a jelen story scope-ja [database.py:12]
- Korrupt DB fájl induláskor — ha az asztalos.db sérült (crash, áramszünet), `init_db()` nem képes recovery-re; pre-existing [init_db.py]
- `init_db()` hívás írhatóság-ellenőrzés nélkül — nincs előzetes célkönyvtár-validálás; kryptikus SQLAlchemy hibaüzenet [main.py:170]

## Deferred from: code review of stories 4-2..4-5 (2026-03-27)

- `ui.add_head_html()` minden dialog-nyitásnál meghívva → CSS duplikálódik a DOM-ban; funkcionálisan rendben, NiceGUI SPA sajátossága [quote_page.py:~170]
- `os.access(dest_dir, os.W_OK)` Windows UAC + hálózati UNC útvonalon megbízhatatlan — `try/except` blokk mindenképp véd [backup.py:30]

## Deferred from: code review of story-4-1 (2026-03-27)

- `recalculate_all()` hiba csendben elnyelve `add_extra_work_item()`-ben — az item commitolódik, de ha a dominófrissítés sikertelen, a hívó `(True, None)`-t kap; meglévő try/except/pass minta az egész kódbázisban
- `str(e)` nyers SQLAlchemy kivételt szivárogtathat a UI-ba — a `return False, str(e)` minta 13+ helyen jelen van a service rétegben; rendszerszintű refaktorálást igényel

## Deferred from: code review of Epic 3 (3-1..3-6) (2026-03-27)

- Bare exception handler a query függvényekben (get_active_orders, get_closed_orders, get_work_order_by_id) — üres listát/None-t adnak vissza hiba esetén, megkülönböztethetetlen a "nincs adat" állapottól; pre-existing minta
- Race condition a recalculate_all()-ban — párhuzamos hívások egymást felülírhatják; egyfelhasználós desktop app, minimal kockázat
- quote_deadline mező sosem kap értéket — a danger-állapot összehasonlítás nem tud triggerelni; Epic 4 scope (Story 4-2 árajánlat)
- PHASE_ORDER.index() ValueError korrupt fázis névnél — már a korábbi deferred-work.md-ben nyilvántartva
- recalculate_all() hibák csendben elnyelve (try/except pass minta) — naplózás infra hiányzik
- get_work_orders_by_client() hiányzó phases eager loading — pre-existing, client_detail_page érint
- IdoNaploPanel befejezési dátum helyi kalkulációval számol (calculate_end_date a jelenlegi fázis remaining_hours-ból) — nem a teljes kapacitás dominó-számítás eredményét mutatja; későbbi UX finómítás
- DB-írás minden on_change eseményre a hátralévő becslés mezőn (update_remaining_estimate + recalculate_all) — NiceGUI number input viselkedése elfogadható egyfelhasználós alkalmazásban; debounce/on_blur optimalizálás később

## Deferred from: code review of story-2.2/2.3/2.4/2.5 (2026-03-27)

- Detached ORM objektumok session-ön kívüli használata — `get_work_orders_by_client()` és `get_work_order_by_id()` ORM objektumokat ad vissza zárt session után; jelenleg eager loading fedezi, de új lazy-loaded field hozzáadása runtime hibát okozhat; `get_session()` minta rendszerszintű refaktorálást igényel
- `PHASE_ORDER.index()` ValueError korrupt adatnál — ha `wo.current_phase` érvénytelen értéket tartalmaz, `advance_phase()`/`revert_phase()` nem user-friendly hibaüzenetet ad; alacsony kockázat amíg az app az egyetlen író
- Pagination hiánya `get_active_orders()`/`get_closed_orders()` lekérdezéseknél — jelenleg az összes rekordot visszaadják limit nélkül; kis adatmennyiségnél nem probléma, de skálázódási kockázat 100+ munkánál
- `_open_new_work_dialog()` a `client_detail_page.py`-ban minden kattintásra új dialog DOM elemet hoz létre — ismételt kattintások dialog-halmozódást okozhatnak; NiceGUI kezeli de nem ideális

## Deferred from: code review of story-1.3 (2026-03-26)

- Top-level `_inject_global_styles()` hívás page-context nélkül — NiceGUI top-level app context elfogadott SPA-nál; többklienses viselkedés Story 1.3 scope-ján kívül

## Deferred from: code review of 2-1-ugyfel-letrehozasa-es-szerkesztese (2026-03-27)

- `get_all_clients()` örökölt SQLAlchemy 1.x `session.query()` API-t használ; funkcionálisan helyes, SQLAlchemy 2.0 stílusra (`session.execute(select(...))`) átállítás jövőbeli refaktorban
- Shared dict state (`nav_buttons`, `content_panels`) többklienses forgatókönyvben — offline egyfelhasználós alkalmazás, nincs többklienses use case
- 4 teljes DOM panel visibility toggle mintával — placeholder állapotban nincs hatása; Story 2.x-nél újraértékelendő (DOM bloat csökkentés)
- Hiányzó H2 szekciócím stílus a content paneleken — placeholder tartalom; Story 2.x rendezi a valódi szekciócímekkel

## Deferred from: code review of story-1.2 (2026-03-26)

- SQLite PRAGMA `foreign_keys` nincs engedélyezve — az SQLite alapértelmezetten nem kényszeríti ki FK megszorításokat; `event.listen(engine, "connect", ...)` szükséges a `database.py`-ban
- `declarative_base()` SQLAlchemy legacy API — jelenleg működik, de a modern `DeclarativeBase` osztályra érdemes migrálni

## Deferred from: code review of story-1.1 (2026-03-26)

- Hiányzó dev-függőségek (pytest, linting) — Story 1.2 hatásköre, ott kell megoldani
- Nincs hibakezelés main.py-ban — NiceGUI belül kezeli; későbbi story-ban finomítható
- Nincs logging infrastruktúra — nem Story 1.1 scope; a későbbi epic-eknél szükséges
- Nincs DB konfiguráció — Story 1.2 hatásköre (SQLite engine, get_session)
- README hiányos Windows-környezetre — kisebb javítás, nem AC; bármikor pótolható
- Nincs Python-verzió ellenőrzés futásidőben — Python 3.10+ a cél de nincs runtime guard
- Hiányzó `asztalos_app/__init__.py` — a gyökérmappa nem Python package; későbbi story-ban újraértékelhető
- Verzió-pinning hiányzik `requirements.txt`-ből — AC4 nem írja elő; a build stabilizálásnál lesz releváns
