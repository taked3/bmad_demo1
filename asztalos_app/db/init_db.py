from db.database import Base, engine

# Minden modult importálni KELL, hogy a Base.metadata-ba regisztrálódjanak.
# Ha ezek az importok hiányoznak, a create_all() nem hoz létre táblákat!
import models.client          # noqa: F401
import models.work_order      # noqa: F401
import models.work_phase      # noqa: F401
import models.extra_work_item  # noqa: F401


def init_db():
    """Létrehozza az összes táblát, ha még nem léteznek. Idempotens."""
    Base.metadata.create_all(bind=engine)
