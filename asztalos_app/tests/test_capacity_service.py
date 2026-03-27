"""Tesztek a services/capacity_service.py kapacitáskalkulátor funkciókhoz."""
import pytest
from datetime import date
from contextlib import contextmanager
from unittest.mock import patch
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from db.database import Base
import models.client
import models.work_order
import models.work_phase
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
    """Monkey-patch get_session minden capacity_service híváshoz."""
    @contextmanager
    def _get_test_session():
        try:
            yield test_session
            test_session.commit()
        except Exception:
            test_session.rollback()
            raise

    with patch("services.capacity_service.get_session", _get_test_session):
        yield test_session


def _make_work(session, client_id: int, description: str, phase_hours: dict | None = None):
    """Teszt segédmetódus: munka + fázisok létrehozása."""
    from models.work_order import WorkOrder, WORK_STATUS_AKTIV, PHASE_FELMERES, PHASE_ORDER
    from models.work_phase import WorkPhase

    wo = WorkOrder(
        client_id=client_id,
        description=description,
        status=WORK_STATUS_AKTIV,
        current_phase=PHASE_FELMERES,
    )
    session.add(wo)
    session.flush()

    for seq, pname in enumerate(PHASE_ORDER):
        hours = float((phase_hours or {}).get(pname, 0.0))
        session.add(WorkPhase(
            work_order_id=wo.id,
            phase_name=pname,
            sequence=seq,
            estimated_hours=hours,
            remaining_hours=hours,
            actual_hours=0.0,
            waiting_days=0,
            is_complete=False,
        ))
    session.flush()
    return wo


def _make_client(session):
    from models.client import Client
    c = Client(name="Teszt Ügyfél", contact_info="")
    session.add(c)
    session.flush()
    return c


# ─── get_total_remaining_hours tesztek ────────────────────────────────────────

class TestGetTotalRemainingHours:
    def test_no_works_returns_zero(self, mock_session):
        from services.capacity_service import get_total_remaining_hours
        assert get_total_remaining_hours() == 0.0

    def test_single_work(self, mock_session):
        from services.capacity_service import get_total_remaining_hours
        client = _make_client(mock_session)
        from models.work_order import PHASE_FELMERES
        _make_work(mock_session, client.id, "Munka 1", {PHASE_FELMERES: 12.0})
        mock_session.commit()
        assert get_total_remaining_hours() == 12.0

    def test_multiple_works_summed(self, mock_session):
        from services.capacity_service import get_total_remaining_hours
        from models.work_order import PHASE_FELMERES, PHASE_GYARTAS
        client = _make_client(mock_session)
        _make_work(mock_session, client.id, "Munka 1", {PHASE_FELMERES: 6.0})
        _make_work(mock_session, client.id, "Munka 2", {PHASE_GYARTAS: 12.0})
        mock_session.commit()
        assert get_total_remaining_hours() == 18.0


# ─── calculate_earliest_start tesztek ─────────────────────────────────────────

class TestCalculateEarliestStart:
    def test_no_works_returns_today(self, mock_session):
        from services.capacity_service import calculate_earliest_start
        result = calculate_earliest_start()
        assert result == date.today()

    def test_single_work_12_hours(self, mock_session):
        from services.capacity_service import calculate_earliest_start
        from models.work_order import PHASE_FELMERES
        client = _make_client(mock_session)
        _make_work(mock_session, client.id, "Munka 1", {PHASE_FELMERES: 12.0})
        mock_session.commit()
        result = calculate_earliest_start()
        # 12 óra = 2 munkanap; legkorábbi = ma + 2 munkanap befejezés + 1 munkanap ráhagyás
        assert result > date.today()
        assert isinstance(result, date)

    def test_with_waiting_days(self, mock_session):
        """Anyagbeszerzési waiting_days tolja a legkorábbi dátumot."""
        from services.capacity_service import calculate_earliest_start
        from models.work_order import PHASE_ANYAGBESZERZES
        from models.work_phase import WorkPhase
        client = _make_client(mock_session)
        wo = _make_work(mock_session, client.id, "Anyag munka", {})
        # Beállítjuk az anyagbeszerzési fázis waiting_days-ét
        anyag_phase = next(
            p for p in wo.phases if p.phase_name == PHASE_ANYAGBESZERZES
        )
        anyag_phase.waiting_days = 5
        mock_session.commit()

        result_no_waiting = date.today()  # 0 óra → today
        result = calculate_earliest_start()
        # Waiting days → tolja előre
        assert result > result_no_waiting

    def test_suspended_excluded(self, mock_session):
        """Felfüggesztett munkák NEM befolyásolják a kapacitást."""
        from services.capacity_service import calculate_earliest_start
        from models.work_order import PHASE_FELMERES, WORK_STATUS_FELFUGGESZTETT
        client = _make_client(mock_session)
        wo = _make_work(mock_session, client.id, "Felfüggesztett", {PHASE_FELMERES: 60.0})
        wo.status = WORK_STATUS_FELFUGGESZTETT
        mock_session.commit()
        result = calculate_earliest_start()
        # Felfüggesztett == nincs kapacitáshatás → legkorábbi = today
        assert result == date.today()


# ─── recalculate_all tesztek ──────────────────────────────────────────────────

class TestRecalculateAll:
    def test_updates_planned_completion_date(self, mock_session):
        from services.capacity_service import recalculate_all
        from models.work_order import PHASE_FELMERES, PHASE_KISZALLITAS
        client = _make_client(mock_session)
        _make_work(mock_session, client.id, "Munka 1", {PHASE_FELMERES: 12.0})
        mock_session.commit()
        recalculate_all()
        # Frissítjük a session-t, hogy láthassuk az újraírt adatokat
        mock_session.expire_all()
        from models.work_phase import WorkPhase
        # A recalculate_all az utolsó (legmagasabb sequence-ű) nem-befejezett fázist frissíti
        phase = mock_session.query(WorkPhase).filter(
            WorkPhase.phase_name == PHASE_KISZALLITAS,
            WorkPhase.is_complete == False,
        ).first()
        assert phase is not None
        assert phase.planned_completion_date is not None

    def test_no_active_works_no_crash(self, mock_session):
        from services.capacity_service import recalculate_all
        # Nem dob kivételt ha nincs aktív munka
        recalculate_all()

    def test_suspended_not_updated(self, mock_session):
        """Felfüggesztett munkák planned_completion_date-ja nem változik recalc-kor."""
        from services.capacity_service import recalculate_all
        from models.work_order import PHASE_FELMERES, WORK_STATUS_FELFUGGESZTETT
        from models.work_phase import WorkPhase
        client = _make_client(mock_session)
        wo = _make_work(mock_session, client.id, "Felfüggesztett", {PHASE_FELMERES: 12.0})
        wo.status = WORK_STATUS_FELFUGGESZTETT
        mock_session.commit()
        recalculate_all()
        # A fázis planned_completion_date-je nem frissül felfüggesztett munkánál
        phase = mock_session.query(WorkPhase).filter_by(
            work_order_id=wo.id, is_complete=False
        ).first()
        assert phase.planned_completion_date is None


# ─── get_capacity_load_info tesztek ───────────────────────────────────────────

class TestGetCapacityLoadInfo:
    def test_no_works_is_free(self, mock_session):
        from services.capacity_service import get_capacity_load_info
        info = get_capacity_load_info()
        assert info["load_level"] == "szabad"
        assert info["total_remaining_hours"] == 0.0

    def test_load_level_keys_present(self, mock_session):
        from services.capacity_service import get_capacity_load_info
        info = get_capacity_load_info()
        assert "earliest_start_date" in info
        assert "total_remaining_hours" in info
        assert "working_days_remaining" in info
        assert "load_level" in info

    def test_heavy_load_is_teli(self, mock_session):
        from services.capacity_service import get_capacity_load_info
        from models.work_order import PHASE_GYARTAS
        client = _make_client(mock_session)
        # 11 nap = 66 óra → "teli"
        _make_work(mock_session, client.id, "Hosszú munka", {PHASE_GYARTAS: 66.0})
        mock_session.commit()
        info = get_capacity_load_info()
        assert info["load_level"] == "teli"

    def test_medium_load_is_reszben(self, mock_session):
        from services.capacity_service import get_capacity_load_info
        from models.work_order import PHASE_GYARTAS
        client = _make_client(mock_session)
        # 3-10 nap = 18-60 óra → "reszben_telitett"
        _make_work(mock_session, client.id, "Közepes munka", {PHASE_GYARTAS: 30.0})
        mock_session.commit()
        info = get_capacity_load_info()
        assert info["load_level"] == "reszben_telitett"
