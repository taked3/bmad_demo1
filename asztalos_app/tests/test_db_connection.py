import pytest
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker

from db.database import Base
import models.client         # noqa: F401 — Base regisztrációhoz szükséges
import models.work_order     # noqa: F401
import models.work_phase     # noqa: F401
import models.extra_work_item  # noqa: F401


@pytest.fixture
def in_memory_engine():
    """In-memory SQLite engine — minden tesztnél friss, izolált adatbázis."""
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


def test_all_tables_created(in_memory_engine):
    """Ellenőrzi, hogy mind a 4 tábla létrejön init után."""
    inspector = inspect(in_memory_engine)
    tables = inspector.get_table_names()
    assert "client" in tables
    assert "work_order" in tables
    assert "work_phase" in tables
    assert "extra_work_item" in tables


def test_basic_client_crud(in_memory_engine):
    """Client mentése és visszaolvasása session-nel."""
    SessionTest = sessionmaker(bind=in_memory_engine)
    session = SessionTest()
    try:
        from models.client import Client
        client = Client(name="Tóth János", contact_info="06301234567")
        session.add(client)
        session.commit()
        result = session.query(Client).filter_by(name="Tóth János").first()
        assert result is not None
        assert result.contact_info == "06301234567"
    finally:
        session.close()


def test_time_values_are_float(in_memory_engine):
    """Ellenőrzi, hogy a WorkPhase időmezők float típusként menthetők és olvashatók."""
    from models.client import Client
    from models.work_order import WorkOrder
    from models.work_phase import WorkPhase
    SessionTest = sessionmaker(bind=in_memory_engine)
    session = SessionTest()
    try:
        client = Client(name="Teszt Ügyfél")
        session.add(client)
        session.flush()
        order = WorkOrder(client_id=client.id, description="Teszt munka")
        session.add(order)
        session.flush()
        phase = WorkPhase(
            work_order_id=order.id,
            phase_name="gyártás",
            sequence=3,
            estimated_hours=12.5,
            remaining_hours=12.5,
            actual_hours=0.0,
        )
        session.add(phase)
        session.commit()
        loaded = session.query(WorkPhase).filter_by(work_order_id=order.id).first()
        assert isinstance(loaded.estimated_hours, float)
        assert loaded.estimated_hours == 12.5
        assert isinstance(loaded.remaining_hours, float)
    finally:
        session.close()


def test_work_order_relationships(in_memory_engine):
    """WorkOrder → WorkPhase és ExtraWorkItem kapcsolatok működnek."""
    from models.client import Client
    from models.extra_work_item import ExtraWorkItem
    from models.work_order import WorkOrder
    from models.work_phase import WorkPhase
    SessionTest = sessionmaker(bind=in_memory_engine)
    session = SessionTest()
    try:
        client = Client(name="Kapcsolat Teszt")
        session.add(client)
        session.flush()
        order = WorkOrder(client_id=client.id, description="Kapcsolat teszt munka")
        session.add(order)
        session.flush()
        phase = WorkPhase(work_order_id=order.id, phase_name="felmérés", sequence=0)
        extra = ExtraWorkItem(work_order_id=order.id, description="Pótmunka", hours=2.0)
        session.add_all([phase, extra])
        session.commit()
        loaded_order = session.query(WorkOrder).filter_by(id=order.id).first()
        assert len(loaded_order.phases) == 1
        assert len(loaded_order.extra_items) == 1
        assert loaded_order.client.name == "Kapcsolat Teszt"
    finally:
        session.close()


def test_init_db_idempotent(in_memory_engine):
    """create_all kétszer hívva sem okoz hibát (idempotens)."""
    Base.metadata.create_all(bind=in_memory_engine)  # második hívás
    inspector = inspect(in_memory_engine)
    tables = inspector.get_table_names()
    assert len(tables) == 4
