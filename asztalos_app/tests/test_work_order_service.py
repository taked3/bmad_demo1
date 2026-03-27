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

    with patch("services.work_order_service.get_session", _get_test_session):
        yield test_session


@pytest.fixture
def client_in_db(mock_session):
    """Egy tesztügyfél létrehozása az adatbázisban."""
    from models.client import Client
    client = Client(name="Tóth János", contact_info="06301234567")
    mock_session.add(client)
    mock_session.commit()
    return client


# ── create_work_order tesztek ─────────────────────────────────────────────────

class TestCreateWorkOrder:
    def test_create_work_order_success(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order
        from models.work_order import WorkOrder
        from models.work_phase import WorkPhase

        ok, err = create_work_order(client_in_db.id, "Konyhabútor gyártás")
        assert ok is True
        assert err is None

        wo = mock_session.query(WorkOrder).filter_by(description="Konyhabútor gyártás").first()
        assert wo is not None
        assert wo.client_id == client_in_db.id
        assert wo.status == "aktív"
        assert wo.current_phase == "felmérés"
        assert wo.created_at is not None

        phases = mock_session.query(WorkPhase).filter_by(work_order_id=wo.id).all()
        assert len(phases) == 5
        sequences = sorted(p.sequence for p in phases)
        assert sequences == [0, 1, 2, 3, 4]
        for phase in phases:
            assert phase.estimated_hours == 0.0
            assert phase.remaining_hours == 0.0
            assert phase.actual_hours == 0.0
            assert phase.is_complete is False

    def test_create_work_order_empty_description(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order
        from models.work_order import WorkOrder

        ok, err = create_work_order(client_in_db.id, "")
        assert ok is False
        assert err is not None
        assert "leírás" in err.lower()

        count = mock_session.query(WorkOrder).count()
        assert count == 0

    def test_create_work_order_whitespace_description(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order
        from models.work_order import WorkOrder

        ok, err = create_work_order(client_in_db.id, "   ")
        assert ok is False
        assert err is not None

        count = mock_session.query(WorkOrder).count()
        assert count == 0

    def test_create_work_order_invalid_client(self, mock_session):
        from services.work_order_service import create_work_order
        from models.work_order import WorkOrder

        ok, err = create_work_order(9999, "Teszt munka")
        assert ok is False
        assert err is not None

        count = mock_session.query(WorkOrder).count()
        assert count == 0

    def test_create_work_order_returns_tuple(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order
        result = create_work_order(client_in_db.id, "Teszt")
        assert isinstance(result, tuple)
        assert len(result) == 2

    def test_create_work_order_description_stripped(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order
        from models.work_order import WorkOrder

        ok, err = create_work_order(client_in_db.id, "  Keretezett ajtó  ")
        assert ok is True
        wo = mock_session.query(WorkOrder).first()
        assert wo.description == "Keretezett ajtó"

    def test_create_work_order_phase_names(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order
        from models.work_phase import WorkPhase
        from models.work_order import PHASE_ORDER

        create_work_order(client_in_db.id, "Teszt munka")
        phases = mock_session.query(WorkPhase).order_by(WorkPhase.sequence).all()
        phase_names = [p.phase_name for p in phases]
        assert phase_names == PHASE_ORDER


# ── get_work_orders_by_client tesztek ─────────────────────────────────────────

class TestGetWorkOrdersByClient:
    def test_get_work_orders_by_client_returns_all(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order, get_work_orders_by_client

        create_work_order(client_in_db.id, "Első munka")
        create_work_order(client_in_db.id, "Második munka")

        orders = get_work_orders_by_client(client_in_db.id)
        assert len(orders) == 2

    def test_get_work_orders_by_client_empty(self, mock_session, client_in_db):
        from services.work_order_service import get_work_orders_by_client

        orders = get_work_orders_by_client(client_in_db.id)
        assert orders == []

    def test_get_work_orders_by_client_only_own(self, mock_session):
        from models.client import Client
        from services.work_order_service import create_work_order, get_work_orders_by_client

        c1 = Client(name="Ügyfél 1", contact_info="")
        c2 = Client(name="Ügyfél 2", contact_info="")
        mock_session.add_all([c1, c2])
        mock_session.commit()

        create_work_order(c1.id, "C1 munkája")
        create_work_order(c2.id, "C2 munkája")

        orders_c1 = get_work_orders_by_client(c1.id)
        assert len(orders_c1) == 1
        assert orders_c1[0].description == "C1 munkája"

    def test_get_work_orders_by_client_nonexistent(self, mock_session):
        from services.work_order_service import get_work_orders_by_client

        orders = get_work_orders_by_client(9999)
        assert orders == []


# ── Story 2.3: advance_phase / revert_phase / get_work_order_by_id ─────────────

class TestAdvancePhase:
    def test_advance_phase_success(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order, advance_phase
        from models.work_order import WorkOrder
        from models.work_phase import WorkPhase

        create_work_order(client_in_db.id, "Teszt munka")
        wo = mock_session.query(WorkOrder).first()

        ok, err = advance_phase(wo.id)
        assert ok is True
        assert err is None

        mock_session.refresh(wo)
        assert wo.current_phase == "tervezés"
        phase = mock_session.query(WorkPhase).filter_by(
            work_order_id=wo.id, phase_name="felmérés"
        ).first()
        assert phase.is_complete is True

    def test_advance_phase_last_phase(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order, advance_phase
        from models.work_order import WorkOrder, PHASE_ORDER

        create_work_order(client_in_db.id, "Teszt munka")
        wo = mock_session.query(WorkOrder).first()
        wo.current_phase = PHASE_ORDER[-1]
        mock_session.commit()

        ok, err = advance_phase(wo.id)
        assert ok is False
        assert err is not None

    def test_revert_phase_success(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order, advance_phase, revert_phase
        from models.work_order import WorkOrder
        from models.work_phase import WorkPhase

        create_work_order(client_in_db.id, "Teszt munka")
        wo = mock_session.query(WorkOrder).first()
        advance_phase(wo.id)  # felmérés → tervezés

        ok, err = revert_phase(wo.id)
        assert ok is True
        assert err is None

        mock_session.refresh(wo)
        assert wo.current_phase == "felmérés"
        phase = mock_session.query(WorkPhase).filter_by(
            work_order_id=wo.id, phase_name="tervezés"
        ).first()
        assert phase.is_complete is False

    def test_revert_phase_first_phase(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order, revert_phase
        from models.work_order import WorkOrder

        create_work_order(client_in_db.id, "Teszt munka")
        wo = mock_session.query(WorkOrder).first()

        ok, err = revert_phase(wo.id)
        assert ok is False
        assert err is not None

    def test_advance_phase_not_found(self, mock_session):
        from services.work_order_service import advance_phase

        ok, err = advance_phase(9999)
        assert ok is False
        assert err is not None


# ── Story 2.4: suspend / close / cancel / reactivate ────────────────────────────

class TestStatusChange:
    def test_suspend_work_order_success(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order, suspend_work_order
        from models.work_order import WorkOrder

        create_work_order(client_in_db.id, "Teszt munka")
        wo = mock_session.query(WorkOrder).first()

        ok, err = suspend_work_order(wo.id)
        assert ok is True
        assert err is None

        mock_session.refresh(wo)
        assert wo.status == "felfüggesztett"

    def test_suspend_work_order_not_active(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order, suspend_work_order
        from models.work_order import WorkOrder

        create_work_order(client_in_db.id, "Teszt munka")
        wo = mock_session.query(WorkOrder).first()
        wo.status = "felfüggesztett"
        mock_session.commit()

        ok, err = suspend_work_order(wo.id)
        assert ok is False
        assert err is not None

    def test_close_work_order_success(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order, close_work_order
        from models.work_order import WorkOrder

        create_work_order(client_in_db.id, "Teszt munka")
        wo = mock_session.query(WorkOrder).first()

        ok, err = close_work_order(wo.id)
        assert ok is True
        assert err is None

        mock_session.refresh(wo)
        assert wo.status == "lezárt"
        assert wo.closed_at is not None

    def test_close_work_order_from_suspended(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order, close_work_order
        from models.work_order import WorkOrder

        create_work_order(client_in_db.id, "Teszt munka")
        wo = mock_session.query(WorkOrder).first()
        wo.status = "felfüggesztett"
        mock_session.commit()

        ok, err = close_work_order(wo.id)
        assert ok is True

        mock_session.refresh(wo)
        assert wo.status == "lezárt"
        assert wo.closed_at is not None

    def test_cancel_work_order_success(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order, cancel_work_order
        from models.work_order import WorkOrder

        create_work_order(client_in_db.id, "Teszt munka")
        wo = mock_session.query(WorkOrder).first()

        ok, err = cancel_work_order(wo.id)
        assert ok is True
        assert err is None

        mock_session.refresh(wo)
        assert wo.status == "lemondott"

    def test_reactivate_work_order_success(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order, reactivate_work_order
        from models.work_order import WorkOrder

        create_work_order(client_in_db.id, "Teszt munka")
        wo = mock_session.query(WorkOrder).first()
        wo.status = "felfüggesztett"
        mock_session.commit()

        ok, err = reactivate_work_order(wo.id)
        assert ok is True
        assert err is None

        mock_session.refresh(wo)
        assert wo.status == "aktív"


# ── Story 2.5: get_active_orders / get_closed_orders ────────────────────────────

class TestListOrders:
    def test_get_active_orders_returns_active_and_suspended(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order, get_active_orders
        from models.work_order import WorkOrder

        create_work_order(client_in_db.id, "Aktív munka")
        create_work_order(client_in_db.id, "Felfüggesztett munka")
        create_work_order(client_in_db.id, "Lezárt munka")

        all_orders = mock_session.query(WorkOrder).order_by(WorkOrder.id).all()
        all_orders[1].status = "felfüggesztett"
        all_orders[2].status = "lezárt"
        mock_session.commit()

        orders = get_active_orders()
        assert len(orders) == 2
        statuses = {o.status for o in orders}
        assert statuses == {"aktív", "felfüggesztett"}

    def test_get_active_orders_empty(self, mock_session):
        from services.work_order_service import get_active_orders

        orders = get_active_orders()
        assert orders == []

    def test_get_closed_orders_returns_closed_and_cancelled(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order, get_closed_orders
        from models.work_order import WorkOrder

        create_work_order(client_in_db.id, "Aktív munka")
        create_work_order(client_in_db.id, "Lezárt munka")
        create_work_order(client_in_db.id, "Lemondott munka")

        all_orders = mock_session.query(WorkOrder).order_by(WorkOrder.id).all()
        all_orders[1].status = "lezárt"
        all_orders[2].status = "lemondott"
        mock_session.commit()

        orders = get_closed_orders()
        assert len(orders) == 2
        statuses = {o.status for o in orders}
        assert statuses == {"lezárt", "lemondott"}

    def test_get_closed_orders_empty(self, mock_session):
        from services.work_order_service import get_closed_orders

        orders = get_closed_orders()
        assert orders == []


# ── Story 4.1: add_extra_work_item tesztek ───────────────────────────────────

class TestAddExtraWorkItem:
    def test_add_extra_work_item_success(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order, add_extra_work_item
        from models.extra_work_item import ExtraWorkItem
        from models.work_order import WorkOrder

        create_work_order(client_in_db.id, "Különóra próba")
        wo = mock_session.query(WorkOrder).first()

        ok, err = add_extra_work_item(wo.id, "Extra polcolás", 3.5)
        assert ok is True
        assert err is None

        items = mock_session.query(ExtraWorkItem).filter_by(work_order_id=wo.id).all()
        assert len(items) == 1
        assert items[0].description == "Extra polcolás"
        assert items[0].hours == 3.5
        assert items[0].work_order_id == wo.id

    def test_add_extra_work_item_description_stripped(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order, add_extra_work_item
        from models.extra_work_item import ExtraWorkItem
        from models.work_order import WorkOrder

        create_work_order(client_in_db.id, "Munka")
        wo = mock_session.query(WorkOrder).first()

        ok, err = add_extra_work_item(wo.id, "  Extra festés  ", 2.0)
        assert ok is True
        item = mock_session.query(ExtraWorkItem).first()
        assert item.description == "Extra festés"

    def test_add_extra_work_item_empty_description(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order, add_extra_work_item
        from models.work_order import WorkOrder

        create_work_order(client_in_db.id, "Munka")
        wo = mock_session.query(WorkOrder).first()

        ok, err = add_extra_work_item(wo.id, "", 2.0)
        assert ok is False
        assert err is not None
        assert "leírás" in err.lower()

    def test_add_extra_work_item_whitespace_description(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order, add_extra_work_item
        from models.work_order import WorkOrder

        create_work_order(client_in_db.id, "Munka")
        wo = mock_session.query(WorkOrder).first()

        ok, err = add_extra_work_item(wo.id, "   ", 2.0)
        assert ok is False
        assert err is not None

    def test_add_extra_work_item_zero_hours(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order, add_extra_work_item
        from models.work_order import WorkOrder

        create_work_order(client_in_db.id, "Munka")
        wo = mock_session.query(WorkOrder).first()

        ok, err = add_extra_work_item(wo.id, "Extra", 0.0)
        assert ok is False
        assert err is not None
        assert "idő" in err.lower() or "pozitív" in err.lower()

    def test_add_extra_work_item_negative_hours(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order, add_extra_work_item
        from models.work_order import WorkOrder

        create_work_order(client_in_db.id, "Munka")
        wo = mock_session.query(WorkOrder).first()

        ok, err = add_extra_work_item(wo.id, "Extra", -1.0)
        assert ok is False
        assert err is not None

    def test_add_extra_work_item_nonexistent_work(self, mock_session):
        from services.work_order_service import add_extra_work_item

        ok, err = add_extra_work_item(99999, "Leírás", 2.0)
        assert ok is False
        assert err is not None
        assert "található" in err.lower()

    def test_add_extra_work_item_non_active_suspended(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order, add_extra_work_item
        from models.work_order import WorkOrder, WORK_STATUS_FELFUGGESZTETT

        create_work_order(client_in_db.id, "Munka")
        wo = mock_session.query(WorkOrder).first()
        wo.status = WORK_STATUS_FELFUGGESZTETT
        mock_session.commit()

        ok, err = add_extra_work_item(wo.id, "Extra", 2.0)
        assert ok is False
        assert err is not None

    def test_add_extra_work_item_non_active_closed(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order, add_extra_work_item
        from models.work_order import WorkOrder, WORK_STATUS_LEZART

        create_work_order(client_in_db.id, "Munka")
        wo = mock_session.query(WorkOrder).first()
        wo.status = WORK_STATUS_LEZART
        mock_session.commit()

        ok, err = add_extra_work_item(wo.id, "Extra", 2.0)
        assert ok is False
        assert err is not None

    def test_add_multiple_extra_work_items(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order, add_extra_work_item
        from models.extra_work_item import ExtraWorkItem
        from models.work_order import WorkOrder

        create_work_order(client_in_db.id, "Munka")
        wo = mock_session.query(WorkOrder).first()

        ok1, _ = add_extra_work_item(wo.id, "Első extra", 1.5)
        ok2, _ = add_extra_work_item(wo.id, "Második extra", 2.5)
        assert ok1 is True
        assert ok2 is True

        items = mock_session.query(ExtraWorkItem).filter_by(work_order_id=wo.id).all()
        assert len(items) == 2
        total_hours = sum(i.hours for i in items)
        assert total_hours == 4.0

    def test_add_extra_work_item_returns_tuple(self, mock_session, client_in_db):
        from services.work_order_service import create_work_order, add_extra_work_item
        from models.work_order import WorkOrder

        create_work_order(client_in_db.id, "Munka")
        wo = mock_session.query(WorkOrder).first()
        result = add_extra_work_item(wo.id, "Extra", 1.0)
        assert isinstance(result, tuple)
        assert len(result) == 2
