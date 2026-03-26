# Deferred Work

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
