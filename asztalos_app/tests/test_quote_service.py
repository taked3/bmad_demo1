"""Unit tesztek — Story 4.2: quote_service.py (create_quote, get_quote)."""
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
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    TestSession = sessionmaker(bind=engine)
    session = TestSession()
    yield session
    session.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def mock_session(test_session):
    from contextlib import contextmanager

    @contextmanager
    def _get_test_session():
        try:
            yield test_session
            test_session.commit()
        except Exception:
            test_session.rollback()
            raise

    with patch("services.quote_service.get_session", _get_test_session):
        yield test_session


@pytest.fixture
def work_order_in_db(mock_session):
    from models.client import Client
    from models.work_order import WorkOrder, WORK_STATUS_AKTIV, PHASE_FELMERES

    client = Client(name="Teszt Ügyfél", contact_info="06201234567")
    mock_session.add(client)
    mock_session.commit()

    wo = WorkOrder(
        client_id=client.id,
        description="Konyhabútor gyártás",
        status=WORK_STATUS_AKTIV,
        current_phase=PHASE_FELMERES,
    )
    mock_session.add(wo)
    mock_session.commit()
    return wo


class TestCreateQuote:
    def test_create_quote_success(self, mock_session, work_order_in_db):
        from services.quote_service import create_quote
        from models.work_order import WorkOrder

        ok, err = create_quote(work_order_in_db.id, 50000.0, 30000.0, "2026-04-15")
        assert ok is True
        assert err is None

        wo = mock_session.get(WorkOrder, work_order_in_db.id)
        assert wo.quote_material_cost == 50000.0
        assert wo.quote_labor_cost == 30000.0
        assert wo.quote_deadline == "2026-04-15"
        assert wo.quote_generated_at is not None

    def test_create_quote_invalid_work_order(self, mock_session, work_order_in_db):
        from services.quote_service import create_quote

        ok, err = create_quote(9999, 50000.0, 30000.0, "2026-04-15")
        assert ok is False
        assert err is not None

    def test_create_quote_negative_material_cost(self, mock_session, work_order_in_db):
        from services.quote_service import create_quote

        ok, err = create_quote(work_order_in_db.id, -100.0, 30000.0, "2026-04-15")
        assert ok is False
        assert "anyagköltség" in (err or "").lower()

    def test_create_quote_negative_labor_cost(self, mock_session, work_order_in_db):
        from services.quote_service import create_quote

        ok, err = create_quote(work_order_in_db.id, 50000.0, -1.0, "2026-04-15")
        assert ok is False
        assert "munkadíj" in (err or "").lower()

    def test_create_quote_empty_deadline(self, mock_session, work_order_in_db):
        from services.quote_service import create_quote

        ok, err = create_quote(work_order_in_db.id, 50000.0, 30000.0, "")
        assert ok is False
        assert err is not None

    def test_create_quote_zero_costs_allowed(self, mock_session, work_order_in_db):
        from services.quote_service import create_quote

        ok, err = create_quote(work_order_in_db.id, 0.0, 0.0, "2026-04-15")
        assert ok is True
        assert err is None


class TestGetQuote:
    def test_get_quote_returns_data_after_create(self, mock_session, work_order_in_db):
        from services.quote_service import create_quote, get_quote

        create_quote(work_order_in_db.id, 50000.0, 30000.0, "2026-04-15")
        result = get_quote(work_order_in_db.id)

        assert result is not None
        assert result["material_cost"] == 50000.0
        assert result["labor_cost"] == 30000.0
        assert result["deadline"] == "2026-04-15"
        assert result["generated_at"] is not None
        assert result["description"] == "Konyhabútor gyártás"

    def test_get_quote_returns_none_if_no_quote(self, mock_session, work_order_in_db):
        from services.quote_service import get_quote

        result = get_quote(work_order_in_db.id)
        assert result is None

    def test_get_quote_invalid_work_order(self, mock_session):
        from services.quote_service import get_quote

        result = get_quote(9999)
        assert result is None
