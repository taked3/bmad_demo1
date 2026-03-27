import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from unittest.mock import patch

from db.database import Base
import models.client         # noqa: F401
import models.work_order     # noqa: F401
import models.work_phase     # noqa: F401
import models.extra_work_item  # noqa: F401


@pytest.fixture
def test_session():
    """In-memory SQLite session — minden tesztnél friss, izolált adatbázis."""
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    TestSession = sessionmaker(bind=engine)
    session = TestSession()
    yield session
    session.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def mock_session(test_session):
    """Monkey-patch get_session to use in-memory test session."""
    from contextlib import contextmanager

    @contextmanager
    def _get_test_session():
        try:
            yield test_session
            test_session.commit()
        except Exception:
            test_session.rollback()
            raise

    with patch("services.client_service.get_session", _get_test_session):
        yield test_session


# ── create_client tesztek ───────────────────────────────────────────────────────

class TestCreateClient:
    def test_create_client_success(self, mock_session):
        from services.client_service import create_client
        ok, err = create_client("Tóth János", "06301234567")
        assert ok is True
        assert err is None
        from models.client import Client
        client = mock_session.query(Client).filter_by(name="Tóth János").first()
        assert client is not None
        assert client.contact_info == "06301234567"

    def test_create_client_empty_name(self, mock_session):
        from services.client_service import create_client
        ok, err = create_client("", "06301234567")
        assert ok is False
        assert err is not None
        assert "név" in err.lower() or "name" in err.lower()

    def test_create_client_whitespace_name(self, mock_session):
        from services.client_service import create_client
        ok, err = create_client("   ", "contact")
        assert ok is False
        assert err is not None

    def test_create_client_none_contact(self, mock_session):
        from services.client_service import create_client
        ok, err = create_client("Kovács Éva", "")
        assert ok is True
        assert err is None

    def test_create_client_returns_tuple(self, mock_session):
        from services.client_service import create_client
        result = create_client("Teszt Név", "info")
        assert isinstance(result, tuple)
        assert len(result) == 2


# ── update_client tesztek ───────────────────────────────────────────────────────

class TestUpdateClient:
    def test_update_client_success(self, mock_session):
        from services.client_service import create_client, update_client
        create_client("Eredeti Név", "eredeti@info")
        from models.client import Client
        client = mock_session.query(Client).first()
        ok, err = update_client(client.id, "Új Név", "új@info")
        assert ok is True
        assert err is None
        mock_session.refresh(client)
        assert client.name == "Új Név"
        assert client.contact_info == "új@info"

    def test_update_client_empty_name(self, mock_session):
        from services.client_service import create_client, update_client
        create_client("Eredeti Név", "info")
        from models.client import Client
        client = mock_session.query(Client).first()
        ok, err = update_client(client.id, "", "info")
        assert ok is False
        assert err is not None

    def test_update_client_nonexistent_id(self, mock_session):
        from services.client_service import update_client
        ok, err = update_client(9999, "Név", "info")
        assert ok is False
        assert err is not None

    def test_update_client_returns_tuple(self, mock_session):
        from services.client_service import create_client, update_client
        create_client("Teszt", "info")
        from models.client import Client
        client = mock_session.query(Client).first()
        result = update_client(client.id, "Új", "info")
        assert isinstance(result, tuple)
        assert len(result) == 2


# ── get_all_clients tesztek ─────────────────────────────────────────────────────

class TestGetAllClients:
    def test_get_all_clients_empty(self, mock_session):
        from services.client_service import get_all_clients
        clients = get_all_clients()
        assert clients == []

    def test_get_all_clients_returns_list(self, mock_session):
        from services.client_service import create_client, get_all_clients
        create_client("Első", "info1")
        create_client("Második", "info2")
        clients = get_all_clients()
        assert len(clients) == 2

    def test_get_all_clients_order(self, mock_session):
        from services.client_service import create_client, get_all_clients
        create_client("Első", "info1")
        create_client("Második", "info2")
        clients = get_all_clients()
        # Legfrissebb elöl
        assert clients[0].name == "Második"
        assert clients[1].name == "Első"


# ── get_client_by_id tesztek ────────────────────────────────────────────────────

class TestGetClientById:
    def test_get_client_by_id_success(self, mock_session):
        from services.client_service import create_client, get_client_by_id
        create_client("Tóth János", "info")
        from models.client import Client
        client = mock_session.query(Client).first()
        found = get_client_by_id(client.id)
        assert found is not None
        assert found.name == "Tóth János"

    def test_get_client_by_id_nonexistent(self, mock_session):
        from services.client_service import get_client_by_id
        found = get_client_by_id(9999)
        assert found is None
