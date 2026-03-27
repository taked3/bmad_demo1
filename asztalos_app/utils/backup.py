"""Biztonsági mentés modul — Story 4.5.

Az SQLite adatbázis fájlt másolja a megadott célmappába (ARCH5).
Visszatérési minta: (bool, str | None) — (sikeres, hibaüzenet).
"""
import os
import shutil
from datetime import datetime

from db.database import DB_PATH


def backup_database(destination_dir: str) -> tuple[bool, str | None]:
    """Az SQLite adatbázis fájl másolása a megadott célmappába.

    A célfájl neve: asztalos_backup_ÉÉÉÉHHNN_ÓÓPPMM.db formátumú.

    Args:
        destination_dir: A célmappa elérési útja (létező könyvtár).

    Returns:
        (True, None) siker esetén; (False, hibaüzenet) hiba esetén.
    """
    if not destination_dir or not destination_dir.strip():
        return False, "A célmappa megadása kötelező"
    dest_dir = destination_dir.strip()
    if not os.path.exists(dest_dir):
        return False, f"A megadott mappa nem létezik: {dest_dir}"
    if not os.path.isdir(dest_dir):
        return False, f"A megadott elérési út nem mappa: {dest_dir}"
    if not os.access(dest_dir, os.W_OK):
        return False, f"A mappa nem írható: {dest_dir}"
    if not os.path.exists(DB_PATH):
        return False, "Az adatbázis fájl nem található"
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"asztalos_backup_{timestamp}.db"
        dest_path = os.path.join(dest_dir, filename)
        shutil.copy2(DB_PATH, dest_path)
    except Exception as e:
        return False, str(e)
    return True, None
