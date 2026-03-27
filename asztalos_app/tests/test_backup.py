"""Unit tesztek — Story 4.5: utils/backup.py backup_database()."""
import os
import tempfile
import pytest


class TestBackupDatabase:
    def test_backup_success(self, tmp_path):
        """Sikeres mentés: a fájl létrejön a célmappában."""
        from utils.backup import backup_database
        from db.database import DB_PATH

        # Csak ha az adatbázis fájl létezik
        if not os.path.exists(DB_PATH):
            pytest.skip("Adatbázis fájl nem létezik")

        ok, err = backup_database(str(tmp_path))
        assert ok is True
        assert err is None

        # Ellenőrizzük, hogy létrejött a backup fájl
        files = list(tmp_path.iterdir())
        assert len(files) == 1
        assert files[0].name.startswith("asztalos_backup_")
        assert files[0].suffix == ".db"

    def test_backup_empty_path(self, tmp_path):
        """Üres útvonal: hibát ad vissza."""
        from utils.backup import backup_database

        ok, err = backup_database("")
        assert ok is False
        assert err is not None

    def test_backup_nonexistent_dir(self):
        """Nem létező mappa: hibát ad vissza."""
        from utils.backup import backup_database

        ok, err = backup_database(r"C:\NemLetezikEzAMappa_XYZ_12345")
        assert ok is False
        assert err is not None
        assert "nem létezik" in (err or "").lower()

    def test_backup_not_a_dir(self, tmp_path):
        """Fájl elérési út átadva (nem mappa): hibát ad vissza."""
        from utils.backup import backup_database

        # Létrehozunk egy fájlt és azt adjuk át mappának
        f = tmp_path / "testfile.txt"
        f.write_text("test")
        ok, err = backup_database(str(f))
        assert ok is False
        assert err is not None
