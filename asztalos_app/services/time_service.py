from sqlalchemy import select
from sqlalchemy.orm import joinedload

from db.database import get_session
from models.work_order import WorkOrder, WORK_STATUS_AKTIV, PHASE_ANYAGBESZERZES
from services.capacity_service import recalculate_all


def log_time(work_order_id: int, phase_name: str, hours: float) -> tuple[bool, str | None]:
    """Időnapló bejegyzés rögzítése. Visszatér: (sikeres, hibaüzenhet|None)"""
    if hours <= 0:
        return False, "Az időnek pozitív számnak kell lennie"
    try:
        with get_session() as session:
            stmt = (
                select(WorkOrder)
                .options(joinedload(WorkOrder.phases))
                .where(WorkOrder.id == work_order_id)
            )
            wo = session.execute(stmt).scalars().first()
            if wo is None:
                return False, "A munka nem található"
            if wo.status != WORK_STATUS_AKTIV:
                return False, "A munka nem aktív"
            phase = next((p for p in wo.phases if p.phase_name == phase_name), None)
            if phase is None:
                return False, "A fázis nem található"
            phase.actual_hours += hours
            phase.remaining_hours = max(0.0, phase.remaining_hours - hours)
        recalculate_all()
        return True, None
    except Exception as e:
        return False, str(e)


def update_remaining_estimate(
    work_order_id: int, phase_name: str, new_remaining: float
) -> tuple[bool, str | None]:
    """Hátralévő becslés módosítása. Visszatér: (sikeres, hibaüzenhet|None)"""
    if new_remaining < 0:
        return False, "A hátralévő idő nem lehet negatív"
    try:
        with get_session() as session:
            stmt = (
                select(WorkOrder)
                .options(joinedload(WorkOrder.phases))
                .where(WorkOrder.id == work_order_id)
            )
            wo = session.execute(stmt).scalars().first()
            if wo is None:
                return False, "A munka nem található"
            phase = next((p for p in wo.phases if p.phase_name == phase_name), None)
            if phase is None:
                return False, "A fázis nem található"
            phase.remaining_hours = new_remaining
        recalculate_all()
        return True, None
    except Exception as e:
        return False, str(e)


def update_waiting_days(
    work_order_id: int, waiting_days: int
) -> tuple[bool, str | None]:
    """Anyagbeszerzési fázis várakozási napjainak frissítése. Visszatér: (sikeres, hibaüzenet|None)"""
    if waiting_days < 0:
        return False, "A várakozási napok száma nem lehet negatív"
    try:
        with get_session() as session:
            stmt = (
                select(WorkOrder)
                .options(joinedload(WorkOrder.phases))
                .where(WorkOrder.id == work_order_id)
            )
            wo = session.execute(stmt).scalars().first()
            if wo is None:
                return False, "A munka nem található"
            phase = next(
                (p for p in wo.phases if p.phase_name == PHASE_ANYAGBESZERZES), None
            )
            if phase is None:
                return False, "Az anyagbeszerzési fázis nem található"
            phase.waiting_days = waiting_days
        recalculate_all()
        return True, None
    except Exception as e:
        return False, str(e)
